import datetime

from enum import Enum as PyEnum
from sqlalchemy import CheckConstraint, String, UniqueConstraint, Enum, ForeignKey, func, Index, text
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.dialects.postgresql import ExcludeConstraint

from .base import Base
from src.enums import UserRole, SlotState
from src.constants import FULL_NAME_MAX_LENGTH, USERNAME_MAX_LENGTH, PHONE_MAX_LENGTH, AVATAR_PATH_MAX_LENGTH, COMMENT_MAX_LENGTH

def _enum_values(enum_cls: type[PyEnum]) -> list[str]:
    return [member.value for member in enum_cls]

class User(Base):
    __tablename__ = "users"

    telegram_id: Mapped[int] = mapped_column(primary_key=True, autoincrement=False)
    username: Mapped[str | None] = mapped_column(String(USERNAME_MAX_LENGTH))
    phone_number: Mapped[str] = mapped_column(String(PHONE_MAX_LENGTH))
    full_name: Mapped[str] = mapped_column(String(FULL_NAME_MAX_LENGTH))
    role: Mapped[UserRole] = mapped_column(
        Enum(UserRole, name="user_role_enum", values_callable=_enum_values),
        default=UserRole.USER,
        server_default=UserRole.USER.value
    )
    avatar: Mapped[str | None] = mapped_column(String(AVATAR_PATH_MAX_LENGTH))
    created_at: Mapped[datetime.datetime] = mapped_column(server_default=func.now())

class Slot(Base):
    __tablename__ = "slots"
    __table_args__ = (
        Index("ix_slots_client_id", "client_id", postgresql_where=text("client_id IS NOT NULL")),
        CheckConstraint("end_time > start_time", name="time_order"),
        CheckConstraint("(state = 'booked') = (client_id IS NOT NULL)", name="booked_has_client"),
        UniqueConstraint("host_id", "date", "start_time", name="uq_slots_host_date_start"),
        ExcludeConstraint(
            ("host_id", "="),
            (text("tsrange(date + start_time, date + end_time)"), "&&"),
            using="gist",
            name="slots_no_overlap",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    host_id: Mapped[int] = mapped_column(ForeignKey("users.telegram_id", ondelete="CASCADE"))
    date: Mapped[datetime.date]
    start_time: Mapped[datetime.time]
    end_time: Mapped[datetime.time]
    state: Mapped[SlotState] = mapped_column(
        Enum(SlotState, name="slot_state_enum", values_callable=_enum_values),
        default=SlotState.ACTIVE,
        server_default=SlotState.ACTIVE.value
    )
    client_id: Mapped[int | None] = mapped_column(ForeignKey("users.telegram_id", ondelete="SET NULL"))
    comment: Mapped[str | None] = mapped_column(String(COMMENT_MAX_LENGTH))
    created_at: Mapped[datetime.datetime] = mapped_column(server_default=func.now())

