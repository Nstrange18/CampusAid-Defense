"""Local-only metadata/aggregate/GET checks; no record writes or secret output."""
import json
import os
from pathlib import Path
import sys
from urllib.request import Request, urlopen, ProxyHandler, build_opener
from io import BytesIO

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))

def main():
    from dotenv import dotenv_values
    from sqlalchemy import create_engine,text
    from sqlalchemy.engine import make_url
    values=dotenv_values(ROOT/'.env.development.local')
    url=make_url(values.get('DEV_DATABASE_URL',''))
    assert url.host in {'127.0.0.1','localhost'} and url.database=='campusaid_dev' and url.username=='campusaid_dev_app'
    os.environ.update({k:v for k,v in values.items() if v is not None})
    os.environ['ENVIRONMENT']='development'
    print('LOCAL_STORAGE',values.get('STORAGE_BACKEND')=='local')
    print('LOCAL_STORAGE_DIRECTORY_EXISTS',Path(values.get('LOCAL_STORAGE_ROOT','nonexistent')).is_dir())
    engine=create_engine(url)
    with engine.connect() as c:
        c.exec_driver_sql('SET TRANSACTION READ ONLY')
        assert c.execute(text('SELECT current_database()')).scalar()=='campusaid_dev'
        row=c.execute(text('SELECT application_status,campaign_status FROM fundraising_requests WHERE request_id=5')).first()
        print('REQUEST5_STATES',tuple(row) if row else 'not found')
        checklist=c.execute(text('SELECT student_status_pathway,evidence_pathway,student_status_reference IS NOT NULL AND length(trim(student_status_reference))>=20 AS student_reference_present,alternative_reference IS NOT NULL AND length(trim(alternative_reference))>=20 AS support_reference_present,alternative_authorized_by IS NOT NULL AS authorizer_present,alternative_authorized_at IS NOT NULL AS authorization_time_present,student_identity_confirmed,matric_number_confirmed,department_faculty_confirmed,documents_reviewed,disability_evidence_confirmed,support_need_confirmed,requested_amount_reasonable,duplicate_support_checked FROM verification_checklists WHERE request_id=5')).mappings().first()
        print('REQUEST5_VERIFICATION',dict(checklist) if checklist else 'no checklist')
        docs=c.execute(text('SELECT document_type,count(*) FROM verification_documents WHERE request_id=5 AND storage_key IS NOT NULL GROUP BY document_type')).all()
        print('REQUEST5_PRIVATE_DOCUMENT_TYPES',[tuple(r) for r in docs])
        print('REQUEST5_APPROVAL_LOGS',c.execute(text("SELECT count(*) FROM activity_logs WHERE action='approve_request' AND target_type='fundraising_request' AND target_id=5")).scalar())
        print('REQUEST5_MATCHING_APPROVAL_NOTIFICATIONS',c.execute(text("SELECT count(*) FROM notifications n JOIN students s ON s.user_id=n.user_id JOIN fundraising_requests r ON r.student_id=s.student_id WHERE r.request_id=5 AND n.title='Fundraising Request Approved' AND position(r.title in n.message)>0")).scalar())
        inconsistent=c.execute(text("SELECT count(*) FROM fundraising_requests r WHERE coalesce(r.amount_raised,0) <> coalesce((SELECT sum(d.amount) FROM donation_records d WHERE d.request_id=r.request_id AND d.verification_status='verified'),0)")).scalar()
        overspent=c.execute(text("SELECT count(*) FROM fundraising_requests r WHERE coalesce((SELECT sum(p.amount_disbursed) FROM disbursements p WHERE p.request_id=r.request_id AND p.disbursement_status IN ('pending','disbursed')),0)>coalesce((SELECT sum(d.amount) FROM donation_records d WHERE d.request_id=r.request_id AND d.verification_status='verified'),0)")).scalar()
        print('CACHED_TOTAL_MISMATCHES',inconsistent,'OVERSPENT_OR_OVERRESERVED_CAMPAIGNS',overspent)
        admin=c.execute(text("SELECT u.email FROM users u JOIN administrators a ON a.user_id=u.user_id WHERE u.role='admin' AND u.account_status='active' ORDER BY a.is_super_admin DESC LIMIT 1")).scalar()
        print('SYNTHETIC_PROFILE_COUNTS',[(r[0],r[1]) for r in c.execute(text('SELECT role,count(*) FROM users GROUP BY role'))])
    engine.dispose()
    if '--openapi-diagnostic' in sys.argv:
        try:
            from backend.main import app
            app.openapi()
            print('SOURCE_OPENAPI_GENERATION','PASS')
        except Exception as error:
            print('SOURCE_OPENAPI_ERROR',type(error).__name__,getattr(error,'code',None))
            import traceback
            print('SOURCE_OPENAPI_FRAMES',[(Path(frame.filename).name,frame.lineno,frame.name) for frame in traceback.extract_tb(error.__traceback__)[-4:]])
    from backend.auth import create_access_token
    token=create_access_token({'sub':admin}) if admin else None
    opener=build_opener(ProxyHandler({}))
    for path in ['/openapi.json','/admin/records/financial-summary','/admin/records/financial-summary.csv','/admin/records/financial-summary.xlsx']:
        try:
            with opener.open(Request('http://127.0.0.1:8019'+path,headers={'Authorization':'Bearer '+token} if token else {}),timeout=8) as response:
                content=response.read()
                if path.endswith('xlsx'):
                    from openpyxl import load_workbook
                    print('HTTP_XLSX',response.status,load_workbook(BytesIO(content)).sheetnames)
                elif path=='/openapi.json':print('HTTP_OPENAPI_XLSX_REGISTERED','/admin/records/financial-summary.xlsx' in json.loads(content)['paths'])
                else:print('HTTP_GET',path,response.status,'BYTES',len(content))
        except Exception as error:print('HTTP_CHECK_BLOCKED',path,type(error).__name__,getattr(error,'code',None))

if __name__=='__main__':
    try:main()
    except Exception as error:
        print('READONLY_AUDIT_STOPPED',type(error).__name__)
        sys.exit(1)
