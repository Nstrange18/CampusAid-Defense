"""One-time synthetic local PostgreSQL seed and real HTTP workflow rehearsal."""
import concurrent.futures
from datetime import datetime,timezone
import json
import os
from pathlib import Path
import secrets
import socket
import sys
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from urllib.parse import urlencode
import uuid

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
BASE="http://127.0.0.1:8019"
PDF=b"%PDF-1.4\nSynthetic CampusAid evidence only. No actual medical or financial information.\n%%EOF"
checks=[]
tokens={}


def api(method,path,actor=None,data=None,file=False,expected=200):
    headers={}
    if actor: headers["Authorization"]="Bearer "+tokens[actor]
    if file:
        boundary="CampusAid"+uuid.uuid4().hex
        parts=[]
        for name,value in (data or {}).items():
            parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{name}"\r\n\r\n{value}\r\n'.encode())
        parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="synthetic.pdf"\r\nContent-Type: application/pdf\r\n\r\n'.encode()+ (PDF if file is True else b"invalid synthetic file")+f'\r\n--{boundary}--\r\n'.encode())
        body=b"".join(parts);headers["Content-Type"]="multipart/form-data; boundary="+boundary
    else:
        body=json.dumps(data).encode() if data is not None else None
        headers["Content-Type"]="application/json"
        if path=="/auth/login":
            body=urlencode({"username":data["email"],"password":data["password"]}).encode()
            headers["Content-Type"]="application/x-www-form-urlencoded"
    try:
        response=urlopen(Request(BASE+path,data=body,headers=headers,method=method),timeout=20)
    except HTTPError as error:
        response=error
    payload=response.read();status=response.status
    assert status==expected,f"{method} {path.split('?')[0].split('/private-files/')[0]} expected {expected}, got {status}"
    if not payload:return None
    return json.loads(payload) if "application/json" in response.headers.get("Content-Type","") else payload


def check(name):
    checks.append(name);print("PASS",name,flush=True)


def draft(actor,**changes):
    values=dict(title="Synthetic adapted laboratory workstation",category="devices",custom_support="",amount="150000.00",urgency="medium",explanation="Synthetic physical access barriers require an adapted laboratory workstation to participate in practical classes.",functional_impact="",institutional_verification=False,public_story="This synthetic workstation would help a demonstration student participate safely in university practical classes.",public_display_preference="anonymous",public_consent=True)
    values.update(changes)
    saved=api("PUT","/students/support-draft",actor,{"revision":0,"data":values})
    prepared=api("POST","/students/support-draft/prepare",actor,{})
    repeated=api("POST","/students/support-draft/prepare",actor,{})
    assert prepared["request_id"]==repeated["request_id"]
    return prepared["request_id"]


def checklist(**changes):
    return {**dict(student_identity_confirmed=True,matric_number_confirmed=True,department_faculty_confirmed=True,documents_reviewed=True,disability_evidence_confirmed=True,support_need_confirmed=True,requested_amount_reasonable=True,duplicate_support_checked=True,student_status_pathway="student_id_card",evidence_pathway="university_support_office"),**changes}


