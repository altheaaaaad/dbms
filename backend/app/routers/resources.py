from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select
from ..database import get_db
from ..dependencies import get_current_user
from ..models import Department, Program, ServicePricing, Student, User
from ..schemas import DepartmentPublic, ProgramPublic, ServicePricingPublic, StudentProfilePublic

router = APIRouter(prefix="/resources", tags=["resources"])


@router.get("/departments", response_model=List[DepartmentPublic])
def list_departments(db: Session = Depends(get_db)):
    """List all active departments/colleges"""
    departments = db.exec(select(Department).where(Department.is_active == True)).all()
    return departments


@router.get("/programs", response_model=List[ProgramPublic])
def list_programs(department_id: int | None = None, db: Session = Depends(get_db)):
    """List all active programs, optionally filtered by department"""
    query = select(Program).where(Program.is_active == True)
    if department_id:
        query = query.where(Program.department_id == department_id)
    programs = db.exec(query).all()
    return programs


@router.get("/services", response_model=List[ServicePricingPublic])
def list_services(db: Session = Depends(get_db)):
    """List all active services with current pricing"""
    services = db.exec(
        select(ServicePricing).where(
            ServicePricing.is_active == True,
            ServicePricing.effective_to.is_(None)
        )
    ).all()
    return services


@router.get("/student/profile", response_model=StudentProfilePublic)
def get_student_profile(
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get the current user's student profile"""
    student = db.exec(select(Student).where(Student.user_id == current_user["id"])).first()
    if not student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student profile not found"
        )
    
    program = db.exec(select(Program).where(Program.id == student.program_id)).first()
    department = db.exec(select(Department).where(Department.id == program.department_id)).first() if program else None
    user = db.exec(select(User).where(User.id == student.user_id)).first()
    
    return StudentProfilePublic(
        id=student.id,
        student_number=student.student_number,
        first_name=student.first_name,
        middle_name=student.middle_name,
        last_name=student.last_name,
        program_name=program.name if program else "N/A",
        department_name=department.name if department else "N/A",
        year_level=student.year_level,
        email=user.email if user else ""
    )
