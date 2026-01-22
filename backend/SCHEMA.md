# Database Schema Overview

## Tables Created

### Auth & Users
- **user** - System users with roles (student, cic, records_associate, registrar, admin)
- **refreshtoken** - Refresh tokens for auth rotation

### Academic Structure
- **department** - Colleges/departments (e.g., CCIS, CE, CBA)
- **program** - Degree programs (BSCS, BSIT, etc.) linked to departments
- **student** - Student profiles linked to users, includes student_number, program, year_level, enrollment_status

### Services & Pricing
- **servicepricing** - Pricing for registrar services (TOR, Diploma, etc.) with effective date ranges

### Requests & Documents
- **request** - Document/record requests with status workflow, price snapshot, payment verification
- **requeststatushistory** - Audit trail for request status changes
- **document** - File storage metadata with integrity hashing and archival support

### Audit
- **auditlog** - System-wide action logging (who did what, when)

## Seeded Data

### Demo Users
All with password `password123`:
- student@pup.edu.ph (student)
- cic@pup.edu.ph (college_in_charge)
- associate@pup.edu.ph (records_associate)
- registrar@pup.edu.ph (registrar)
- admin@pup.edu.ph (admin)

### Departments
- CAFA - College of Architecture, Fine Arts and Design
- CBA - College of Business Administration
- CCIS - College of Computer and Information Sciences
- CE - College of Engineering
- CADBE - College of Arts, Behavioral and Business Sciences

### Programs
- BSCS, BSIT (under CCIS)
- BSCE, BSEE (under CE)
- BSBA, BSA (under CBA)
- BSARCH (under CAFA)

### Service Pricing (PHP)
- TOR (Transcript of Records): ₱150
- DIPLOMA: ₱200
- CERT_ENROLLMENT: ₱50
- CERT_GRADUATION: ₱100
- CERT_GRADES: ₱75
- CAV (Certification, Authentication, Verification): ₱100

## Request Status Flow
1. **submitted** → initial student submission
2. **verifying** → CIC/Registrar checking
3. **approved** / **denied** → decision
4. **fulfilled** → documents ready
5. **closed** → completed/archived

## Key Relationships
- User → Student (1:1 for student role)
- Department → Programs (1:many)
- Student → Requests (1:many)
- Request → StatusHistory (1:many)
- Request → Documents (1:many)

All timestamps are UTC. Foreign keys enforce referential integrity.
