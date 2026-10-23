"""Pure configuration checks: no database connection or credentials."""
import unittest
from backend.environment import select_database


class EnvironmentSelectionTests(unittest.TestCase):
    def test_local_does_not_accept_production_database_url(self):
        with self.assertRaises(RuntimeError):
            select_database({"ENVIRONMENT":"development","DATABASE_URL":"postgresql://synthetic.invalid/live"})

    def test_local_requires_postgresql_dev_target(self):
        with self.assertRaises(RuntimeError):
            select_database({"DEV_DATABASE_URL":"sqlite:///./campusaid.db"})
        value="postgresql://127.0.0.1:55432/campusaid_dev"
        self.assertEqual(select_database({"DEV_DATABASE_URL":value}),value)

    def test_offline_development_rejects_remote_postgresql(self):
        with self.assertRaisesRegex(RuntimeError,"loopback"):
            select_database({"DEV_DATABASE_URL":"postgresql://synthetic.example.invalid/campusaid_dev"})

    def test_same_database_with_different_credentials_is_rejected(self):
        with self.assertRaises(RuntimeError):
            select_database({"DEV_DATABASE_URL":"postgresql://demo:changed@synthetic.invalid/live"},"postgresql://other:secret@synthetic.invalid/live")

    def test_production_uses_only_explicit_production_target(self):
        value="postgresql://synthetic.invalid/live"
        self.assertEqual(select_database({"ENVIRONMENT":"production","DATABASE_URL":value,"DEV_DATABASE_URL":"postgresql://127.0.0.1/demo"}),value)
        with self.assertRaises(RuntimeError):
            select_database({"ENVIRONMENT":"production","DEV_DATABASE_URL":value})

    def test_error_never_contains_supplied_secret(self):
        secret="SYNTHETIC-DO-NOT-PRINT"
        with self.assertRaises(RuntimeError) as error:
            select_database({"DATABASE_URL":f"postgresql://demo:{secret}@synthetic.invalid/live"})
        self.assertNotIn(secret,str(error.exception))

    def test_neon_pooler_alias_cannot_bypass_separation(self):
        with self.assertRaises(RuntimeError):
            select_database({"DEV_DATABASE_URL":"postgresql://ep-synthetic-pooler.example.neon.tech/live"},"postgresql://ep-synthetic.example.neon.tech/live")
