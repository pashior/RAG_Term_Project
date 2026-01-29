from enum import Enum


class Intent(Enum):
    REGISTRATION = "REGISTRATION"
    STAFF_LOOKUP = "STAFF_LOOKUP"
    COURSE = "COURSE"
    POLICY = "POLICY"
    UNKNOWN = "UNKNOWN"