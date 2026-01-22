from datetime import datetime
from typing import Optional
from pydantic import BaseModel, EmailStr, Field


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TokenPair(Token):
    refresh_token: str


class RefreshRequest(BaseModel):
    refresh_token: str


class UserPublic(BaseModel):
    id: int
    email: EmailStr
    role: str
    department_id: Optional[int] = None


class RecordRequestCreate(BaseModel):
    type: str = Field(..., description="Type of document requested (e.g., TOR, DIPLOMA, CERT_ENROLLMENT).")
    notes: Optional[str] = Field(None, description="Additional context for the request.")


class RecordRequestPublic(BaseModel):
    id: int
    student_email: EmailStr
    type: str
    notes: Optional[str]
    status: str


class DepartmentPublic(BaseModel):
    id: int
    code: str
    name: str
    is_active: bool


class ProgramPublic(BaseModel):
    id: int
    department_id: int
    code: str
    name: str
    degree_level: str
    is_active: bool


class ServicePricingPublic(BaseModel):
    id: int
    service_type: str
    description: str
    amount: float
    currency: str
    effective_from: datetime


class StatusHistoryPublic(BaseModel):
    id: int
    from_status: Optional[str]
    to_status: str
    changed_by_email: str
    changed_at: datetime
    notes: Optional[str]


class StudentProfilePublic(BaseModel):
    id: int
    student_number: str
    first_name: str
    middle_name: Optional[str]
    last_name: str
    program_name: str
    department_name: str
    year_level: int
    email: str


class RequestDetailPublic(BaseModel):
    id: int
    student_email: EmailStr
    student_name: str
    request_type: str
    notes: Optional[str]
    status: str
    price_snapshot: float
    payment_proof_url: Optional[str]
    created_at: datetime
    updated_at: datetime
    status_history: list[StatusHistoryPublic]


class PaymentProofUpload(BaseModel):
    payment_proof_url: str
