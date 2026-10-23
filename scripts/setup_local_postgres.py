"""Interactive, local-only provisioning. Run in your own PowerShell terminal.

Never run through chat with a password argument. No migrations or real-data copies.
"""
import getpass
import ipaddress
import os
from pathlib import Path
import secrets
import subprocess
import sys

import psycopg2
from psycopg2 import sql

ROOT = Path(__file__).resolve().parents[1]
DATABASE = "campusaid_dev"
ROLE = "campusaid_dev_app"


def validate_server(address, version):
    """PostgreSQL inet text may include /32 or /128; validate the IP, not formatting."""
    try:
        parsed = ipaddress.ip_interface(str(address)).ip
        valid_address = str(parsed) in {"127.0.0.1", "::1"}
        major = int(version) // 10000
    except (ValueError, TypeError):
        raise RuntimeError("Could not validate the local server identity. Nothing provisioned.") from None
    if not valid_address or major != 18:
        raise RuntimeError(f"Unexpected server: loopback={valid_address}, PostgreSQL major={major}; expected local PostgreSQL 18. Nothing provisioned.")


def protect(path):
    if os.name == "nt":
        account = subprocess.check_output(["whoami"], text=True).strip()
        subprocess.run(["icacls", str(path), "/inheritance:r", "/grant:r", f"{account}:(F)"],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    else:
        path.chmod(0o700 if path.is_dir() else 0o600)


def main():
    config = ROOT / ".env.development.local"
    frontend = ROOT / "frontend" / ".env.development.local"
    if config.exists() or frontend.exists():
        raise RuntimeError("A development file already exists. Stop for review; nothing was overwritten.")
    print("Local PostgreSQL only: 127.0.0.1:5432. Production is never read or contacted.")
    print("Enter your local PostgreSQL postgres administrator password below; input is hidden.")
    administrator_password = getpass.getpass("Local PostgreSQL password: ")
    connection = psycopg2.connect(host="127.0.0.1", port=5432, dbname="postgres", user="postgres",
        password=administrator_password, connect_timeout=5, application_name="campusaid-local-provision")
    del administrator_password
    connection.autocommit = True
    password = secrets.token_urlsafe(36)
    with connection:
        with connection.cursor() as cursor:
            cursor.execute("SELECT host(inet_server_addr()), current_setting('server_version_num')::int")
            address, version = cursor.fetchone()
            validate_server(address, version)
            cursor.execute("SELECT 1 FROM pg_database WHERE datname=%s", (DATABASE,))
            if cursor.fetchone():
                raise RuntimeError("campusaid_dev already exists. Stop for review; no overwrite allowed.")
            cursor.execute("SELECT 1 FROM pg_roles WHERE rolname=%s", (ROLE,))
            if cursor.fetchone():
                raise RuntimeError("Development role already exists. Stop for review; no password reset allowed.")
    # CREATE DATABASE must run outside a transaction. Never alter any existing DB.
    with connection.cursor() as cursor:
        cursor.execute(sql.SQL("CREATE ROLE {} LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS PASSWORD %s").format(sql.Identifier(ROLE)), (password,))
        cursor.execute(sql.SQL("CREATE DATABASE {} OWNER {} TEMPLATE template0").format(sql.Identifier(DATABASE), sql.Identifier(ROLE)))
        cursor.execute(sql.SQL("REVOKE ALL ON DATABASE {} FROM PUBLIC").format(sql.Identifier(DATABASE)))
    connection.close()
    private = ROOT / ".local-defense"
    private.mkdir(exist_ok=True)
    protect(private)
    evidence = private / "evidence"
    evidence.mkdir(exist_ok=True)
    protect(evidence)
    # Exclusive writes only; generated secrets are never returned to the terminal.
    with config.open("x", encoding="utf-8") as output:
        output.write("ENVIRONMENT=development\n")
        output.write(f"DEV_DATABASE_URL=postgresql+psycopg2://{ROLE}:{password}@127.0.0.1:5432/{DATABASE}\n")
        output.write(f"JWT_SECRET_KEY={secrets.token_urlsafe(48)}\n")
        output.write("FRONTEND_URL=http://127.0.0.1:5179\nSTORAGE_BACKEND=local\n")
        output.write(f"LOCAL_STORAGE_ROOT={evidence.as_posix()}\n")
        output.write("CLOUDINARY_CLOUD_NAME=\nCLOUDINARY_API_KEY=\nCLOUDINARY_API_SECRET=\n")
    protect(config)
    with frontend.open("x", encoding="utf-8") as output:
        output.write("VITE_API_URL=http://127.0.0.1:8019\nVITE_FRONTEND_URL=http://127.0.0.1:5179\nVITE_OFFLINE_MODE=true\n")
    print("Created empty campusaid_dev and a non-superuser development role.")
    print("Private development files saved; credentials were not displayed.")
    print("No migrations run. Return to chat and say: Local PostgreSQL provisioning completed.")


if __name__ == "__main__":
    try:
        main()
    except (Exception, KeyboardInterrupt) as error:
        # Driver errors may contain connection details or rendered SQL: never echo them.
        print(f"Setup stopped ({type(error).__name__}). No secrets displayed.")
        if type(error) is RuntimeError:
            print(str(error))
        print("Do not rerun blindly if provisioning partly completed; ask for a local-only review.")
        sys.exit(1)
