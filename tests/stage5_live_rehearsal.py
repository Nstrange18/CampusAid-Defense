"""Live HTTP rehearsal against stage3_browser_fixture.py ONLY; no app imports.

Usage: python -B tests/stage5_live_rehearsal.py <printed synthetic directory>
Creates synthetic records and evidence logs; never accepts an arbitrary API URL.
Start a fresh fixture per run. Provider uploads are metadata mocks, not storage.
"""
import csv
import hashlib
import io
import json
from pathlib import Path
import secrets
import sqlite3
import sys
import tempfile
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, build_opener, ProxyHandler, HTTPRedirectHandler

ROOT = Path(__file__).resolve().parents[1]
folder = Path(sys.argv[1]).resolve()
assert folder.parent == Path(tempfile.gettempdir()).resolve()
assert folder.name.startswith("campusaid-stage1b-browser-")
target = folder / "synthetic.sqlite3"
assert target.is_file() and target != (ROOT / "campusaid.db").resolve()
original = ROOT / "campusaid.db"
before = hashlib.sha256(original.read_bytes()).hexdigest()
connection = sqlite3.connect(target.as_uri() + "?mode=ro", uri=True)
assert connection.execute("SELECT email FROM users WHERE user_id=3").fetchone() == ("synthetic3@example.com",)
assert connection.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 3, "Fresh fixture required"
with sqlite3.connect(folder / "before-stage5.sqlite3") as backup:
    connection.backup(backup)
events = []


def check(name, condition, expected, observed):
    events.append(dict(name=name, result="PASS" if condition else "FAIL", expected=expected, observed=observed))
    if not condition:
        raise AssertionError(name)


class LocalOnlyRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise RuntimeError("Redirects prohibited in isolated rehearsal")


http = build_opener(ProxyHandler({}), LocalOnlyRedirect())
tokens = {}
seed = json.loads((folder / "admin-state.json").read_text())
tokens["admin"] = seed["origins"][0]["localStorage"][0]["value"]


def call(name, method, path, actor=None, payload=None, expected=200, form=False, multipart=None):
    assert path.startswith("/") and not path.startswith("//")
    headers = {"Origin": "http://127.0.0.1:5178"}
    if actor:
        headers["Authorization"] = "Bearer " + tokens[actor]
    if multipart:
        data, headers["Content-Type"] = multipart
    elif form:
        data = urlencode(payload).encode()
        headers["Content-Type"] = "application/x-www-form-urlencoded"
    else:
        data = json.dumps(payload).encode() if payload is not None else None
        headers["Content-Type"] = "application/json"
    try:
        response = http.open(Request("http://127.0.0.1:8018" + path, data=data, headers=headers, method=method), timeout=15)
    except HTTPError as failure:
        response = failure
    raw = response.read()
    check(name, response.code == expected, f"HTTP {expected}", f"HTTP {response.code}")
    if path == "/":
        check("Browser origin CORS", response.headers.get("Access-Control-Allow-Origin") == headers["Origin"], "local frontend origin", response.headers.get("Access-Control-Allow-Origin"))
    return json.loads(raw) if "application/json" in response.headers.get("Content-Type", "") else raw


def upload(name, path, actor, kind=None, bad=False):
    boundary = "SyntheticBoundary" + secrets.token_hex(8)
    data = b""
    if kind:
        data += f'--{boundary}\r\nContent-Disposition: form-data; name="document_type"\r\n\r\n{kind}\r\n'.encode()
    data += f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="synthetic.pdf"\r\nContent-Type: application/pdf\r\n\r\n'.encode()
    data += b"not a PDF" if bad else b"%PDF-1.4\nSynthetic receipt only; no payment or medical data.\n"
    data += f"\r\n--{boundary}--\r\n".encode()
    return call(name, "POST", path, actor, multipart=(data, "multipart/form-data; boundary=" + boundary), expected=400 if bad else 200)


def state(actor):
    # Synthetic test tokens are retained only in the temporary role-state file.
    value = {"cookies": [], "origins": [{"origin": "http://127.0.0.1:5178", "localStorage": [{"name": "campusaid_token", "value": tokens[actor]}]}]}
    (folder / f"stage5-{actor}-state.json").write_text(json.dumps(value))


