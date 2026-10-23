"""Separate local PostgreSQL configuration from production; never log URLs."""
import os
from pathlib import Path
import tempfile
from dotenv import dotenv_values, load_dotenv
from sqlalchemy.engine import make_url

ROOT = Path(__file__).resolve().parents[1]


def database_identity(value):
    """Credential-independent identity used only for internal safety checks."""
    try:
        url = make_url(value)
        host = (url.host or "").lower()
        if host.endswith(".neon.tech"):
            host = host.replace("-pooler.", ".")
        return (url.get_backend_name(), host, url.database)
    except Exception:
        raise RuntimeError("Invalid database configuration; URL withheld") from None


def disposable_sqlite(value):
    try:
        url = make_url(value)
        if url.get_backend_name() != "sqlite" or not url.database:
            return False
        target = Path(url.database).resolve()
        return target.parent.parent == Path(tempfile.gettempdir()).resolve() and target.parent.name.startswith("campusaid-stage1b-")
    except Exception:
        return False


def select_database(values, production_reference=None):
    environment = values.get("ENVIRONMENT", "development").strip().lower()
    if environment not in {"development", "test", "production"}:
        raise RuntimeError("ENVIRONMENT must be development, test or production")
    if environment == "production":
        value = values.get("DATABASE_URL")
        if not value or database_identity(value)[0] != "postgresql":
            raise RuntimeError("Production requires an explicit PostgreSQL DATABASE_URL")
        return value
    value = values.get("DEV_DATABASE_URL")
    if value:
        if database_identity(value)[0] != "postgresql":
            raise RuntimeError("DEV_DATABASE_URL must select a separate PostgreSQL development/test database")
        if make_url(value).host not in {"localhost", "127.0.0.1", "::1"}:
            raise RuntimeError("Offline development requires local PostgreSQL on a loopback host; remote development targets are refused")
        for reference in (production_reference, values.get("DATABASE_URL")):
            if reference and database_identity(value) == database_identity(reference):
                raise RuntimeError("Development database matches a production/generic target; select a separate database")
        return value
    # Preserve the explicitly isolated regression/rehearsal runners only.
    candidate = values.get("DATABASE_URL", "")
    if disposable_sqlite(candidate):
        return candidate
    raise RuntimeError("Local startup requires DEV_DATABASE_URL for a separate PostgreSQL database. Root .env production credentials are not used. No migration was run.")


def configured_database():
    environment = os.getenv("ENVIRONMENT", "development").strip().lower()
    os.environ.setdefault("ENVIRONMENT", environment)
    # The root file may contain live Neon credentials. Local runs never load it.
    load_dotenv(ROOT / (".env" if environment == "production" else f".env.{environment}.local"), override=False)
    production_reference = dotenv_values(ROOT / ".env").get("DATABASE_URL") if environment != "production" else None
    # Explicit isolated runners remain independent of any local dev file.
    if environment != "production" and disposable_sqlite(os.getenv("DATABASE_URL", "")):
        return os.environ["DATABASE_URL"]
    return select_database(os.environ, production_reference)
