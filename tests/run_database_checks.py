"""Run backend checks with no network and only disposable database targets.

Usage from repository root: python -B tests/run_database_checks.py
"""
import hashlib
import asyncio
import os
from pathlib import Path
import socket
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.dont_write_bytecode = True
os.chdir(ROOT)
scratch = Path(tempfile.mkdtemp(prefix="campusaid-stage1b-run-"))
os.environ["DATABASE_URL"] = "sqlite:///" + (scratch / "bootstrap.sqlite3").as_posix()
os.environ["ENVIRONMENT"] = "development"
os.environ["STORAGE_BACKEND"] = "cloudinary"  # Existing provider-unit tests mock Cloudinary.
os.environ["JWT_SECRET_KEY"] = "synthetic-migration-tests-not-a-production-key"
for key in ("CLOUDINARY_CLOUD_NAME", "CLOUDINARY_API_KEY", "CLOUDINARY_API_SECRET"):
    os.environ[key] = ""  # Prevent a later dotenv import from loading real provider credentials.

# Windows creates a local socketpair for event-loop wakeups. Initialize that
# internal machinery before denying network connections; no HTTP server is used.
test_loop = asyncio.new_event_loop()
asyncio.set_event_loop(test_loop)


def no_network(*args, **kwargs):
    raise RuntimeError("Network prohibited in migration tests")


socket.socket.connect = no_network
socket.create_connection = no_network

from sqlalchemy.engine import Engine

original_connect = Engine.connect


def disposable_connect(self, *args, **kwargs):
    if self.dialect.name != "sqlite":
        raise RuntimeError("Non-SQLite connection prohibited in migration tests")
    target = Path(self.url.database).resolve()
    if (target.parent.parent != Path(tempfile.gettempdir()).resolve()
            or not target.parent.name.startswith("campusaid-stage1b-")):
        raise RuntimeError("Non-disposable database target prohibited")
    return original_connect(self, *args, **kwargs)


Engine.connect = disposable_connect
original_db = ROOT / "campusaid.db"
before = hashlib.sha256(original_db.read_bytes()).hexdigest() if original_db.exists() else None
suite = unittest.defaultTestLoader.discover(str(ROOT / "tests"))
result = unittest.TextTestRunner(verbosity=2).run(suite)
test_loop.close()
after = hashlib.sha256(original_db.read_bytes()).hexdigest() if original_db.exists() else None
print("ORIGINAL_DATABASE_UNCHANGED", before == after)
print("RESULT", result.testsRun, "tests;", len(result.failures), "failures;", len(result.errors), "errors")
sys.exit(0 if result.wasSuccessful() and before == after else 1)
