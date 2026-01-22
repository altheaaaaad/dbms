from typing import List
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select
from ..database import get_db
from ..dependencies import require_roles, get_current_user
from ..models import Request, RequestStatusHistory, Student, ServicePricing, User, Program
from ..roles import Role
from ..schemas import (
    RecordRequestCreate, 
    RecordRequestPublic, 
    RequestDetailPublic, 
    StatusHistoryPublic,
    PaymentProofUpload
)

router = APIRouter(prefix="/requests", tags=["requests"])


@router.get("/", response_model=List[RecordRequestPublic])
def list_requests(
    current_user=Depends(require_roles([
        Role.COLLEGE_IN_CHARGE.value,
        Role.RECORDS_ASSOCIATE.value,
        Role.REGISTRAR.value,
        Role.ADMIN.value,
    ])),
    db: Session = Depends(get_db)
):
    """List all requests (for non-student roles)"""
    base_query = select(Request)

    # Restrict CIC to their department's students
    if current_user["role"] == Role.COLLEGE_IN_CHARGE.value:
        user = db.exec(select(User).where(User.id == current_user["id"])).first()
        if not user or not user.department_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="College in charge has no department assigned"
            )

        program_ids = [p.id for p in db.exec(select(Program.id).where(Program.department_id == user.department_id)).all()]
        if not program_ids:
            return []

        student_ids = [s.id for s in db.exec(select(Student.id).where(Student.program_id.in_(program_ids))).all()]
        if not student_ids:
            return []

        base_query = base_query.where(Request.student_id.in_(student_ids))

    requests = db.exec(base_query).all()
    result = []
    for req in requests:
        student = db.exec(select(Student).where(Student.id == req.student_id)).first()
        if not student:
            continue

        student_user = db.exec(select(User).where(User.id == student.user_id)).first()
        if not student_user:
            continue

        result.append(RecordRequestPublic(
            id=req.id,
            student_email=student_user.email,
            type=req.request_type,
            notes=req.notes,
            status=req.status
        ))
    return result


