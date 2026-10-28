"""Read-only source inspection + protected local dump; never inserts seed records."""
from pathlib import Path
from datetime import datetime
import hashlib
import os
import subprocess
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))

def main():
    from dotenv import dotenv_values
    from sqlalchemy import create_engine,text
    from sqlalchemy.engine import make_url
    from setup_local_postgres import protect
    values=dotenv_values(ROOT/'.env.development.local')
    url=make_url(values.get('DEV_DATABASE_URL',''))
    if (url.host,url.port or 5432,url.database,url.username)!=('127.0.0.1',5432,'campusaid_dev','campusaid_dev_app'):
        raise RuntimeError('Unexpected target; no backup or writes performed')
    engine=create_engine(url)
    with engine.connect() as c:
        c.exec_driver_sql('SET TRANSACTION READ ONLY')
        identity=c.execute(text("SELECT host(inet_server_addr()),inet_server_port(),current_database(),current_user,current_setting('server_version_num')::integer")).one()
        assert identity[:4]==('127.0.0.1',5432,'campusaid_dev','campusaid_dev_app') and identity[4]//10000==18
        assert c.execute(text('SELECT version_num FROM alembic_version')).scalar()=='20261022_09'
        print('EXACT_LOCAL_TARGET_VERIFIED')
        print('JEREMY_MATCHES',c.execute(text("SELECT count(*) FROM users WHERE full_name='Jeremy Myers'")).scalar())
        assert c.execute(text('SELECT count(*) FROM fundraising_requests WHERE request_id=5')).scalar()==1
        print('REQUEST5_PRESENT')
        can_restore=c.execute(text('SELECT rolcreatedb OR rolsuper FROM pg_roles WHERE rolname=current_user')).scalar()
        print('CAN_CREATE_ISOLATED_RESTORE_DATABASE',bool(can_restore))
    engine.dispose()
    target=ROOT/'.local-defense'/'backups'/('before-unn-seed-'+datetime.now().strftime('%Y%m%d-%H%M%S')+'.dump')
    environment={**os.environ,'PGPASSWORD':url.password or ''}
    binaries=Path('C:/Program Files/PostgreSQL/18/bin')
    subprocess.run([str(binaries/'pg_dump.exe'),'-h','127.0.0.1','-p','5432','-U',url.username,'-d','campusaid_dev','-Fc','-f',str(target)],env=environment,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    protect(target)
    listing=subprocess.check_output([str(binaries/'pg_restore.exe'),'--list',str(target)],env=environment,stderr=subprocess.DEVNULL,text=True)
    assert 'TABLE DATA public users ' in listing and 'TABLE DATA public fundraising_requests ' in listing
    digest=hashlib.sha256(target.read_bytes()).hexdigest()
    manifest=target.with_suffix('.manifest.txt')
    manifest.write_text('Source: local 127.0.0.1:5432/campusaid_dev\nSHA256: '+digest+'\npg_restore --list: passed\nIsolated restore rehearsal: NOT PERFORMED\nNo seed records inserted.\n',encoding='utf-8')
    protect(manifest)
    print('BACKUP_ARCHIVE',target.name)
    print('ARCHIVE_CHECKSUM_AND_TABLE_LIST_VERIFIED')
    print('RESTORE_REHEARSAL_PENDING_NO_SEED_INSERTS')
    return target

if __name__=='__main__':
    try:main()
    except Exception as error:
        print('PREPARATION_STOPPED',type(error).__name__,'No seed records inserted.')
        sys.exit(1)
