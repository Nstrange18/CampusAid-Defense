"""Compare only the two expressly authorized loopback databases; never write data."""
from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parents[1]


def inventory(url):
    from sqlalchemy import create_engine, inspect, text
    engine = create_engine(url)
    result = {"counts": {}, "fingerprints": {}, "schema": {}, "orphans": 0}
    try:
        with engine.connect() as connection:
            connection.exec_driver_sql("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY")
            identity = connection.execute(text(
                "SELECT host(inet_server_addr()), inet_server_port(), current_database()"
            )).one()
            if tuple(identity) != ("127.0.0.1", 5432, url.database):
                raise RuntimeError("Unexpected local database identity")
            inspector = inspect(connection)
            quote = connection.dialect.identifier_preparer.quote
            tables = sorted(inspector.get_table_names(schema="public"))
            for table in tables:
                name = "public." + quote(table)
                result["counts"][table] = connection.execute(text(f"SELECT count(*) FROM {name}")).scalar_one()
                # Server-side hashes compare complete records without returning personal fields.
                result["fingerprints"][table] = connection.execute(text(
                    f"SELECT md5(coalesce(string_agg(h, '' ORDER BY h), '')) "
                    f"FROM (SELECT md5(row_to_json(t)::text) h FROM {name} t) rows"
                )).scalar_one()
                columns = inspector.get_columns(table, schema="public")
                foreign_keys = inspector.get_foreign_keys(table, schema="public")
                result["schema"][table] = {
                    "columns": [(c["name"], str(c["type"]), c["nullable"], c["default"]) for c in columns],
                    "foreign_keys": foreign_keys,
                    "pk": inspector.get_pk_constraint(table, schema="public"),
                    "unique": inspector.get_unique_constraints(table, schema="public"),
                    "checks": inspector.get_check_constraints(table, schema="public"),
                }
                for fk in foreign_keys:
                    present = " AND ".join(f"c.{quote(c)} IS NOT NULL" for c in fk["constrained_columns"])
                    match = " AND ".join(
                        f"p.{quote(p)} = c.{quote(c)}" for c, p in zip(fk["constrained_columns"], fk["referred_columns"])
                    )
                    parent = quote(fk.get("referred_schema") or "public") + "." + quote(fk["referred_table"])
                    result["orphans"] += connection.execute(text(
                        f"SELECT count(*) FROM {name} c WHERE {present} AND NOT EXISTS "
                        f"(SELECT 1 FROM {parent} p WHERE {match})"
                    )).scalar_one()
            result["revision"] = connection.execute(text("SELECT version_num FROM alembic_version")).scalar_one()
            result["jeremy"] = connection.execute(text("SELECT count(*) FROM users WHERE full_name='Jeremy Myers'")).scalar_one()
            result["request5"] = connection.execute(text("SELECT count(*) FROM fundraising_requests WHERE request_id=5")).scalar_one()
            result["donation_totals"] = [tuple(map(str, row)) for row in connection.execute(text(
                "SELECT verification_status, count(*), coalesce(sum(amount),0) "
                "FROM donation_records GROUP BY verification_status ORDER BY verification_status"
            ))]
            result["payment_totals"] = [tuple(map(str, row)) for row in connection.execute(text(
                "SELECT disbursement_status, count(*), coalesce(sum(amount_disbursed),0) "
                "FROM disbursements GROUP BY disbursement_status ORDER BY disbursement_status"
            ))]
            result["balance_mismatches"] = connection.execute(text(
                "SELECT count(*) FROM fundraising_requests r WHERE r.amount_raised <> "
                "(SELECT coalesce(sum(d.amount),0) FROM donation_records d WHERE d.request_id=r.request_id "
                "AND d.verification_status='verified')"
            )).scalar_one()
            result["overspent_campaigns"] = connection.execute(text(
                "SELECT count(*) FROM fundraising_requests r WHERE "
                "(SELECT coalesce(sum(p.amount_disbursed),0) FROM disbursements p "
                "WHERE p.request_id=r.request_id AND p.disbursement_status IN ('pending','disbursed')) > "
                "(SELECT coalesce(sum(d.amount),0) FROM donation_records d WHERE d.request_id=r.request_id "
                "AND d.verification_status='verified')"
            )).scalar_one()
    finally:
        engine.dispose()
    return result


