"""No connection/provisioning; regression for PostgreSQL inet formatting."""
import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location("local_pg_setup", Path(__file__).resolve().parents[1] / "scripts/setup_local_postgres.py")
setup = importlib.util.module_from_spec(spec)
spec.loader.exec_module(setup)


class LocalPostgresSetupTests(unittest.TestCase):
    def test_plain_and_masked_loopback_on_postgresql18(self):
        for address in ("127.0.0.1", "127.0.0.1/32", "::1", "::1/128"):
            with self.subTest(address=address):
                setup.validate_server(address,180006)

    def test_other_addresses_and_versions_are_rejected(self):
        for address,version in (("192.0.2.1",180006),("127.0.0.1",170006),("127.0.0.1",190001),(None,180006),("127.0.0.1","invalid")):
            with self.subTest(address=address,version=version):
                with self.assertRaises(RuntimeError):
                    setup.validate_server(address,version)