@router.get("/my", response_model=List[RecordRequestPublic])
def list_my_requests(
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List requests for the current student"""
    student = db.exec(select(Student).where(Student.user_id == current_user["id"])).first()
    if not student:
        return []
    
    requests = db.exec(select(Request).where(Request.student_id == student.id)).all()
    return [
        RecordRequestPublic(
            id=req.id,
            student_email=current_user["email"],
            type=req.request_type,
            notes=req.notes,
            status=req.status
        )
        for req in requests
    ]


@router.post("/", response_model=RecordRequestPublic, status_code=status.HTTP_201_CREATED)
def create_request(
    payload: RecordRequestCreate,
    current_user=Depends(require_roles([Role.STUDENT.value])),
    db: Session = Depends(get_db)
):
    """Create a new document request (student only)"""
    # Find student profile
    student = db.exec(select(Student).where(Student.user_id == current_user["id"])).first()
    if not student:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Student profile not found. Please complete registration first."
        )
    
    # Get current pricing for the service type
    pricing = db.exec(
        select(ServicePricing).where(
            ServicePricing.service_type == payload.type,
            ServicePricing.is_active == True,
            ServicePricing.effective_to.is_(None)
        )
    ).first()
    
    if not pricing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"No active pricing found for service type: {payload.type}"
        )
    
    # Create request
    new_request = Request(
        student_id=student.id,
        service_pricing_id=pricing.id,
        request_type=payload.type,
        notes=payload.notes,
        price_snapshot=pricing.amount,
        status="submitted"
    )
    db.add(new_request)
    db.commit()
    db.refresh(new_request)
    
    # Log status history
    history = RequestStatusHistory(
        request_id=new_request.id,
        from_status=None,
        to_status="submitted",
        changed_by=current_user["id"],
        notes="Request created"
    )
    db.add(history)
    db.commit()
    
    return RecordRequestPublic(
        id=new_request.id,
        student_email=current_user["email"],
        type=new_request.request_type,
        notes=new_request.notes,
        status=new_request.status
    )


@router.post("/{request_id}/approve", status_code=status.HTTP_200_OK)
def approve_request(
    request_id: int,
    current_user=Depends(require_roles([Role.REGISTRAR.value, Role.ADMIN.value])),
    db: Session = Depends(get_db)
):
    """Approve a request (registrar/admin only)"""
    request = db.exec(select(Request).where(Request.id == request_id)).first()
    if not request:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Request not found")
    
    if request.status != "submitted":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot approve request with status: {request.status}"
        )
    
    old_status = request.status
    request.status = "approved"
    request.approved_by = current_user["id"]
    request.updated_at = datetime.utcnow()
    db.add(request)
    
    history = RequestStatusHistory(
        request_id=request.id,
        from_status=old_status,
        to_status="approved",
        changed_by=current_user["id"],
        notes="Request approved"
    )
    db.add(history)
    db.commit()
    
    return {"message": "Request approved", "status": request.status}


@router.post("/{request_id}/deny", status_code=status.HTTP_200_OK)
def deny_request(
    request_id: int,
    current_user=Depends(require_roles([Role.REGISTRAR.value, Role.ADMIN.value])),
    db: Session = Depends(get_db)
):
    """Deny a request (registrar/admin only)"""
    request = db.exec(select(Request).where(Request.id == request_id)).first()
    if not request:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Request not found")
    
    if request.status not in ["submitted", "verifying"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot deny request with status: {request.status}"
        )
    
    old_status = request.status
    request.status = "denied"
    request.updated_at = datetime.utcnow()
    db.add(request)
    
    history = RequestStatusHistory(
        request_id=request.id,
        from_status=old_status,
        to_status="denied",
        changed_by=current_user["id"],
        notes="Request denied"
    )
    db.add(history)
    db.commit()
    
    return {"message": "Request denied", "status": request.status}


@router.post("/{request_id}/fulfill", status_code=status.HTTP_200_OK)
def fulfill_request(
    request_id: int,
    current_user=Depends(require_roles([
        Role.REGISTRAR.value,
        Role.ADMIN.value,
        Role.RECORDS_ASSOCIATE.value
    ])),
    db: Session = Depends(get_db)
):
    """Mark request as fulfilled (registrar/admin/associate)"""
    request = db.exec(select(Request).where(Request.id == request_id)).first()
    if not request:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Request not found")
    
    if request.status != "approved":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot fulfill request with status: {request.status}. Must be approved first."
        )
    
    old_status = request.status
    request.status = "fulfilled"
    request.fulfilled_by = current_user["id"]
    request.updated_at = datetime.utcnow()
    db.add(request)
    
    history = RequestStatusHistory(
        request_id=request.id,
        from_status=old_status,
        to_status="fulfilled",
        changed_by=current_user["id"],
        notes="Request fulfilled"
    )
    db.add(history)
    db.commit()
    
    return {"message": "Request fulfilled", "status": request.status}


@router.get("/{request_id}/details", response_model=RequestDetailPublic)
def get_request_details(
    request_id: int,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get detailed information about a request including status history"""
    request = db.exec(select(Request).where(Request.id == request_id)).first()
    if not request:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Request not found")
    
    # Get student info
    student = db.exec(select(Student).where(Student.id == request.student_id)).first()
    if not student:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student not found")
    
    student_user = db.exec(select(User).where(User.id == student.user_id)).first()
    
    # Check authorization: students can only see their own, staff can see all
    if current_user["role"] == "student":
        if student.user_id != current_user["id"]:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")
    
    # Get status history
    history_records = db.exec(
        select(RequestStatusHistory)
        .where(RequestStatusHistory.request_id == request_id)
        .order_by(RequestStatusHistory.created_at)
    ).all()
    
    status_history = []
    for record in history_records:
        changed_by_user = db.exec(select(User).where(User.id == record.changed_by)).first()
        status_history.append(StatusHistoryPublic(
            id=record.id,
            from_status=record.from_status,
            to_status=record.to_status,
            changed_by_email=changed_by_user.email if changed_by_user else "system",
            changed_at=record.created_at,
            notes=record.notes
        ))
    
    return RequestDetailPublic(
        id=request.id,
        student_email=student_user.email,
        student_name=f"{student.first_name} {student.last_name}",
        request_type=request.request_type,
        notes=request.notes,
        status=request.status,
        price_snapshot=request.price_snapshot,
        payment_proof_url=request.payment_proof_url,
        created_at=request.created_at,
        updated_at=request.updated_at,
        status_history=status_history
    )


@router.post("/{request_id}/payment-proof", status_code=status.HTTP_200_OK)
def upload_payment_proof(
    request_id: int,
    payload: PaymentProofUpload,
    current_user=Depends(require_roles([Role.STUDENT.value])),
    db: Session = Depends(get_db)
):
    """Upload payment proof URL for a request (student only)"""
    request = db.exec(select(Request).where(Request.id == request_id)).first()
    if not request:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Request not found")
    
    # Verify ownership
    student = db.exec(select(Student).where(Student.user_id == current_user["id"])).first()
    if not student or request.student_id != student.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")
    
    request.payment_proof_url = payload.payment_proof_url
    request.updated_at = datetime.utcnow()
    db.add(request)
    db.commit()
    
    return {"message": "Payment proof uploaded", "payment_proof_url": request.payment_proof_url}
