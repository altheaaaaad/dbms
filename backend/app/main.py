from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import select
from .config import settings
from .database import create_db_and_tables, get_session
from .models import User, Department, Program, ServicePricing, Student
from .roles import Role
from .routers import auth, health, requests, resources
from .security import hash_password

app = FastAPI(title=settings.app_name)

if settings.cors_origins:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[settings.cors_origins] if isinstance(settings.cors_origins, str) else settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )


@app.on_event("startup")
def startup_event():
    create_db_and_tables()
    seed_departments_and_programs()
    seed_demo_users()
    seed_service_pricing()
    seed_demo_student()


def seed_demo_users() -> None:
    demo_users = {
        "student@pup.edu.ph": Role.STUDENT.value,
        "cic@pup.edu.ph": Role.COLLEGE_IN_CHARGE.value,
        "associate@pup.edu.ph": Role.RECORDS_ASSOCIATE.value,
        "registrar@pup.edu.ph": Role.REGISTRAR.value,
        "admin@pup.edu.ph": Role.ADMIN.value,
    }
    with get_session() as session:
        ccis = session.exec(select(Department).where(Department.code == "CCIS")).first()
        for email, role in demo_users.items():
            existing = session.exec(select(User).where(User.email == email)).first()
            if existing:
                # Backfill department for CIC if missing
                if role == Role.COLLEGE_IN_CHARGE.value and existing.department_id is None and ccis:
                    existing.department_id = ccis.id
                    session.add(existing)
                continue

            department_id = ccis.id if role == Role.COLLEGE_IN_CHARGE.value and ccis else None
            user = User(
                email=email,
                role=role,
                hashed_password=hash_password("password123"),
                department_id=department_id,
            )
            session.add(user)
        session.commit()


def seed_departments_and_programs() -> None:
    """Seed PUP colleges and programs"""
    depts_data = [
        {"code": "CAFA", "name": "College of Architecture, Fine Arts and Design"},
        {"code": "CBA", "name": "College of Business Administration"},
        {"code": "CCIS", "name": "College of Computer and Information Sciences"},
        {"code": "CE", "name": "College of Engineering"},
        {"code": "CADBE", "name": "College of Arts, Behavioral and Business Sciences"},
    ]
    
    programs_data = [
        {"dept_code": "CCIS", "code": "BSCS", "name": "Bachelor of Science in Computer Science", "level": "Bachelor"},
        {"dept_code": "CCIS", "code": "BSIT", "name": "Bachelor of Science in Information Technology", "level": "Bachelor"},
        {"dept_code": "CE", "code": "BSCE", "name": "Bachelor of Science in Civil Engineering", "level": "Bachelor"},
        {"dept_code": "CE", "code": "BSEE", "name": "Bachelor of Science in Electrical Engineering", "level": "Bachelor"},
        {"dept_code": "CBA", "code": "BSBA", "name": "Bachelor of Science in Business Administration", "level": "Bachelor"},
        {"dept_code": "CBA", "code": "BSA", "name": "Bachelor of Science in Accountancy", "level": "Bachelor"},
        {"dept_code": "CAFA", "code": "BSARCH", "name": "Bachelor of Science in Architecture", "level": "Bachelor"},
    ]
    
    with get_session() as session:
        dept_map = {}
        for dept_data in depts_data:
            existing = session.exec(select(Department).where(Department.code == dept_data["code"])).first()
            if not existing:
                dept = Department(**dept_data)
                session.add(dept)
                session.commit()
                session.refresh(dept)
                dept_map[dept.code] = dept.id
            else:
                dept_map[existing.code] = existing.id
        
        for prog_data in programs_data:
            existing = session.exec(select(Program).where(Program.code == prog_data["code"])).first()
            if not existing:
                prog = Program(
                    department_id=dept_map[prog_data["dept_code"]],
                    code=prog_data["code"],
                    name=prog_data["name"],
                    degree_level=prog_data["level"]
                )
                session.add(prog)
        session.commit()


def seed_service_pricing() -> None:
    """Seed default pricing for registrar services"""
    from datetime import datetime
    
    services = [
        {"type": "TOR", "desc": "Transcript of Records", "amount": 150.0},
        {"type": "DIPLOMA", "desc": "Diploma Copy", "amount": 200.0},
        {"type": "CERT_ENROLLMENT", "desc": "Certificate of Enrollment", "amount": 50.0},
        {"type": "CERT_GRADUATION", "desc": "Certificate of Graduation", "amount": 100.0},
        {"type": "CERT_GRADES", "desc": "Certificate of Grades", "amount": 75.0},
        {"type": "CAV", "desc": "Certification, Authentication, Verification", "amount": 100.0},
    ]
    
    with get_session() as session:
        for svc in services:
            existing = session.exec(
                select(ServicePricing).where(
                    ServicePricing.service_type == svc["type"],
                    ServicePricing.effective_to.is_(None)
                )
            ).first()
            if not existing:
                pricing = ServicePricing(
                    service_type=svc["type"],
                    description=svc["desc"],
                    amount=svc["amount"],
                    effective_from=datetime.utcnow()
                )
                session.add(pricing)
        session.commit()


def seed_demo_student() -> None:
    """Create a demo student profile for student@pup.edu.ph"""
    with get_session() as session:
        # Find student user
        user = session.exec(select(User).where(User.email == "student@pup.edu.ph")).first()
        if not user:
            return
        
        # Check if student profile exists
        existing = session.exec(select(Student).where(Student.user_id == user.id)).first()
        if existing:
            return
        
        # Get BSCS program
        program = session.exec(select(Program).where(Program.code == "BSCS")).first()
        if not program:
            return
        
        # Create student profile
        student = Student(
            user_id=user.id,
            student_number="2021-00001-MN-0",
            first_name="Juan",
            middle_name="Dela",
            last_name="Cruz",
            program_id=program.id,
            year_level=3,
            enrollment_status="active"
        )
        session.add(student)
        session.commit()


app.include_router(health.router)
app.include_router(auth.router, prefix="/api")
app.include_router(requests.router, prefix="/api")
app.include_router(resources.router, prefix="/api")


@app.get("/")
def root():
    return {"message": settings.app_name}
