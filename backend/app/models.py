from datetime import datetime, timedelta
from typing import Optional
from sqlmodel import SQLModel, Field, Column, String, Text


# ==================== AUTH & USERS ====================
class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    email: str = Field(sa_column=Column(String, unique=True, index=True, nullable=False))
    hashed_password: str
    role: str = Field(nullable=False, index=True)
    department_id: Optional[int] = Field(foreign_key="department.id", default=None, index=True)
    is_active: bool = Field(default=True)
    created_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)
    updated_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)


class RefreshToken(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id", nullable=False, index=True)
    token_hash: str = Field(nullable=False, index=True)
    expires_at: datetime = Field(nullable=False)
    revoked: bool = Field(default=False, nullable=False)
    created_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)

    @classmethod
    def expiry_from_now(cls, days: int) -> datetime:
        return datetime.utcnow() + timedelta(days=days)


# ==================== ACADEMIC STRUCTURE ====================
class Department(SQLModel, table=True):
    """Colleges/Departments (e.g., College of Engineering, College of Business)"""
    id: Optional[int] = Field(default=None, primary_key=True)
    code: str = Field(sa_column=Column(String(20), unique=True, index=True, nullable=False))
    name: str = Field(sa_column=Column(String(255), nullable=False))
    is_active: bool = Field(default=True)
    created_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)


class Program(SQLModel, table=True):
    """Degree programs (e.g., BSCS, BSIT, BSBA)"""
    id: Optional[int] = Field(default=None, primary_key=True)
    department_id: int = Field(foreign_key="department.id", nullable=False, index=True)
    code: str = Field(sa_column=Column(String(20), unique=True, index=True, nullable=False))
    name: str = Field(sa_column=Column(String(255), nullable=False))
    degree_level: str = Field(sa_column=Column(String(50), nullable=False))  # Bachelor, Master, Doctorate
    is_active: bool = Field(default=True)
    created_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)


class Student(SQLModel, table=True):
    """Student profile linked to User with role=student"""
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id", nullable=False, unique=True, index=True)
    student_number: str = Field(sa_column=Column(String(50), unique=True, index=True, nullable=False))
    first_name: str = Field(sa_column=Column(String(100), nullable=False))
    middle_name: Optional[str] = Field(sa_column=Column(String(100)), default=None)
    last_name: str = Field(sa_column=Column(String(100), nullable=False))
    program_id: int = Field(foreign_key="program.id", nullable=False, index=True)
    year_level: Optional[int] = Field(default=None)
    enrollment_status: str = Field(sa_column=Column(String(50)), default="active")  # active, inactive, graduated, dropped
    date_of_birth: Optional[datetime] = Field(default=None)
    contact_number: Optional[str] = Field(sa_column=Column(String(50)), default=None)
    address: Optional[str] = Field(sa_column=Column(Text), default=None)
    created_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)
    updated_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)


# ==================== SERVICE PRICING ====================
class ServicePricing(SQLModel, table=True):
    """Pricing for various registrar services with effective dates"""
    id: Optional[int] = Field(default=None, primary_key=True)
    service_type: str = Field(sa_column=Column(String(100), nullable=False, index=True))  # TOR, Diploma, Certificate, etc.
    description: str = Field(sa_column=Column(String(255), nullable=False))
    amount: float = Field(nullable=False)
    currency: str = Field(sa_column=Column(String(10)), default="PHP")
    effective_from: datetime = Field(nullable=False, index=True)
    effective_to: Optional[datetime] = Field(default=None, index=True)
    is_active: bool = Field(default=True)
    created_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)
    created_by: Optional[int] = Field(foreign_key="user.id", default=None)


# ==================== REQUESTS & DOCUMENTS ====================
class Request(SQLModel, table=True):
    """Record/document requests from students"""
    id: Optional[int] = Field(default=None, primary_key=True)
    student_id: int = Field(foreign_key="student.id", nullable=False, index=True)
    service_pricing_id: int = Field(foreign_key="servicepricing.id", nullable=False)
    status: str = Field(sa_column=Column(String(50), index=True), default="submitted")  # submitted, verifying, approved, denied, fulfilled, closed
    request_type: str = Field(sa_column=Column(String(100), nullable=False))  # TOR, Diploma, etc.
    notes: Optional[str] = Field(sa_column=Column(Text), default=None)
    price_snapshot: float = Field(nullable=False)  # Price at time of submission
    payment_proof_url: Optional[str] = Field(sa_column=Column(String(500)), default=None)
    payment_verified: bool = Field(default=False)
    assigned_to: Optional[int] = Field(foreign_key="user.id", default=None, index=True)
    approved_by: Optional[int] = Field(foreign_key="user.id", default=None)
    fulfilled_by: Optional[int] = Field(foreign_key="user.id", default=None)
    created_at: datetime = Field(default_factory=datetime.utcnow, nullable=False, index=True)
    updated_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)


class RequestStatusHistory(SQLModel, table=True):
    """Audit trail for request status changes"""
    id: Optional[int] = Field(default=None, primary_key=True)
    request_id: int = Field(foreign_key="request.id", nullable=False, index=True)
    from_status: Optional[str] = Field(sa_column=Column(String(50)), default=None)
    to_status: str = Field(sa_column=Column(String(50), nullable=False))
    changed_by: int = Field(foreign_key="user.id", nullable=False)
    notes: Optional[str] = Field(sa_column=Column(Text), default=None)
    created_at: datetime = Field(default_factory=datetime.utcnow, nullable=False, index=True)


class Document(SQLModel, table=True):
    """Stored documents/files with metadata"""
    id: Optional[int] = Field(default=None, primary_key=True)
    request_id: Optional[int] = Field(foreign_key="request.id", default=None, index=True)
    student_id: Optional[int] = Field(foreign_key="student.id", default=None, index=True)
    document_type: str = Field(sa_column=Column(String(100), nullable=False, index=True))  # TOR, Diploma, ID, etc.
    file_name: str = Field(sa_column=Column(String(255), nullable=False))
    file_path: str = Field(sa_column=Column(String(500), nullable=False))  # S3/R2 key or local path
    file_size: Optional[int] = Field(default=None)  # bytes
    mime_type: Optional[str] = Field(sa_column=Column(String(100)), default=None)
    integrity_hash: Optional[str] = Field(sa_column=Column(String(128)), default=None)  # SHA256
    is_archived: bool = Field(default=False)
    retention_until: Optional[datetime] = Field(default=None)
    uploaded_by: int = Field(foreign_key="user.id", nullable=False)
    created_at: datetime = Field(default_factory=datetime.utcnow, nullable=False, index=True)


# ==================== AUDIT LOG ====================
class AuditLog(SQLModel, table=True):
    """System-wide audit trail"""
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: Optional[int] = Field(foreign_key="user.id", default=None, index=True)
    action: str = Field(sa_column=Column(String(100), nullable=False, index=True))  # login, create_request, approve, etc.
    entity_type: Optional[str] = Field(sa_column=Column(String(50)), default=None)  # Request, Student, User, etc.
    entity_id: Optional[int] = Field(default=None)
    details: Optional[str] = Field(sa_column=Column(Text), default=None)  # JSON or plain text
    ip_address: Optional[str] = Field(sa_column=Column(String(50)), default=None)
    user_agent: Optional[str] = Field(sa_column=Column(String(255)), default=None)
    created_at: datetime = Field(default_factory=datetime.utcnow, nullable=False, index=True)
