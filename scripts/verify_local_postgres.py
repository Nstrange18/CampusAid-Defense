"""Guarded local schema inspection/migration; never selects root .env or Neon."""
import argparse
from datetime import datetime
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))


def main(migrate=False):
    from dotenv import dotenv_values
    from sqlalchemy import create_engine, inspect, text
    from sqlalchemy.engine import make_url
    values=dotenv_values(ROOT/".env.development.local")
    value=values.get("DEV_DATABASE_URL","")
    url=make_url(value)
    if url.host not in {"127.0.0.1","localhost","::1"} or url.database!="campusaid_dev" or url.username!="campusaid_dev_app":
        raise RuntimeError("Refusing an unexpected development target")
    for key,item in values.items():
        if item is not None:
            os.environ[key]=item
    os.environ["ENVIRONMENT"]="development"
    engine=create_engine(value)
    with engine.connect() as connection:
        connection.exec_driver_sql("SET TRANSACTION READ ONLY")
        row=connection.execute(text("SELECT host(inet_server_addr()),current_database(),current_user,current_setting('server_version'),(SELECT rolsuper FROM pg_roles WHERE rolname=current_user)")).one()
        if row[0] not in {"127.0.0.1","::1"} or row[1]!="campusaid_dev" or row[4]:
            raise RuntimeError("Local server/role verification failed")
        print("LOCAL_IDENTITY",tuple(row))
        tables=inspect(connection).get_table_names()
        print("INITIAL_TABLES",len(tables))
    if migrate:
        if tables and "alembic_version" not in tables:
            raise RuntimeError("Unexpected unversioned schema; stop for review")
        backup=ROOT/".local-defense"/"backups"
        backup.mkdir(exist_ok=True)
        filename=backup/("before-migration-"+datetime.now().strftime("%Y%m%d-%H%M%S")+".dump")
        environment={**os.environ,"PGPASSWORD":url.password or ""}
        subprocess.run(["C:/Program Files/PostgreSQL/18/bin/pg_dump.exe","-h",url.host,"-p",str(url.port or 5432),"-U",url.username,"-d",url.database,"-Fc","-f",str(filename)],env=environment,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        print("DEVELOPMENT_BACKUP_CREATED",filename.name)
        from alembic.config import Config
        from alembic import command
        command.upgrade(Config(str(ROOT/"alembic.ini")),"head")
    from backend.models import Base
    from alembic.autogenerate import compare_metadata
    from alembic.migration import MigrationContext
    with engine.connect() as connection:
        connection.exec_driver_sql("SET TRANSACTION READ ONLY")
        schema=inspect(connection)
        tables=[name for name in schema.get_table_names() if name!="alembic_version"]
        print("APPLICATION_TABLES",len(tables))
        print("FIELDS",sum(len(schema.get_columns(name)) for name in tables))
        print("FOREIGN_KEYS",sum(len(schema.get_foreign_keys(name)) for name in tables))
        print("PRIMARY_KEYS",sum(bool(schema.get_pk_constraint(name)["constrained_columns"]) for name in tables))
        print("HEAD",connection.execute(text("SELECT version_num FROM alembic_version")).scalar() if "alembic_version" in schema.get_table_names() else "not migrated")
        differences=compare_metadata(MigrationContext.configure(connection,opts={"compare_type":True}),Base.metadata)
        print("MODEL_DRIFT_ITEMS",len(differences))
        for difference in differences:
            print("DRIFT",str(difference)[:500])
    engine.dispose()


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--migrate",action="store_true")
    args=parser.parse_args()
    try:
        main(args.migrate)
    except Exception as error:
        print("LOCAL_CHECK_STOPPED",type(error).__name__)
        primary=getattr(getattr(getattr(error,"orig",None),"diag",None),"message_primary",None)
        if primary:
            print("DATABASE_DIAGNOSTIC",primary)
        elif type(error) is RuntimeError:
            print(str(error))
        sys.exit(1)