def main(allow_added_sessions=False):
    from dotenv import dotenv_values
    from sqlalchemy.engine import make_url
    url = make_url(dotenv_values(ROOT / ".env.development.local").get("DEV_DATABASE_URL", ""))
    if (url.host, url.port or 5432, url.database, url.username) != (
        "127.0.0.1", 5432, "campusaid_dev", "campusaid_dev_app"
    ):
        raise RuntimeError("Unexpected development configuration")
    source = inventory(url)
    print("SOURCE_READ_ONLY_CHECK_COMPLETE", flush=True)
    restored = inventory(url.set(database="campusaid_restore_check"))
    for label, data in (("source", source), ("restored", restored)):
        app = [t for t in data["schema"] if t != "alembic_version"]
        print(label, "tables", len(app), "columns", sum(len(data["schema"][t]["columns"]) for t in app),
              "foreign_keys", sum(len(data["schema"][t]["foreign_keys"]) for t in app))
        assert (len(app), sum(len(data["schema"][t]["columns"]) for t in app),
                sum(len(data["schema"][t]["foreign_keys"]) for t in app)) == (18, 188, 29)
    print("TABLE_COUNTS", json.dumps(source["counts"], sort_keys=True))
    if allow_added_sessions:
        # Local logins since the backup may append refresh sessions. Verify every
        # backed-up row still matches; never waive differences in application data.
        from seed_unn_demo import existing_rows
        from sqlalchemy import create_engine
        fingerprints = {}
        for label, target in (("source", url), ("restored", url.set(database="campusaid_restore_check"))):
            engine = create_engine(target)
            try:
                with engine.connect() as connection:
                    connection.exec_driver_sql("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY")
                    fingerprints[label] = existing_rows(connection)
            finally:
                engine.dispose()
        for table, rows in fingerprints["restored"].items():
            assert all(fingerprints["source"][table].get(pk) == digest for pk, digest in rows.items()), "An original record differs"
            if table != "refresh_tokens":
                assert fingerprints["source"][table] == rows, "Application records changed since backup"
        extra = source["counts"]["refresh_tokens"] - restored["counts"]["refresh_tokens"]
        assert extra >= 0
        print("ADDITIONAL_LOCAL_LOGIN_SESSIONS", extra, "All backed-up records unchanged")
    for key in source:
        if source[key] != restored[key]:
            if allow_added_sessions and key in {"counts", "fingerprints"}:
                assert all(source[key][t] == restored[key][t] for t in restored[key] if t != "refresh_tokens")
                continue
            print("COMPARISON_FAILED", key)
            raise RuntimeError("Restore differs; no seed writes permitted")
    if source["revision"] != "20261022_09" or source["orphans"] or source["balance_mismatches"] or source["overspent_campaigns"]:
        raise RuntimeError("Integrity prerequisite failed")
    print("DONATION_TOTALS", json.dumps(source["donation_totals"]))
    print("PAYMENT_TOTALS", json.dumps(source["payment_totals"]))
    print("ALL_BACKED_UP_RECORD_FINGERPRINTS_AND_SCHEMA_MATCH")
    print("JEREMY", source["jeremy"], "REQUEST5", source["request5"], "ORPHANS", source["orphans"])
    print("RESTORE_VERIFIED_NO_SEED_WRITES")
    return source


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        # SQLAlchemy exception strings may contain credentials or record values.
        print("RESTORE_CHECK_STOPPED", type(error).__name__, "No records modified.")
        original = getattr(error, "orig", None)
        print("SQLSTATE", getattr(original, "pgcode", None) or getattr(original, "sqlstate", None))
        sys.exit(1)
