"""Read-only, synthetic-only Member 1 database views; no backend/config import."""
import json
from pathlib import Path
import sqlite3
import sys
import tempfile

folder = Path(sys.argv[1]).resolve()
assert folder.parent == Path(tempfile.gettempdir()).resolve()
assert folder.name.startswith("campusaid-stage1b-browser-")
target = folder / "synthetic.sqlite3"
assert target.is_file()
db = sqlite3.connect(target.as_uri() + "?mode=ro", uri=True)
db.execute("PRAGMA query_only=ON")
assert db.execute("SELECT email FROM users WHERE user_id=3").fetchone() == ("synthetic3@example.com",)
mode = sys.argv[2] if len(sys.argv) > 2 else "inventory"
if mode == "inventory":
    names = [row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' AND name != 'alembic_version' ORDER BY name")]
    result = {"revision": db.execute("SELECT version_num FROM alembic_version").fetchone()[0], "tables": []}
    for name in names:
        result["tables"].append({"name": name, "columns": db.execute(f'PRAGMA table_info("{name}")').fetchall(), "foreign_keys": db.execute(f'PRAGMA foreign_key_list("{name}")').fetchall(), "indexes": db.execute(f'PRAGMA index_list("{name}")').fetchall(), "synthetic_row_count": db.execute(f'SELECT COUNT(*) FROM "{name}"').fetchone()[0]})
    result["application_tables"] = len(names)
    result["application_columns"] = sum(len(row["columns"]) for row in result["tables"])
    result["foreign_keys"] = sum(len(row["foreign_keys"]) for row in result["tables"])
    result["foreign_key_errors"] = db.execute("PRAGMA foreign_key_check").fetchall()
elif mode == "latest":
    result = db.execute("SELECT request_id,student_id,title,amount_needed,application_status,campaign_status FROM fundraising_requests ORDER BY request_id DESC LIMIT 5").fetchall()
elif mode == "trace":
    rid = int(sys.argv[3])
    result = {"application": db.execute("SELECT request_id,student_id,amount_needed,amount_raised,application_status,campaign_status FROM fundraising_requests WHERE request_id=?", (rid,)).fetchall()}
    for table, columns in {"verification_documents": "document_id,request_id,document_type", "verification_checklists": "checklist_id,request_id,admin_id,student_status_pathway,evidence_pathway,decision_recorded", "donation_records": "donation_id,request_id,donor_id,amount,verification_status", "disbursements": "disbursement_id,request_id,admin_id,amount_disbursed,disbursement_status"}.items():
        result[table] = db.execute(f"SELECT {columns} FROM {table} WHERE request_id=?", (rid,)).fetchall()
else:
    raise ValueError("Choose inventory, latest or trace with a numeric request ID")
db.close()
print(json.dumps(result, indent=2))