try:
    call("API availability", "GET", "/")
    tables = [r[0] for r in connection.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' AND name != 'alembic_version' ORDER BY name")]
    fields = sum(len(connection.execute(f'PRAGMA table_info("{name}")').fetchall()) for name in tables)
    revision = connection.execute("SELECT version_num FROM alembic_version").fetchone()[0]
    check("Schema inventory", len(tables) == 15 and fields == 153 and revision == "20261022_08", "15 application tables, 153 columns, head 20261022_08", dict(tables=len(tables), columns=fields, revision=revision))
    password = secrets.token_urlsafe(24)  # Never printed or stored in the evidence log.
    for actor, role in (("student", "student"), ("rejected_student", "student"), ("donor", "donor")):
        payload = dict(full_name="Synthetic Stage Five " + actor, email=actor + "-stage5@example.com", phone_number="00000000000", password=password, role=role)
        if role == "student":
            payload.update(matric_number="SYNTHETIC-STAGE5-" + actor, department="Synthetic Department", faculty="Synthetic Faculty", level="300")
        call(actor + " registration", "POST", "/auth/register", payload=payload, expected=201)
        pair = call(actor + " login", "POST", "/auth/login", payload=dict(username=payload["email"], password=password), form=True)
        tokens[actor] = pair["access_token"]
        state(actor)
    invitation = call("Privileged admin invitation", "POST", "/admin/invite-links", "admin", expected=201)
    call("Invited standard admin registration", "POST", "/auth/register/admin-invite", payload=dict(token=invitation["token"], full_name="Synthetic Standard Administrator", email="standard-stage5@example.com", phone_number="00000000000", password=password, staff_id="STAGE5-002", position="Synthetic reviewer"), expected=201)
    tokens["standard"] = call("Standard admin login", "POST", "/auth/login", payload=dict(username="standard-stage5@example.com", password=password), form=True)["access_token"]
    state("standard")
    profile = call("Student profile", "GET", "/students/profile", "student")
    profile = call("Student profile edit", "PUT", "/students/profile", "student", dict(level="400"))
    check("Profile persisted", profile["level"] == "400", "400", profile["level"])
    request = dict(title="Synthetic Stage5 accessible study support", description="SYNTHETIC-PRIVATE-STAGE5 background only", amount_needed="150.00", purpose="Mobility support", urgency_level="medium", reason_for_request="Synthetic study access requirement only", supporting_statement="Synthetic private supporting statement only", support_need_description="Synthetic need for accessible study support", functional_impact="Synthetic barrier to accessing campus learning", requested_support_type="Mobility support", public_consent=True, public_display_preference="anonymous", public_story="Synthetic public campaign for accessible study. No real student or medical details.")
    req = call("Student application creation", "POST", "/students/requests", "student", request, expected=201)
    rid = req["request_id"]
    call("Duplicate open application blocked", "POST", "/students/requests", "student", request, expected=400)
    call("Approval without checklist blocked", "PUT", f"/admin/requests/{rid}/approve", "standard", {}, expected=400)
    identity = upload("Student identity evidence upload metadata mock", f"/students/requests/{rid}/documents", "student", "student_id_card")
    support = upload("One support-office pathway upload metadata mock", f"/students/requests/{rid}/documents", "student", "university_support_office")
    call("Administrator review", "GET", f"/admin/requests/{rid}", "standard")
    checks = dict(student_identity_confirmed=True, matric_number_confirmed=True, department_faculty_confirmed=True, documents_reviewed=True, disability_evidence_confirmed=True, support_need_confirmed=True, requested_amount_reasonable=True, duplicate_support_checked=True, student_status_pathway="student_id_card", evidence_pathway="university_support_office")
    call("Verification checklist saved", "POST", f"/admin/requests/{rid}/verification-checklist", "standard", checks)
    approved = call("Standard admin approves single pathway", "PUT", f"/admin/requests/{rid}/approve", "standard", {"reason": "Synthetic checklist and identity reviewed"})
    check("Approved and published", (approved["application_status"], approved["campaign_status"]) == ("approved", "active"), "approved / active", [approved["application_status"], approved["campaign_status"]])
    call("Approved tracking", "GET", f"/students/requests/{rid}", "student")
    docs = connection.execute("SELECT document_type FROM verification_documents WHERE request_id=?", (rid,)).fetchall()
    check("No compulsory disability photograph", sorted(r[0] for r in docs) == ["student_id_card", "university_support_office"], "identity plus one support pathway", sorted(r[0] for r in docs))
    call("Authorized private delivery disabled explicitly", "GET", f'/admin/documents/{identity["document_id"]}/access', "standard", expected=503)
    call("Donor evidence forbidden", "GET", f'/admin/documents/{identity["document_id"]}/access', "donor", expected=403)
    call("Other student evidence denied", "GET", f'/students/documents/{identity["document_id"]}/access', "rejected_student", expected=404)
    call("Anonymous evidence denied", "GET", f'/students/documents/{identity["document_id"]}/access', expected=401)
    other = call("Separate rejection application", "POST", "/students/requests", "rejected_student", {**request, "public_consent": False, "public_story": None}, expected=201)
    call("Rejection requires reason", "PUT", f'/admin/requests/{other["request_id"]}/reject', "standard", {}, expected=400)
    call("Application rejected", "PUT", f'/admin/requests/{other["request_id"]}/reject', "standard", {"reason": "Synthetic incomplete application demonstration"})
    tracking = call("Rejected tracking", "GET", f'/students/requests/{other["request_id"]}', "rejected_student")
    check("Rejection reason visible to owner", tracking["application_status"] == "rejected" and bool(tracking["admin_decision_reason"]), "rejected with reason", tracking["application_status"])
    campaign = call("Public campaign and official instructions", "GET", f"/campaigns/{rid}")
    check("Public privacy projection", "SYNTHETIC-PRIVATE-STAGE5" not in json.dumps(campaign) and campaign["student"]["full_name"] == "Anonymous student", "anonymous public story, no private narrative", "minimized" if "SYNTHETIC-PRIVATE-STAGE5" not in json.dumps(campaign) else "leaked")
    check("Synthetic official instructions", campaign["admin_payment_accounts"][0]["account_number"] == "0000000000", "dummy account only", "dummy account only")
    call("Unfunded funded override denied", "PUT", f"/admin/campaigns/{rid}", "standard", {"status": "funded"}, expected=409)
    call("Pause campaign", "PUT", f"/admin/campaigns/{rid}", "standard", {"status": "paused"})
    call("Donation on paused campaign denied", "POST", "/donors/donations", "donor", {"request_id": rid, "amount": "1.00", "transaction_reference": "SYNTHETIC-PAUSED"}, expected=409)
    call("Resume campaign", "PUT", f"/admin/campaigns/{rid}", "standard", {"status": "active"})
    amounts = [("100.10", "FIRST"), ("49.90", "SECOND"), ("25.00", "PENDING"), ("10.00", "REJECTED")]
    donations = []
    for amount, label in amounts:
        payload = dict(request_id=rid, amount=amount, transaction_reference="SYNTHETIC-STAGE5-" + label)
        item = call("Create " + label + " donation", "POST", "/donors/donations", "donor", payload, expected=201)
        donations.append(item["donation_id"])
    retry = call("Same reference recovers existing donation", "POST", "/donors/donations", "donor", dict(request_id=rid, amount="100.10", transaction_reference="SYNTHETIC-STAGE5-FIRST"), expected=201)
    check("Retry preserves record ID", retry["donation_id"] == donations[0], donations[0], retry["donation_id"])
    upload("Invalid proof fails after donation saved", f"/donors/donations/{donations[0]}/proof", "donor", bad=True)
    call("Verification without proof denied", "PUT", f"/admin/donations/{donations[0]}/verify", "standard", expected=400)
    for identifier in donations[:2]:
        upload("Proof recovery uses existing ID " + str(identifier), f"/donors/donations/{identifier}/proof", "donor")
    pending = call("Pending financial summary", "GET", f"/admin/records/financial-summary?campaign_id={rid}", "standard")
    check("Pending contributes zero", pending["totals"]["verified"] == "0.00", "0.00", pending["totals"]["verified"])
    call("Reject dummy donation", "PUT", f"/admin/donations/{donations[3]}/reject", "standard", {"reason": "Synthetic unmatched receipt"})
    for identifier in donations[:2]:
        call("Verify donation " + str(identifier), "PUT", f"/admin/donations/{identifier}/verify", "standard")
    call("Repeated verification controlled", "PUT", f"/admin/donations/{donations[0]}/verify", "standard", expected=409)
    call("Reject verified donation controlled", "PUT", f"/admin/donations/{donations[0]}/reject", "standard", {"reason": "Conflicting test decision"}, expected=409)
    payout = dict(request_id=rid, amount_disbursed="75.00", payment_reference="SYNTHETIC-STAGE5-PAYOUT", recipient_type="school", recipient_name="Synthetic institution")
    call("Standard admin payout forbidden", "POST", "/admin/disbursements", "standard", payout, expected=403)
    call("Student exception needs justification", "POST", "/admin/disbursements", "admin", {**payout, "recipient_type": "student_exception"}, expected=422)
    paid = call("Privileged external payment recorded", "POST", "/admin/disbursements", "admin", payout, expected=201)
    call("Duplicate payout reference controlled", "POST", "/admin/disbursements", "admin", payout, expected=409)
    call("Overspending denied", "POST", "/admin/disbursements", "admin", {**payout, "amount_disbursed": "100.00", "payment_reference": "SYNTHETIC-OVERSPEND"}, expected=409)
    upload("Synthetic payout receipt metadata", f'/admin/disbursements/{paid["disbursement_id"]}/evidence', "admin")
    call("Premature financial closure denied", "PUT", f"/admin/campaigns/{rid}", "standard", {"status": "closed"}, expected=409)
    summary = call("Known financial summary", "GET", f"/admin/records/financial-summary?campaign_id={rid}", "standard")
    expected_totals = dict(verified="150.00", pending="25.00", rejected="10.00", recorded_disbursed="75.00", reserved="0.00", remaining_verified="75.00", available_verified="75.00")
    check("Exact known balances", summary["totals"] == expected_totals, expected_totals, summary["totals"])
    snapshot = call("Saved calculated snapshot", "POST", f"/admin/records/financial-reports?campaign_id={rid}", "standard", expected=201)
    for kind, q in (("applications", "Synthetic Stage5"), ("donations", "SYNTHETIC-STAGE5-FIRST"), ("disbursements", "SYNTHETIC-STAGE5-PAYOUT")):
        filters = dict(kind=kind, q=q)
        if kind == "applications":
            filters["state"] = "approved"  # Rejection fixture intentionally shares the title.
        found = call(kind + " archive search", "GET", "/admin/records/archive?" + urlencode(filters), "standard")
        check(kind + " archive matched", found["total"] == 1, 1, found["total"])
    content = call("CSV endpoint content", "GET", f"/admin/records/financial-summary.csv?campaign_id={rid}", "standard")
    (folder / "stage5-api-response.csv").write_bytes(content)
    check("CSV contains known summary", b"150.00" in content and b"75.00" in content and b"SYNTHETIC-PRIVATE-STAGE5" not in content, "150.00 / 75.00, no private narrative", "content reconciled; API file is NOT a browser save")
    for actor in ("student", "rejected_student", "donor"):
        call(actor + " archive forbidden", "GET", "/admin/records/archive?kind=applications", actor, expected=403)
        call(actor + " CSV forbidden", "GET", "/admin/records/financial-summary.csv", actor, expected=403)
    notifications = call("Student notifications", "GET", "/notifications", "student")
    check("Student notified across workflow", any(n["title"] == "Fundraising Request Approved" for n in notifications) and any(n["title"] == "External Disbursement Recorded" for n in notifications), "approval and recorded payout notifications", [n["title"] for n in notifications])
    read = call("Mark own notification read", "PUT", f'/notifications/{notifications[0]["notification_id"]}/read', "student")
    check("Read state persisted", read["is_read"] is True, True, read["is_read"])
    call("Other actor notification denied", "PUT", f'/notifications/{notifications[0]["notification_id"]}/read', "donor", expected=404)
    trace = connection.execute("SELECT r.request_id,COUNT(DISTINCT v.checklist_id),COUNT(DISTINCT d.donation_id),COUNT(DISTINCT p.disbursement_id) FROM fundraising_requests r LEFT JOIN verification_checklists v ON v.request_id=r.request_id LEFT JOIN donation_records d ON d.request_id=r.request_id LEFT JOIN disbursements p ON p.request_id=r.request_id WHERE r.request_id=? GROUP BY r.request_id", (rid,)).fetchone()
    check("Linked database trace", tuple(trace) == (rid, 1, 4, 1), [rid, 1, 4, 1], list(trace))
    fk = connection.execute("PRAGMA foreign_key_check").fetchall()
    check("Fixture foreign key integrity", not fk, [], fk)
    (folder / "stage5-identifiers.json").write_text(json.dumps(dict(request_id=rid, rejected_request_id=other["request_id"], donation_ids=donations, disbursement_id=paid["disbursement_id"], report_id=snapshot["report_id"]), indent=2))
finally:
    connection.close()
    check("Original database unchanged", hashlib.sha256(original.read_bytes()).hexdigest() == before, "unchanged SHA256", "unchanged" if hashlib.sha256(original.read_bytes()).hexdigest() == before else "CHANGED")
    (folder / "stage5-live-results.json").write_text(json.dumps(events, indent=2))
    print(json.dumps(dict(checks=len(events), passed=sum(e["result"] == "PASS" for e in events), failures=[e for e in events if e["result"] == "FAIL"], evidence=str(folder / "stage5-live-results.json")), indent=2))
