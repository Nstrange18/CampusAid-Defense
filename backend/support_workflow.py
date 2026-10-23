"""Versioned support-request input; older stored fields remain readable."""
from decimal import Decimal
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

CATEGORIES = {
    "tuition": "Tuition assistance", "medical": "Medical/rehabilitation support",
    "devices": "Assistive devices", "transport": "Accessible transportation",
    "accommodation": "Accessible accommodation", "learning": "Specialized academic tools",
    "other": "Other disability-related support",
}


class DraftData(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    title: str = Field("", max_length=150)
    category: Literal["", "tuition", "medical", "devices", "transport", "accommodation", "learning", "other"] = ""
    custom_support: str = Field("", max_length=100)
    amount: str = Field("", max_length=20)
    urgency: Literal["low", "medium", "high"] = "medium"
    explanation: str = Field("", max_length=5000)
    functional_impact: str = Field("", max_length=5000)
    institutional_verification: bool = False
    public_story: str = Field("", max_length=3000)
    public_display_preference: Literal["first_name_initial", "full_name", "anonymous"] = "first_name_initial"
    public_consent: bool = False


class DraftSave(BaseModel):
    model_config = ConfigDict(extra="forbid")
    revision: int = Field(0, ge=0)
    data: DraftData


class CompleteDetails(DraftData):
    title: str = Field(..., min_length=1, max_length=150)
    category: Literal["tuition", "medical", "devices", "transport", "accommodation", "learning", "other"]
    explanation: str = Field(..., min_length=20, max_length=5000)

    @field_validator("amount")
    @classmethod
    def money(cls, value):
        import re
        if not re.fullmatch(r"(?:0|[1-9][0-9]{0,9})(?:\.[0-9]{1,2})?", value) or Decimal(value) <= 0:
            raise ValueError("Enter a positive amount with at most two decimal places")
        return value

    @model_validator(mode="after")
    def groups(self):
        if self.category == "other" and len(self.custom_support) < 3:
            raise ValueError("Please specify the support you need (3–100 characters)")
        return self


def request_fields(data):
    # One authoritative explanation, mirrored only into required legacy columns.
    return dict(title=data.title, purpose=CATEGORIES[data.category],
                requested_support_type=data.custom_support if data.category == "other" else CATEGORIES[data.category],
                description=data.explanation, reason_for_request=data.explanation,
                supporting_statement=data.explanation, support_need_description=data.explanation,
                functional_impact=data.functional_impact or None, amount_needed=Decimal(data.amount),
                urgency_level=data.urgency, public_story=data.public_story or None,
                public_display_preference=data.public_display_preference, public_consent=data.public_consent)
