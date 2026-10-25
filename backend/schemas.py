from pydantic import BaseModel, EmailStr, Field, field_validator, model_validator
from typing import List, Literal, Optional
from datetime import datetime
from decimal import Decimal

# Token Schemas
class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str

class RefreshTokenRequest(BaseModel):
    refresh_token: str

class TokenData(BaseModel):
    email: Optional[str] = None
    role: Optional[str] = None

# User Profile Base
class UserBase(BaseModel):
    full_name: str
    email: EmailStr
    phone_number: str

class UserCreate(UserBase):
    password: str = Field(..., min_length=8)
    role: Literal["student", "donor"]
    
    # Optional fields for student, donor, admin registration details
    # Student specific
    matric_number: Optional[str] = None
    department: Optional[str] = None
    faculty: Optional[str] = None
    level: Optional[str] = None
    # Donor specific
    donor_type: Optional[str] = "individual"
    organization_name: Optional[str] = None
    address: Optional[str] = None
    # Admin specific
    staff_id: Optional[str] = None
    position: Optional[str] = None

class UserOut(UserBase):
    user_id: int
    role: str
    account_status: str = "active"
    suspended_at: Optional[datetime] = None
    suspension_reason: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True

# Student schemas
class StudentBase(BaseModel):
    matric_number: str
    department: str
    faculty: str
    level: str

class StudentUpdate(BaseModel):
    matric_number: Optional[str] = None
    department: Optional[str] = None
    faculty: Optional[str] = None
    level: Optional[str] = None
    full_name: Optional[str] = None
    phone_number: Optional[str] = None

class StudentOut(StudentBase):
    student_id: int
    user_id: int
    student_status: str
    user: UserOut

    class Config:
        from_attributes = True

# Donor schemas
class DonorBase(BaseModel):
    donor_type: str
    organization_name: Optional[str] = None
    address: Optional[str] = None

class DonorOut(DonorBase):
    donor_id: int
    user_id: int
    user: UserOut

    class Config:
        from_attributes = True

# Administrator schemas
class AdministratorBase(BaseModel):
    staff_id: str
    position: str

class AdministratorOut(AdministratorBase):
    admin_id: int
    user_id: int
    user: UserOut

    class Config:
        from_attributes = True

# Document schemas
class VerificationDocumentOut(BaseModel):
    document_id: int
    request_id: int
    document_type: str
    upload_date: datetime
    private_access_available: bool = True

    class Config:
        from_attributes = True

# Checklist schemas
class VerificationChecklistBase(BaseModel):
    @field_validator("student_status_reference", "alternative_reference", mode="before")
    @classmethod
    def trim_references(cls, value):
        return value.strip() if isinstance(value, str) else value

    student_identity_confirmed: bool = False
    matric_number_confirmed: bool = False
    department_faculty_confirmed: bool = False
    documents_reviewed: bool = False
    financial_need_confirmed: bool = False
    disability_evidence_confirmed: bool = False
    support_need_confirmed: bool = False
    evidence_pathway: Optional[Literal["medical_professional", "government_certificate", "university_support_office", "accessibility_assessment", "approved_alternative"]] = None
    student_status_pathway: Optional[Literal["student_id_card", "matriculation_evidence", "admission_registration", "previously_verified"]] = None
    student_status_reference: Optional[str] = Field(None, min_length=20, max_length=500)
    alternative_reference: Optional[str] = Field(None, min_length=20, max_length=500)
    requested_amount_reasonable: bool = False
    duplicate_support_checked: bool = False
    decision_recorded: bool = False

class VerificationChecklistCreate(VerificationChecklistBase):
    pass

class VerificationChecklistOut(VerificationChecklistBase):
    # Preserve readable historical metadata; new input is restricted above.
    evidence_pathway: Optional[str] = None
    alternative_authorized_by: Optional[int] = None
    alternative_authorized_at: Optional[datetime] = None
    checklist_id: int
    request_id: int
    admin_id: Optional[int]
    reviewed_at: datetime

    class Config:
        from_attributes = True

