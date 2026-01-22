from enum import Enum


class Role(str, Enum):
    STUDENT = "student"
    COLLEGE_IN_CHARGE = "college_in_charge"
    RECORDS_ASSOCIATE = "records_associate"
    REGISTRAR = "registrar"
    ADMIN = "admin"
