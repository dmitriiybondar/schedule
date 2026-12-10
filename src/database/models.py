import datetime
import enum

from sqlalchemy import CheckConstraint, UniqueConstraint, Enum, ForeignKey, Index, func
from sqlalchemy.orm import Mapped, mapped_column

from .base import Base

class UserRole(enum.StrEnum):
    USER = "user"
    HOST = "host"

class SlotState(enum.StrEnum):
    ACTIVE = "active"
    BOOKED = "booked"
    DISABLED = "disabled"

def _enum_values(enum_cls: type[enum.Enum]) -> list[str]:
    return [member.value for member in enum_cls]

class User(Base):
    __tablename__ = "users"

    telegram_id: Mapped[int] = mapped_column(primary_key=True, autoincrement=False)
    username: Mapped[str | None]
    phone_number: Mapped[str]
    full_name: Mapped[str]
    role: Mapped[UserRole] = mapped_column(
        Enum(UserRole, name="user_role_enum", values_callable=_enum_values),
        default=UserRole.USER
    )
    avatar: Mapped[str | None]
    created_at: Mapped[datetime.datetime] = mapped_column(server_default=func.now())

class Slot(Base):
    __tablename__ = "slots"
    __table_args__ = (
        Index("ix_slots_host_date", "host_id", "date"),
        CheckConstraint("end_time > start_time", name="time_order"),
        UniqueConstraint("host_id", "date", "start_time", name="uq_slots_host_date_start"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    host_id: Mapped[int] = mapped_column(ForeignKey("users.telegram_id", ondelete="CASCADE"))
    date: Mapped[datetime.date]
    start_time: Mapped[datetime.time]
    end_time: Mapped[datetime.time]
    state: Mapped[SlotState] = mapped_column(
        Enum(SlotState, name="slot_state_enum", values_callable=_enum_values),
        default=SlotState.ACTIVE
    )
    client_id: Mapped[int | None] = mapped_column(ForeignKey("users.telegram_id", ondelete="SET NULL"))
    created_at: Mapped[datetime.datetime] = mapped_column(server_default=func.now())

