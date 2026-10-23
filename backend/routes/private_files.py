from fastapi import APIRouter,Depends,HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from .. import auth,models
from ..database import get_db
from ..local_storage import storage_backend,ticket_key,path_for

router=APIRouter(tags=["Authenticated local evidence"])


@router.get("/private-files/{token}")
def download(token:str,current_user=Depends(auth.get_current_user),db:Session=Depends(get_db)):
    if storage_backend()!="local":
        raise HTTPException(404,"Private file not found")
    key=ticket_key(token)
    administrator=current_user.role=="admin" and db.query(models.Administrator).filter_by(user_id=current_user.user_id).first()
    allowed=False
    for document in db.query(models.VerificationDocument).filter_by(storage_key=key):
        allowed=bool(administrator or document.request.student.user_id==current_user.user_id)
    for donation in db.query(models.DonationRecord).filter_by(proof_storage_key=key):
        allowed=allowed or bool(administrator or donation.donor.user_id==current_user.user_id)
    if administrator and db.query(models.Disbursement).filter_by(evidence_storage_key=key).first():
        allowed=True
    for message in db.query(models.EnquiryMessage).filter_by(storage_key=key):
        enquiry=db.get(models.Enquiry,message.enquiry_id)
        allowed=allowed or bool(administrator or enquiry.owner_id==current_user.user_id)
    if not allowed:
        raise HTTPException(404,"Private file not found")
    path=path_for(key)
    if not path.is_file():
        raise HTTPException(404,"Private evidence is unavailable; contact an Administrator")
    return FileResponse(path,filename=path.name,headers={"Cache-Control":"no-store, private","Pragma":"no-cache","X-Content-Type-Options":"nosniff"})
