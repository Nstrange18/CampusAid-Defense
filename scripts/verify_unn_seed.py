"""Read-only post-seed comparison with the untouched restored backup."""
from pathlib import Path
import json
import os
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def main():
    from dotenv import dotenv_values
    from sqlalchemy import create_engine, text
    from sqlalchemy.engine import make_url
    from verify_unn_restore import inventory
    from seed_unn_demo import MANIFEST, NAMESPACE, existing_rows
    values = dotenv_values(ROOT / ".env.development.local")
    url = make_url(values.get("DEV_DATABASE_URL", ""))
    assert (url.host, url.port or 5432, url.database, url.username) == (
        "127.0.0.1", 5432, "campusaid_dev", "campusaid_dev_app")
    manifest = json.loads(MANIFEST.read_text())
    assert manifest["status"] == "committed" and manifest["namespace"] == NAMESPACE
    source = inventory(url)
    restored = inventory(url.set(database="campusaid_restore_check"))
    assert source["schema"] == restored["schema"]
    assert source["revision"] == restored["revision"] == "20261022_09"
    assert source["orphans"] == source["balance_mismatches"] == source["overspent_campaigns"] == 0
    assert source["jeremy"] == restored["jeremy"] == source["request5"] == restored["request5"] == 1
    for table, count in restored["counts"].items():
        baseline = manifest["pre_seed_counts"][table]
        assert baseline >= count
        assert source["counts"][table] - baseline == manifest["inserted_counts"][table], table
    original = {}
    for label, target in (("restored", url.set(database="campusaid_restore_check")), ("source", url)):
        engine = create_engine(target)
        try:
            with engine.connect() as connection:
                connection.exec_driver_sql("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY")
                original[label] = existing_rows(connection)
        finally:
            engine.dispose()
    for table, rows in original["restored"].items():
        assert all(original["source"][table].get(pk) == digest for pk, digest in rows.items()), table
    print("ALL_ORIGINAL_RECORDS_UNCHANGED_INCLUDING_REQUEST5_AND_JEREMY")
    print("SCHEMA_AND_REVISION_UNCHANGED; FK_ORPHANS 0; BALANCE_MISMATCHES 0; OVERSPENT 0")
    print("INSERTED_COUNTS", json.dumps(manifest["inserted_counts"], sort_keys=True))
    print("CURRENT_TABLE_COUNTS", json.dumps(source["counts"], sort_keys=True))
    print("ALL_DONATION_TOTALS", json.dumps(source["donation_totals"]))
    print("ALL_PAYMENT_TOTALS", json.dumps(source["payment_totals"]))
    print("NEW_FINANCIAL_TOTALS", json.dumps(manifest["financial_totals"]))
    print("WORKFLOW_CHECKS", len(manifest["checks"]))
    # Verify committed records through the actual API too, without creating new
    # login sessions, saved snapshots, read receipts or administrator access logs.
    for key, value in values.items():
        if value is not None:
            os.environ[key] = value
    os.environ["ENVIRONMENT"] = "development"
    from seed_unn_demo import LocalASGIClient, email, ADMINS, STUDENTS, DONORS
    from backend import auth
    from backend import models
    from backend.local_storage import path_for
    from backend.main import app
    from sqlalchemy.orm import Session
    from sqlalchemy import select
    from openpyxl import load_workbook
    from io import BytesIO
    client = LocalASGIClient(app)
    engine = create_engine(url)
    try:
        with engine.connect() as connection:
            connection.exec_driver_sql("SET TRANSACTION READ ONLY")
            with Session(bind=connection) as db:
                requests = db.scalars(select(models.FundraisingRequest).where(models.FundraisingRequest.request_id.in_(manifest["request_ids"]))).all()
                keys = []
                for request in requests:
                    keys.extend(d.storage_key for d in request.documents if d.storage_key)
                    keys.extend(d.proof_storage_key for d in request.donations if d.proof_storage_key)
                    keys.extend(p.evidence_storage_key for p in request.disbursements if p.evidence_storage_key)
                assert len(keys) == len(set(keys)) == 67
                assert all(path_for(k).is_file() and b"SIMULATION ONLY" in path_for(k).read_bytes() for k in keys)
    finally:
        engine.dispose()
    print("PRIVATE_SIMULATION_FIXTURE_FILES_VERIFIED", len(keys))

    def api(path, name=None, expected=200):
        headers = {"Authorization": "Bearer " + auth.create_access_token({"sub": email(name)})} if name else {}
        response = client.request("GET", path, headers=headers)
        assert response.status_code == expected
        return response.json() if "application/json" in response.headers.get("content-type", "") else response.content

    summary = api("/admin/records/financial-summary", ADMINS[0])
    assert not any(c["reconciliation_required"] for c in summary["campaigns"])
    csv_data = api("/admin/records/financial-summary.csv", ADMINS[0])
    xlsx = load_workbook(BytesIO(api("/admin/records/financial-summary.xlsx", ADMINS[0])), data_only=True)
    assert xlsx.sheetnames == ["Summary", "Campaigns", "Donations", "Disbursements"]
    assert xlsx["Donations"].max_row == source["counts"]["donation_records"] + 1
    assert xlsx["Disbursements"].max_row == source["counts"]["disbursements"] + 1
    from decimal import Decimal
    assert Decimal(str(dict(xlsx["Summary"].values)["Verified"])) == Decimal(summary["totals"]["verified"])
    assert summary["totals"]["verified"].encode() in csv_data
    api("/admin/records/financial-summary.xlsx", STUDENTS[11][0], expected=403)
    api("/admin/records/financial-summary.csv", DONORS[0], expected=403)
    api("/admin/dashboard", ADMINS[0])
    api("/admin/dashboard", ADMINS[1])
    api("/students/requests", STUDENTS[11][0])
    api("/donors/donations", DONORS[0])
    api("/enquiries", STUDENTS[11][0])
    api("/enquiries", DONORS[0])
    api("/notifications", STUDENTS[11][0])
    assert inventory(url)["fingerprints"] == source["fingerprints"]
    print("COMMITTED_API_DASHBOARDS_ENQUIRIES_NOTIFICATIONS_CSV_XLSX_PASS_NO_WRITES")
    print("COMBINED_FINANCIAL_SUMMARY", json.dumps(summary["totals"]))


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print("POST_SEED_CHECK_STOPPED", type(error).__name__, "Read-only; no records modified.")
        sys.exit(1)