# Request schemas
class FundraisingRequestCreate(BaseModel):
    @field_validator("amount_needed", mode="before")
    @classmethod
    def canonical_amount(cls, value):
        import re
        text = str(value).strip()
        if not re.fullmatch(r"(?:0|[1-9][0-9]{0,9})(?:\.[0-9]{1,2})?", text):
            raise ValueError("Enter a positive amount up to 9,999,999,999.99 with at most two decimal places")
        return text

    @field_validator("*", mode="before")
    @classmethod
    def trim_strings(cls, value):
        return value.strip() if isinstance(value, str) else value

    @model_validator(mode="after")
    def validate_private_and_public_groups(self):
        import re
        bank = (self.student_bank_name, self.student_account_name, self.student_account_number)
        if any(bank):
            if not all(bank):
                raise ValueError("Private bank details are optional; if provided, complete all three fields")
            if len(self.student_bank_name) > 100 or len(self.student_account_name) > 150 or not re.fullmatch(r"[0-9]{10}", self.student_account_number):
                raise ValueError("Use a bank name up to 100 characters, account name up to 150, and exactly 10 account-number digits")
        if self.public_story and len(self.public_story) < 20:
            raise ValueError("Public story must contain 20–3000 characters when provided")
        if self.public_consent and not self.public_story:
            raise ValueError("Provide a public story before consenting to publication; private applications do not require consent")
        return self

    title: str = Field(..., min_length=1, max_length=150)
    description: str = Field(..., min_length=10, max_length=5000)
    amount_needed: Decimal = Field(..., gt=0, max_digits=12, decimal_places=2)
    purpose: str = Field(..., min_length=1, max_length=100)
    reason_for_request: str = Field(..., min_length=20, max_length=5000)
    urgency_level: Literal["low", "medium", "high"]
    student_bank_name: Optional[str] = None
    student_account_name: Optional[str] = None
    student_account_number: Optional[str] = None
    parent_or_guardian_occupation: Optional[str] = None  # legacy
    previous_support_received: Optional[str] = None  # legacy
    supporting_statement: str = Field(..., min_length=20, max_length=5000)
    support_need_description: str = Field(..., min_length=20, max_length=5000)
    functional_impact: str = Field(..., min_length=20, max_length=5000)
    requested_support_type: str = Field(..., min_length=1, max_length=100)
    public_story: Optional[str] = Field(None, max_length=3000)
    public_display_preference: Literal["first_name_initial", "full_name", "anonymous"] = "first_name_initial"
    public_consent: bool = False

class FundraisingRequestUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    amount_needed: Optional[Decimal] = Field(None, gt=0, max_digits=12, decimal_places=2)
    purpose: Optional[str] = None
    reason_for_request: Optional[str] = None
    urgency_level: Optional[str] = None
    student_bank_name: Optional[str] = None
    student_account_name: Optional[str] = None
    student_account_number: Optional[str] = None
    parent_or_guardian_occupation: Optional[str] = None
    previous_support_received: Optional[str] = None
    supporting_statement: Optional[str] = None
    support_need_description: Optional[str] = None
    functional_impact: Optional[str] = None
    requested_support_type: Optional[str] = None
    public_story: Optional[str] = None
    public_display_preference: Optional[str] = None
    public_consent: Optional[bool] = None

class FundraisingRequestOut(BaseModel):
    fulfillment_status: Optional[str] = None
    fulfillment_note: Optional[str] = None
    fulfilled_at: Optional[datetime] = None
    request_id: int
    student_id: int
    title: str
    description: str
    amount_needed: Decimal
    amount_raised: Decimal
    purpose: str
    status: str
    reason_for_request: str
    urgency_level: str
    student_bank_name: Optional[str] = None
    student_account_name: Optional[str] = None
    student_account_number: Optional[str] = None
    parent_or_guardian_occupation: Optional[str] = None
    previous_support_received: Optional[str] = None
    supporting_statement: str
    support_need_description: Optional[str] = None
    functional_impact: Optional[str] = None
    requested_support_type: Optional[str] = None
    public_story: Optional[str] = None
    public_display_preference: str = "first_name_initial"
    public_consent: bool = False
    public_consent_at: Optional[datetime] = None
    application_status: str = "submitted"
    campaign_status: str = "unpublished"
    admin_decision_reason: Optional[str]
    date_submitted: datetime
    student: Optional[StudentOut] = None
    documents: List[VerificationDocumentOut] = []
    checklist: Optional[VerificationChecklistOut] = None

    class Config:
        from_attributes = True


class StudentRequestOut(FundraisingRequestOut):
    """Tracking projection: historical student banking is not operational data."""
    student_bank_name: Optional[str] = Field(default=None, exclude=True)
    student_account_name: Optional[str] = Field(default=None, exclude=True)
    student_account_number: Optional[str] = Field(default=None, exclude=True)


class CampaignPublicOut(BaseModel):
    request_id: int
    title: str
    description: str
    amount_needed: Decimal
    amount_raised: Decimal
    purpose: str
    status: str
    urgency_level: str
    requested_support_type: Optional[str] = None
    beneficiary_display_name: str
    date_submitted: datetime


# Donation Account schemas
class DonationAccountCreate(BaseModel):
    bank_name: str
    account_name: str
    account_number: str
    payment_instruction: str

