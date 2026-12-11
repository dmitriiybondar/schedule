from enum import StrEnum

class UserRole(StrEnum):
    USER = "user"
    HOST = "host"

class SlotState(StrEnum):
    ACTIVE = "active"
    BOOKED = "booked"
    DISABLED = "disabled"

class RegActions(StrEnum):
    OPEN_SCHEDULE = "open_schedule"
    BECOME_HOST = "become_host"
    SETUP_SCHEDULE = "setup_schedule"