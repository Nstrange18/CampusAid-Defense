"""Migration regressions using disposable SQLite files and synthetic data only.

No .env loading, production connection, or original campusaid.db access.
Every mutation/upgrade helper first makes a SQLite backup. Scratch directories
are retained for review, including before-failure backups.
"""
import os
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import sqlalchemy as sa
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from alembic import command
from alembic.config import Config
from alembic.migration import MigrationContext
from alembic.autogenerate import compare_metadata

ROOT = Path(__file__).resolve().parents[1]
HEAD = "20261022_09"
SIX_REQUIRED = {
    "fundraising_requests": (
        "public_display_preference", "public_consent",
        "application_status", "campaign_status",
    ),
    "verification_checklists": (
        "disability_evidence_confirmed", "support_need_confirmed",
    ),
}


class MigrationTests(unittest.TestCase):
    def setUp(self):
        self.scratch = Path(tempfile.mkdtemp(prefix="campusaid-stage1b-"))
        self.path = self.scratch / "disposable.sqlite3"
        self.backups = []
        self.environment = patch.dict(os.environ, {
            "DATABASE_URL": "sqlite:///" + self.path.as_posix(),
            "ENVIRONMENT": "development",
            "JWT_SECRET_KEY": "synthetic-migration-tests-not-a-production-key",
        })
        self.environment.start()
        from backend import models
        from backend.database import Base
        self.models, self.base = models, Base
        with sqlite3.connect(self.path):
            pass

    def tearDown(self):
        self.environment.stop()
        # Retain only disposable artifacts; never delete a user database.

    def backup(self):
        target = self.scratch / f"before-{len(self.backups)}.sqlite3"
        self.assertFalse(target.exists())
        with sqlite3.connect(self.path.as_uri() + "?mode=ro", uri=True) as source:
            with sqlite3.connect(target) as destination:
                source.backup(destination)
        self.backups.append(target)

    def execute(self, sql, parameters=()):
        self.backup()
        with sqlite3.connect(self.path) as conn:
            conn.execute("PRAGMA foreign_keys=ON")
            conn.execute(sql, parameters)

    def fixture(self, name="legacy_schema.sql"):
        self.backup()
        with sqlite3.connect(self.path) as conn:
            conn.execute("PRAGMA foreign_keys=ON")
            conn.executescript((ROOT / "tests" / "fixtures" / name).read_text())

    def upgrade(self, revision="head"):
        self.backup()
        cfg = Config(str(ROOT / "alembic.ini"))
        cfg.set_main_option("script_location", str(ROOT / "migrations"))
        cfg.set_main_option("sqlalchemy.url", "sqlite:///" + self.path.as_posix())
        command.upgrade(cfg, revision)

    def engine(self):
        return sa.create_engine("sqlite:///" + self.path.as_posix())

    def rows(self, sql):
        with sqlite3.connect(self.path.as_uri() + "?mode=ro", uri=True) as conn:
            conn.execute("PRAGMA query_only=ON")
            return conn.execute(sql).fetchall()

    def seed_accounts(self):
        for identifier, role in ((1, "student"), (2, "donor"), (3, "admin")):
            self.execute(
                "INSERT INTO users(user_id,full_name,email,phone_number,password_hash,role,created_at) "
                "VALUES(?,?,?,?,?,?,?)",
                (identifier, "Synthetic account", f"synthetic{identifier}@example.invalid",
                 "00000000000", "NOT-A-LOGIN-HASH", role, "2026-01-01 00:00:00"),
            )
        self.execute(
            "INSERT INTO students(student_id,user_id,matric_number,department,faculty,level,student_status) "
            "VALUES(1,1,'DEMO/001','Demo','Demo','300','active')"
        )
        self.execute("INSERT INTO donors(donor_id,user_id,donor_type) VALUES(1,2,'individual')")
        self.execute(
            "INSERT INTO administrators(admin_id,user_id,staff_id,position) "
            "VALUES(1,3,'DEMO-ADMIN','Synthetic administrator')"
        )

    def seed_request(self, identifier=1, status="completed"):
        self.execute(
            "INSERT INTO fundraising_requests(request_id,student_id,title,description,amount_needed,"
            "amount_raised,purpose,status,reason_for_request,urgency_level,parent_or_guardian_occupation,"
            "previous_support_received,supporting_statement,date_submitted) "
            "VALUES(?,1,'Synthetic request','Dummy private text',150,150,'assistive_technology',?,"
            "'Dummy','medium','Legacy dummy','no','Dummy public story','2026-01-01 00:00:00')",
            (identifier, status),
        )

    def seed_finances(self):
        self.execute(
            "INSERT INTO verification_documents(document_id,request_id,document_type,file_path) "
            "VALUES(1,1,'approved_alternative','https://example.invalid/dummy.pdf')"
        )
        self.execute(
            "INSERT INTO verification_checklists(checklist_id,request_id,admin_id,documents_reviewed) "
            "VALUES(1,1,1,1)"
        )
        for identifier, amount in ((1, 100.50), (2, 49.50)):
            self.execute(
                "INSERT INTO donation_records(donation_id,donor_id,request_id,amount,transaction_reference,"
                "verification_status,verified_by) VALUES(?,1,1,?,?,'verified',1)",
                (identifier, amount, f"SYNTHETIC-{identifier}"),
            )
        self.execute(
            "INSERT INTO disbursements(disbursement_id,request_id,admin_id,recipient_type,recipient_name,"
            "amount_disbursed,payment_reference,disbursement_status) "
            "VALUES(1,1,1,'school','Synthetic institution',150,'SYNTHETIC-PAYOUT','disbursed')"
        )

    def assert_schema(self):
        engine = self.engine()
        try:
            with engine.connect() as conn:
                inspector = sa.inspect(conn)
                self.assertEqual(set(inspector.get_table_names()) - {"alembic_version"},
                                 set(self.base.metadata.tables))
                self.assertEqual(sum(len(inspector.get_columns(t)) for t in self.base.metadata.tables), 188)
                self.assertEqual(sum(len(inspector.get_foreign_keys(t)) for t in self.base.metadata.tables), 29)
                self.assertEqual(conn.exec_driver_sql("PRAGMA foreign_keys").scalar(), 1)
                self.assertEqual(conn.exec_driver_sql("SELECT version_num FROM alembic_version").scalar(), HEAD)
                self.assertEqual(compare_metadata(
                    MigrationContext.configure(conn, opts={"compare_type": True, "compare_server_default": True}),
                    self.base.metadata,
                ), [])
                for table, names in SIX_REQUIRED.items():
                    cols = {c["name"]: c for c in inspector.get_columns(table)}
                    for name in names:
                        self.assertFalse(cols[name]["nullable"], (table, name))
                        self.assertIsNotNone(cols[name]["default"], (table, name))
                unique = {
                    (t, tuple(i["column_names"]))
                    for t in self.base.metadata.tables
                    for i in inspector.get_indexes(t) if i["unique"]
                }
                self.assertEqual(unique, {
                    ("users", ("email",)), ("students", ("matric_number",)),
                    ("administrators", ("staff_id",)), ("donation_records", ("transaction_reference",)),
                    ("admin_invite_tokens", ("token",)), ("refresh_tokens", ("token_hash",)),
                    ("disbursements", ("payment_reference",)),
                })
        finally:
            engine.dispose()

    def test_fresh_database_has_complete_matching_schema(self):
        self.upgrade()
        self.assert_schema()
        self.upgrade()
        self.assert_schema()

    def test_old_schema_preserves_finances_and_adds_required_columns(self):
        self.fixture()
        self.seed_accounts()
        self.seed_request()
        self.seed_finances()
        before = {
            "donations": self.rows("SELECT donation_id,donor_id,request_id,amount,transaction_reference,verification_status,verified_by FROM donation_records ORDER BY donation_id"),
            "payouts": self.rows("SELECT disbursement_id,request_id,amount_disbursed,payment_reference FROM disbursements"),
            "documents": self.rows("SELECT document_id,request_id,file_path FROM verification_documents"),
            "checklists": self.rows("SELECT checklist_id,request_id,admin_id FROM verification_checklists"),
        }
        self.upgrade()
        self.assert_schema()
        self.assertEqual(self.rows("SELECT donation_id,donor_id,request_id,amount,transaction_reference,verification_status,verified_by FROM donation_records ORDER BY donation_id"), before["donations"])
        self.assertEqual(self.rows("SELECT disbursement_id,request_id,amount_disbursed,payment_reference FROM disbursements"), before["payouts"])
        self.assertEqual(self.rows("SELECT document_id,request_id,file_path FROM verification_documents"), before["documents"])
        self.assertEqual(self.rows("SELECT checklist_id,request_id,admin_id FROM verification_checklists"), before["checklists"])
        self.assertEqual(self.rows("SELECT account_status FROM users"), [("active",)] * 3)
        self.assertEqual(self.rows("SELECT is_super_admin FROM administrators"), [(0,)])
        self.assertEqual(self.rows("SELECT status,application_status,campaign_status,amount_raised FROM fundraising_requests"),
                         [("completed", "approved", "funded", 150)])

    def test_missing_legacy_lifecycles_map_correctly(self):
        self.fixture()
        self.seed_accounts()
        for i, status in enumerate(("pending", "approved", "rejected", "completed"), 1):
            self.seed_request(i, status)
        self.upgrade()
        self.assertEqual(self.rows("SELECT application_status,campaign_status FROM fundraising_requests ORDER BY request_id"),
                         [("submitted", "unpublished"), ("approved", "active"),
                          ("rejected", "unpublished"), ("approved", "funded")])

    def test_all_modern_states_survive_historical_backfill(self):
        self.upgrade("20260904_02")
        self.seed_accounts()
        applications = ("submitted", "under_review", "changes_requested", "approved", "rejected", "withdrawn")
        campaigns = ("unpublished", "active", "paused", "funded", "closed", "cancelled")
        expected = []
        for i, (application, campaign) in enumerate(
            ((a, c) for a in applications for c in campaigns), 1
        ):
            self.seed_request(i, "completed")
            self.execute(
                "UPDATE fundraising_requests SET application_status=?,campaign_status=? WHERE request_id=?",
                (application, campaign, i),
            )
            expected.append((application, campaign))
        self.upgrade()
        self.assertEqual(self.rows("SELECT application_status,campaign_status FROM fundraising_requests ORDER BY request_id"), expected)

    def test_already_stamped_old_head_gets_forward_correction(self):
        self.fixture()
        self.seed_accounts()
        self.seed_request()
        self.upgrade("20260906_05")
        self.assertNotIn("is_super_admin", [r[1] for r in self.rows("PRAGMA table_info(administrators)")])
        self.upgrade()
        self.assert_schema()

    def test_pre_correction_nullable_schema_is_normalized_without_regranting(self):
        self.fixture("pre_stage1b_schema.sql")
        self.execute("INSERT INTO alembic_version(version_num) VALUES('20260906_05')")
        self.seed_accounts()
        self.seed_request()
        self.seed_finances()
        self.execute("UPDATE fundraising_requests SET public_display_preference=NULL,public_consent=NULL,application_status=NULL,campaign_status=NULL")
        self.execute("UPDATE verification_checklists SET disability_evidence_confirmed=NULL,support_need_confirmed=NULL")
        self.execute("UPDATE administrators SET is_super_admin=1")
        self.execute("UPDATE users SET account_status='suspended',suspended_at='2026-01-01' WHERE user_id=3")
        self.upgrade()
        self.assert_schema()
        self.assertEqual(self.rows("SELECT public_display_preference,public_consent,application_status,campaign_status FROM fundraising_requests"),
                         [("first_name_initial", 0, "approved", "funded")])
        self.assertEqual(self.rows("SELECT disability_evidence_confirmed,support_need_confirmed FROM verification_checklists"), [(0, 0)])
        self.assertEqual(self.rows("SELECT is_super_admin FROM administrators"), [(1,)])
        self.assertEqual(self.rows("SELECT account_status FROM users WHERE user_id=3"), [("suspended",)])

    def test_forward_correction_preserves_paused_closed_and_changes_requested(self):
        self.fixture("pre_stage1b_schema.sql")
        self.execute("INSERT INTO alembic_version(version_num) VALUES('20260906_05')")
        self.seed_accounts()
        expected = [("approved", "paused"), ("approved", "closed"), ("changes_requested", "unpublished")]
        for i, (application, campaign) in enumerate(expected, 1):
            self.seed_request(i)
            self.execute("UPDATE fundraising_requests SET application_status=?,campaign_status=? WHERE request_id=?",
                         (application, campaign, i))
        self.upgrade()
        self.assertEqual(self.rows("SELECT application_status,campaign_status FROM fundraising_requests ORDER BY request_id"), expected)

    def test_legacy_values_in_new_state_columns_are_backfilled(self):
        self.fixture("pre_stage1b_schema.sql")
        self.execute("INSERT INTO alembic_version(version_num) VALUES('20260906_05')")
        self.seed_accounts()
        self.seed_request()
        self.execute("UPDATE fundraising_requests SET application_status='pending',campaign_status='completed'")
        self.upgrade()
        self.assertEqual(self.rows("SELECT application_status,campaign_status FROM fundraising_requests"), [("submitted", "funded")])

    def test_unknown_state_blocks_upgrade_without_changing_data(self):
        self.fixture()
        self.seed_accounts()
        self.seed_request()
        self.upgrade("20260904_02")
        self.execute("UPDATE fundraising_requests SET application_status='custom_review',campaign_status='paused'")
        with self.assertRaisesRegex(RuntimeError, "Unrecognized application_status"):
            self.upgrade()
        self.assertEqual(self.rows("SELECT application_status,campaign_status FROM fundraising_requests"), [("custom_review", "paused")])
        self.assertEqual(self.rows("SELECT version_num FROM alembic_version"), [("20260904_02",)])

    def test_unknown_legacy_status_with_missing_state_blocks_atomically(self):
        self.fixture()
        self.seed_accounts()
        self.seed_request(status="unrecognized_legacy")
        with self.assertRaisesRegex(RuntimeError, "Cannot infer"):
            self.upgrade()
        self.assertEqual(len(self.rows("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")), 12)
        self.assertEqual(self.rows("SELECT status FROM fundraising_requests"), [("unrecognized_legacy",)])

    def test_monetary_precision_issue_blocks_instead_of_rounding(self):
        self.fixture()
        self.seed_accounts()
        self.seed_request()
        self.execute("UPDATE fundraising_requests SET amount_needed=150.125")
        with self.assertRaisesRegex(RuntimeError, "precision review"):
            self.upgrade()
        self.assertEqual(self.rows("SELECT amount_needed FROM fundraising_requests"), [(150.125,)])
        self.assertNotIn("application_status", [r[1] for r in self.rows("PRAGMA table_info(fundraising_requests)")])

    def test_existing_orphans_block_before_migration(self):
        self.fixture()
        self.backup()
        # Deliberately corrupt only this disposable fixture to test the blocker.
        with sqlite3.connect(self.path) as conn:
            conn.execute("PRAGMA foreign_keys=OFF")
            conn.execute("INSERT INTO notifications(user_id,title,message) VALUES(999,'Dummy','Dummy')")
        with self.assertRaisesRegex(RuntimeError, "Existing SQLite foreign-key violations"):
            self.upgrade()
        self.assertEqual(self.rows("SELECT COUNT(*) FROM notifications"), [(1,)])
        self.assertEqual(len(self.rows("PRAGMA table_info(users)")), 7)

    def test_new_connections_enforce_foreign_keys_and_unique_constraints(self):
        self.upgrade()
        self.backup()
        engine = self.engine()
        try:
            with engine.connect() as first, engine.connect() as second:
                self.assertEqual(first.exec_driver_sql("PRAGMA foreign_keys").scalar(), 1)
                self.assertEqual(second.exec_driver_sql("PRAGMA foreign_keys").scalar(), 1)
                with self.assertRaises(IntegrityError):
                    first.execute(sa.text("INSERT INTO notifications(user_id,title,message) VALUES(999,'Dummy','Dummy')"))
                first.rollback()
            self.seed_accounts()
            with engine.connect() as conn:
                with self.assertRaises(IntegrityError):
                    conn.execute(sa.text("INSERT INTO users(full_name,email,phone_number,password_hash,role) VALUES('Dummy','synthetic1@example.invalid','000','dummy','donor')"))
                conn.rollback()
                with self.assertRaises(IntegrityError):
                    conn.execute(sa.text("INSERT INTO fundraising_requests(student_id,title,description,amount_needed,purpose,reason_for_request,urgency_level,supporting_statement,public_consent) VALUES(1,'Dummy','Dummy',1,'Dummy','Dummy','medium','Dummy',NULL)"))
                conn.rollback()
        finally:
            engine.dispose()

    def test_non_sqlite_driver_receives_no_pragma(self):
        from backend.database import enable_sqlite_foreign_keys
        driver = Mock()
        enable_sqlite_foreign_keys(driver, None)
        driver.cursor.assert_not_called()

    def test_platform_administrator_legacy_permission_flag(self):
        self.fixture()
        self.seed_accounts()
        self.upgrade()
        from backend import auth
        from fastapi import HTTPException
        engine = self.engine()
        try:
            with Session(engine) as db:
                user = db.get(self.models.User, 3)
                self.assertIs(auth.get_current_admin(user), user)
                with self.assertRaises(HTTPException) as denied:
                    auth.get_current_super_admin(user, db)
                self.assertEqual(denied.exception.status_code, 403)
                self.backup()
                user.admin.is_super_admin = True
                db.commit()
                self.assertIs(auth.get_current_super_admin(user, db), user)
        finally:
            engine.dispose()
        self.upgrade()
        self.assertEqual(self.rows("SELECT is_super_admin FROM administrators"), [(1,)])

    def test_missing_account_status_respects_existing_suspension_marker(self):
        self.fixture()
        self.seed_accounts()
        self.execute("ALTER TABLE users ADD COLUMN suspended_at DATETIME")
        self.execute("UPDATE users SET suspended_at='2026-01-01' WHERE user_id=3")
        self.upgrade()
        self.assertEqual(self.rows("SELECT account_status FROM users WHERE user_id=3"), [("suspended",)])

    def test_unsupported_schema_blocks_without_recreating_it(self):
        self.execute("CREATE TABLE fundraising_requests(request_id INTEGER PRIMARY KEY)")
        with self.assertRaisesRegex(RuntimeError, "Unsupported request schema"):
            self.upgrade()
        self.assertEqual(self.rows("PRAGMA table_info(fundraising_requests)"),
                         [(0, "request_id", "INTEGER", 0, None, 1)])
        self.assertEqual(len(self.rows("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")), 1)

    def test_missing_unique_index_requires_duplicate_review(self):
        self.fixture("pre_stage1b_schema.sql")
        self.execute("INSERT INTO alembic_version(version_num) VALUES('20260906_05')")
        self.execute("DROP INDEX ix_users_email")
        self.seed_accounts()
        with self.assertRaisesRegex(RuntimeError, "inspect duplicates"):
            self.upgrade()
        self.assertEqual(self.rows("SELECT version_num FROM alembic_version"), [("20260906_05",)])
        self.assertEqual(self.rows("SELECT COUNT(*) FROM users"), [(3,)])

    def test_shared_legacy_payout_references_and_profiles_are_preserved(self):
        self.fixture()
        self.seed_accounts()
        self.seed_request()
        self.seed_finances()
        self.execute("UPDATE disbursements SET amount_disbursed=75")
        self.execute("INSERT INTO disbursements(request_id,admin_id,recipient_type,recipient_name,amount_disbursed,payment_reference,disbursement_status) VALUES(1,1,'school','Synthetic second instalment',75,'SYNTHETIC-PAYOUT','disbursed')")
        self.execute("INSERT INTO students(user_id,matric_number,department,faculty,level) VALUES(1,'DEMO/SECOND','Demo','Demo','300')")
        self.upgrade("20261022_06")
        self.assertEqual(self.rows("SELECT COUNT(*),SUM(amount_disbursed) FROM disbursements WHERE payment_reference='SYNTHETIC-PAYOUT'"), [(2, 150)])
        self.assertEqual(self.rows("SELECT COUNT(*) FROM students WHERE user_id=1"), [(2,)])
        with self.assertRaisesRegex(RuntimeError, "Payout references need explicit reconciliation"):
            self.upgrade()
        self.assertEqual(self.rows("SELECT COUNT(*),SUM(amount_disbursed) FROM disbursements"), [(2, 150)])
        self.assertEqual(self.rows("SELECT version_num FROM alembic_version"), [("20261022_06",)])

    def test_backfill_of_one_dimension_keeps_the_other(self):
        self.fixture("pre_stage1b_schema.sql")
        self.execute("INSERT INTO alembic_version(version_num) VALUES('20260906_05')")
        self.seed_accounts()
        self.seed_request()
        self.execute("UPDATE fundraising_requests SET application_status=NULL,campaign_status='closed'")
        self.upgrade()
        self.assertEqual(self.rows("SELECT application_status,campaign_status FROM fundraising_requests"), [("approved", "closed")])


if __name__ == "__main__":
    unittest.main()