class DonationAccountOut(DonationAccountCreate):
    account_id: int
    admin_id: int
    status: str
    updated_at: datetime

    class Config:
        from_attributes = True

# Donation Record schemas
class DonationRecordCreate(BaseModel):
    request_id: int
    amount: Decimal = Field(..., gt=0, max_digits=12, decimal_places=2)
    transaction_reference: str

    @field_validator("transaction_reference")
    @classmethod
    def reference_required(cls, value):
        if not value.strip():
            raise ValueError("Payment reference is required")
        return value.strip()


class DonationRequestSummaryOut(BaseModel):
    request_id: int
    title: str
    purpose: str

    class Config:
        from_attributes = True

class DonationRecordOut(BaseModel):
    donation_id: int
    donor_id: int
    request_id: int
    amount: Decimal
    transaction_reference: str
    proof_access_available: bool = False
    donation_date: datetime
    verification_status: str
    rejection_reason: Optional[str] = None
    verified_by: Optional[int]
    verified_at: Optional[datetime]
    donor: Optional[DonorOut] = None
    # Deliberately limited: donors must never receive the student's private
    # application, evidence metadata, banking details, or admin review notes.
    request: Optional[DonationRequestSummaryOut] = None

    class Config:
        from_attributes = True

# Report schemas
class ReportCreate(BaseModel):
    report_type: str
    report_description: str

class ReportOut(ReportCreate):
    report_id: int
    admin_id: int
    date_generated: datetime

    class Config:
        from_attributes = True

# Notification schemas
class NotificationOut(BaseModel):
    enquiry_id: Optional[int] = None
    notification_id: int
    user_id: int
    title: str
    message: str
    is_read: bool
    created_at: datetime

    class Config:
        from_attributes = True


# Disbursement schemas
class DisbursementCreate(BaseModel):
    model_config = {"extra": "forbid", "str_strip_whitespace": True}
    request_id: int
    recipient_type: Literal["school", "hostel", "hospital", "vendor", "transport", "institutional_service"]
    recipient_confirmed: bool
    recipient_verification: str = Field(..., min_length=20, max_length=1000)
    payment_reason: str = Field(..., min_length=20, max_length=1000)
    payment_date: datetime
    recipient_name: str
    amount_disbursed: Decimal = Field(..., gt=0, max_digits=12, decimal_places=2)
    payment_reference: str
    disbursement_notes: Optional[str] = None

    @field_validator("payment_reference", "recipient_name")
    @classmethod
    def nonempty_payment_fields(cls, value):
        if not value.strip():
            raise ValueError("Recipient and payment reference must not be blank")
        return value.strip()

    @model_validator(mode="after")
    def verified_provider(self):
        if not self.recipient_confirmed:
            raise ValueError("Confirm the verified institutional/provider recipient; direct student payments are prohibited")
        from datetime import timezone
        if (self.payment_date.astimezone(timezone.utc).replace(tzinfo=None) if self.payment_date.tzinfo else self.payment_date) > datetime.now(timezone.utc).replace(tzinfo=None):
            raise ValueError("External payment date cannot be in the future")
        return self

class DisbursementOut(BaseModel):
    approved_purpose: Optional[str] = None
    payment_reason: Optional[str] = None
    recipient_verification: Optional[str] = None
    policy_version: Optional[str] = None
    disbursement_id: int
    request_id: int
    admin_id: Optional[int] = None
    recipient_type: str
    recipient_name: str
    amount_disbursed: Decimal
    payment_reference: str
    evidence_access_available: bool = False
    disbursement_status: str
    disbursement_notes: Optional[str] = None
    disbursed_at: datetime

    class Config:
        from_attributes = True


# Admin invite token schemas
class AdminInviteTokenOut(BaseModel):
    token_id: int
    token: str
    created_by_admin_id: Optional[int] = None
    is_used: bool
    used_by_user_id: Optional[int] = None
    revoked_at: Optional[datetime] = None
    expires_at: datetime
    created_at: datetime

    class Config:
        from_attributes = True


class AdminRegisterViaInvite(BaseModel):
    token: str
    full_name: str
    email: EmailStr
    phone_number: str
    password: str = Field(..., min_length=8)
    staff_id: str
    position: str


class UserStatusUpdate(BaseModel):
    reason: Optional[str] = None


class ActivityLogOut(BaseModel):
    log_id: int
    admin_id: Optional[int] = None
    action: str
    target_type: Optional[str] = None
    target_id: Optional[int] = None
    details: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class PrivateDocumentAccessOut(BaseModel):
    url: str
    expires_at: datetime