def main():
    from dotenv import dotenv_values
    from sqlalchemy import create_engine,select,inspect,text
    from sqlalchemy.engine import make_url
    from sqlalchemy.orm import Session
    values=dotenv_values(ROOT/".env.development.local")
    url=make_url(values.get("DEV_DATABASE_URL",""))
    assert url.host=="127.0.0.1" and url.database=="campusaid_dev" and url.username=="campusaid_dev_app"
    for key,value in values.items():
        if value is not None:os.environ[key]=value
    os.environ["ENVIRONMENT"]="development"
    from backend import models,auth
    from setup_local_postgres import protect
    from verify_local_postgres import main as verify
    engine=create_engine(values["DEV_DATABASE_URL"])
    resume="--resume-seed" in sys.argv
    with Session(engine) as db:
        if resume:
            assert db.query(models.User).count()==7 and db.query(models.FundraisingRequest).count()==0,"Resume requires only the previously generated synthetic accounts and no applications"
        else:
            assert db.query(models.User).count()==0,"Seed requires an empty user table; no existing records will be overwritten"
    verify(migrate=True)  # Back up before any demonstration mutation.
    private=ROOT/".local-defense"
    password=secrets.token_urlsafe(24)
    roles={"student":"student","support":"student","institution":"student","donor":"donor","outsider":"donor","admin":"admin","reviewer":"admin"}
    if resume:
        password=(private/"demo-access.txt").read_text().split("Shared synthetic password: ",1)[1].splitlines()[0]
    with Session(engine) as db:
        for index,(label,role) in enumerate(roles.items(),1):
            if resume:
                user=db.query(models.User).filter_by(email=label+".demo@example.com").one()
                tokens[label]=auth.create_access_token({"sub":user.email})
                continue
            user=models.User(full_name="Synthetic "+label.title(),email=label+".demo@example.com",phone_number="00000000000",role=role,account_status="active",password_hash=auth.get_password_hash(password))
            db.add(user);db.flush()
            if role=="student":db.add(models.Student(user_id=user.user_id,matric_number=f"DEMO/{index:06d}",department="Synthetic Computer Science",faculty="Synthetic Science",level="300"))
            elif role=="donor":db.add(models.Donor(user_id=user.user_id,donor_type="individual"))
            else:db.add(models.Administrator(user_id=user.user_id,staff_id=f"DEMO-ADMIN-{index}",position="Demonstration Administrator",is_super_admin=label=="admin"))
            tokens[label]=auth.create_access_token({"sub":user.email})
        db.commit()
    credential_file=private/"demo-access.txt"
    if not resume:
        with credential_file.open("x",encoding="utf-8") as output:
            output.write("SYNTHETIC LOCAL DEFENSE ACCOUNTS ONLY\nhttp://127.0.0.1:5179/login\n")
            output.write("Shared synthetic password: "+password+"\n")
            for label in roles:output.write(label+": "+label+".demo@example.com\n")
    protect(credential_file)
    login=api("POST","/auth/login",data={"email":"student.demo@example.com","password":password})
    assert login.get("access_token")
    check("synthetic login and restricted local database")
    api("PUT","/admin/donation-account","admin",dict(bank_name="SYNTHETIC BANK - DO NOT PAY",account_name="Synthetic Institution",account_number="0000000000",payment_instruction="Demonstration only. Do not transfer real money."))
    api("PUT","/students/support-draft","student",{"revision":0,"data":{"title":"My synthetic saved draft"}})
    assert api("GET","/students/support-draft","student")["data"]["title"]=="My synthetic saved draft"
    check("incomplete draft save and recovery")
    rid=draft("support")
    api("POST","/students/support-draft/submit","support",{},expected=400)
    for kind in ("student_id_card","university_support_office"):
        api("POST",f"/students/requests/{rid}/documents","support",{"document_type":kind},file=True)
    submitted=api("POST","/students/support-draft/submit","support",{})
    assert submitted["application_status"]=="submitted"
    check("four-step persistence, missing evidence validation, OR evidence and final submit")
    docs=api("GET",f"/students/requests/{rid}","support")["documents"]
    access=api("GET",f'/students/documents/{docs[0]["document_id"]}/access',"support")
    assert api("GET",access["url"],"support")==PDF
    assert api("GET",access["url"],"admin")==PDF
    api("GET",access["url"],"outsider",expected=404)
    api("GET",access["url"],expected=401)
    from jose import jwt
    expired=jwt.encode({"scope":"private-local-file","key":"local/"+"a"*32+".pdf","exp":1},auth.SECRET_KEY,algorithm=auth.ALGORITHM)
    api("GET","/private-files/"+expired,"support",expected=404)
    check("real local file owner/admin downloads; outsider, anonymous and expired links rejected")
    api("POST",f"/admin/requests/{rid}/verification-checklist","admin",checklist())
    approved=api("PUT",f"/admin/requests/{rid}/approve","admin",{"reason":"Synthetic disability-related workstation support verified"})
    assert approved["campaign_status"]=="active"
    institutional=draft("institution",institutional_verification=True,public_consent=False,public_story="")
    assert api("POST","/students/support-draft/submit","institution",{})["application_status"]=="awaiting_institutional_verification"
    alternative=checklist(student_status_pathway="previously_verified",student_status_reference="SYNTHETIC registrar identity reference checked",evidence_pathway="approved_alternative",alternative_reference="SYNTHETIC institutional accessibility assessment confirmed")
    api("POST",f"/admin/requests/{institutional}/verification-checklist","reviewer",alternative,expected=403)
    api("POST",f"/admin/requests/{institutional}/verification-checklist","admin",alternative)
    assert api("PUT",f"/admin/requests/{institutional}/approve","admin",{"reason":"Synthetic authorized institutional basis verified"})["campaign_status"]=="unpublished"
    check("recorded institutional alternative privileges and consent-blocked publication")
    donation_ids=[]
    for index,amount in enumerate(("100000.10","49999.90","25.00"),1):
        donation=api("POST","/donors/donations","donor",{"request_id":rid,"amount":amount,"transaction_reference":f"DEMO-DONATION-{index}"},expected=201)
        donation_ids.append(donation["donation_id"])
        api("POST",f'/donors/donations/{donation["donation_id"]}/proof',"donor",file=True)
    for did in donation_ids[:2]:api("PUT",f"/admin/donations/{did}/verify","admin")
    api("PUT",f"/admin/donations/{donation_ids[0]}/verify","admin",expected=409)
    api("PUT",f"/admin/donations/{donation_ids[2]}/reject","admin",{"reason":"Synthetic rejected receipt"})
    assert api("GET",f"/students/requests/{rid}","support")["amount_raised"]=="150000.00"
    check("exact multiple-donation totals, pending/rejected exclusion and repeat verification")
    before=api("GET","/admin/records/financial-summary","admin")["totals"]
    for actor,kind,related in (("donor","donor_payment",donation_ids[0]),("support","support_delivery",rid)):
        enq=api("POST","/enquiries",actor,{"enquiry_type":kind,"related_id":related,"message":"Synthetic request for clarification about this existing record.","client_key":str(uuid.uuid4())},expected=201)
        eid=enq["enquiry_id"]
        api("POST",f"/enquiries/{eid}/messages","admin",{"message":"Synthetic administrator response. No financial records were changed.","client_key":str(uuid.uuid4())},expected=201)
        api("PUT",f"/enquiries/{eid}/status","admin",{"status":"in_review","resolution":"Synthetic institution is reviewing this clarification request."})
        api("GET",f"/enquiries/{eid}","outsider",expected=404)
        notices=api("GET","/notifications",actor)
        linked=next(n for n in notices if n.get("enquiry_id")==eid)
        assert api("PUT",f'/notifications/{linked["notification_id"]}/read',actor)["is_read"]
    assert api("GET","/admin/records/financial-summary","admin")["totals"]==before
    check("donor/student enquiries, admin replies/status, notifications/read state, unchanged finances")
    def payout(reference,amount="80000.00",kind="vendor"):
        return dict(request_id=rid,recipient_type=kind,recipient_name="Synthetic Adapted Equipment Provider",amount_disbursed=amount,payment_reference=reference,recipient_confirmed=True,recipient_verification="Synthetic provider identity and workstation invoice were checked",payment_reason="Synthetic institution-managed purchase for the approved adapted workstation",payment_date=datetime.now(timezone.utc).isoformat())
    api("POST","/admin/disbursements","reviewer",payout("DEMO-DENIED"),expected=403)
    api("POST","/admin/disbursements","admin",payout("DEMO-STUDENT",kind="student_exception"),expected=422)
    api("POST","/admin/disbursements","admin",payout("DEMO-PURPOSE",kind="hospital"),expected=422)
    def compete(number):
        try:return api("POST","/admin/disbursements","admin",payout("DEMO-CONCURRENT-"+str(number)),expected=201)
        except AssertionError as error:
            assert "got 409" in str(error)
            return None
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool: results=list(pool.map(compete,(1,2)))
    assert sum(bool(r) for r in results)==1
    first=next(r for r in results if r)
    api("POST",f'/admin/disbursements/{first["disbursement_id"]}/evidence',"admin",file="invalid",expected=400)
    api("POST",f'/admin/disbursements/{first["disbursement_id"]}/evidence',"admin",file=True)
    api("POST","/admin/disbursements","admin",payout("DEMO-OVERSPEND"),expected=409)
    second=api("POST","/admin/disbursements","admin",payout("DEMO-REMAINDER","70000.00"),expected=201)
    api("POST",f'/admin/disbursements/{second["disbursement_id"]}/evidence',"admin",file=True)
    assert api("GET",f"/students/requests/{rid}/delivery","support")["fulfillment_status"]!="fulfilled"
    api("PUT",f"/admin/requests/{rid}/fulfillment","admin",{"status":"fulfilled","note":"Synthetic workstation delivery acknowledged by the institution and demonstration student."})
    check("PostgreSQL concurrent payouts prevent overspend; student/provider restrictions, receipt retry and separate delivery")
    assert api("GET","/admin/activity-logs","admin")
    csv=api("GET","/admin/records/financial-summary.csv","admin")
    assert b"150000.00" in csv
    api("POST","/admin/records/financial-reports","admin",expected=201)
    check("financial reporting, CSV contents and administrator activity logs")
    with engine.connect() as connection:
        connection.exec_driver_sql("SET TRANSACTION READ ONLY")
        schema=inspect(connection)
        inventory={name:{"columns":[{"name":c["name"],"type":str(c["type"]),"nullable":c["nullable"],"default":c.get("default")} for c in schema.get_columns(name)],"primary_key":schema.get_pk_constraint(name),"foreign_keys":schema.get_foreign_keys(name),"unique_constraints":schema.get_unique_constraints(name),"indexes":schema.get_indexes(name)} for name in schema.get_table_names() if name!="alembic_version"}
    (private/"postgres-schema-inventory.json").write_text(json.dumps(inventory,default=str,indent=2),encoding="utf-8")
    (private/"rehearsal-results.json").write_text(json.dumps({"passed":checks,"request_id":rid,"institutional_request_id":institutional,"application_tables":len(inventory),"fields":sum(len(t["columns"]) for t in inventory.values()),"foreign_keys":sum(len(t["foreign_keys"]) for t in inventory.values())},indent=2),encoding="utf-8")
    print("DEMONSTRATION_CREDENTIALS_SAVED_PRIVATELY",credential_file.name)
    engine.dispose()


if __name__=="__main__":
    try:main()
    except Exception as error:
        print("REHEARSAL_STOPPED",type(error).__name__)
        if type(error) is AssertionError:print(str(error))
        print("Synthetic state preserved. Do not rerun the initial seed blindly.")
        sys.exit(1)
