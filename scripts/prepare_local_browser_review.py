"""Create private synthetic browser state; never display credentials/tokens."""
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def main():
    from dotenv import dotenv_values
    from sqlalchemy.engine import make_url
    from sqlalchemy import create_engine, text
    from setup_local_postgres import protect
    values = dotenv_values(ROOT / '.env.development.local')
    url = make_url(values.get('DEV_DATABASE_URL', ''))
    if url.host != '127.0.0.1' or url.database != 'campusaid_dev' or url.username != 'campusaid_dev_app':
        raise RuntimeError('Unexpected target; stopped')
    os.environ.update({key: value for key, value in values.items() if value is not None})
    os.environ['ENVIRONMENT'] = 'development'
    from backend.auth import create_access_token, get_password_hash
    if '--create-synthetic-student' in sys.argv:
        import secrets
        import subprocess
        from datetime import datetime
        from sqlalchemy.orm import Session
        from backend import models
        backup = ROOT / '.local-defense' / 'backups' / ('before-verification-review-' + datetime.now().strftime('%Y%m%d-%H%M%S') + '.dump')
        subprocess.run(['C:/Program Files/PostgreSQL/18/bin/pg_dump.exe', '-h', '127.0.0.1', '-p', str(url.port or 5432),
                        '-U', url.username, '-d', 'campusaid_dev', '-Fc', '-f', str(backup)],
                       env={**os.environ, 'PGPASSWORD': url.password}, check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        fixture_engine = create_engine(values['DEV_DATABASE_URL'])
        with Session(fixture_engine) as db:
            email = 'verification.review@example.com'
            if not db.query(models.User).filter_by(email=email).first():
                user = models.User(full_name='Synthetic Verification Review', email=email, phone_number='00000000000',
                                   role='student', account_status='active', password_hash=get_password_hash(secrets.token_urlsafe(24)))
                db.add(user)
                db.flush()
                db.add(models.Student(user_id=user.user_id, matric_number='REVIEW/000001', department='Synthetic Department',
                                      faculty='Synthetic Faculty', level='300'))
                db.commit()
        fixture_engine.dispose()
    engine = create_engine(values['DEV_DATABASE_URL'])
    with engine.connect() as connection:
        connection.exec_driver_sql('SET TRANSACTION READ ONLY')
        assert connection.execute(text('SELECT current_database()')).scalar() == 'campusaid_dev'
        for actor in ('admin', 'student', 'reviewstudent'):
            email = 'verification.review@example.com' if actor == 'reviewstudent' else actor + '.demo@example.com'
            if actor == 'reviewstudent' and '--create-synthetic-student' not in sys.argv:
                continue
            assert connection.execute(text('SELECT count(*) FROM users WHERE email=:email'), {'email': email}).scalar() == 1
            target = ROOT / '.local-defense' / ('browser-' + actor + '.json')
            state = {'cookies': [], 'origins': [{'origin': 'http://127.0.0.1:5179', 'localStorage': [
                {'name': 'campusaid_token', 'value': create_access_token({'sub': email})}]}]}
            target.write_text(json.dumps(state), encoding='utf-8')
            protect(target)
    engine.dispose()
    print('Private synthetic browser states prepared; no secrets displayed.')


if __name__ == '__main__':
    try:
        main()
    except Exception:
        print('Browser preparation stopped; credentials withheld.')
        sys.exit(1)
