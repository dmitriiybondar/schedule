import datetime

from typing import Literal
from pydantic import BaseModel, ConfigDict, field_serializer, model_validator, field_validator

from src.utils import now_local
from src.enums import SlotState
from src.validators import clean_comment

class HostOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    telegram_id: int
    full_name: str
    username: str | None
    avatar: str | None


class SlotPublicOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    date: datetime.date
    start_time: datetime.time
    end_time: datetime.time

    @field_serializer("start_time", "end_time")
    def format_time(self, value: datetime.time) -> str:
        return value.strftime("%H:%M")


class SlotHostOut(SlotPublicOut):
    state: SlotState
    client_id: int | None
    comment: str | None


class SlotCreatedOut(BaseModel):
    slot_id: int


class CreateSlotInfo(BaseModel):
    date: datetime.date
    start_time: datetime.time
    end_time: datetime.time

    @model_validator(mode="after")
    def check_slot(self):
        now = now_local()

        if self.end_time <= self.start_time:
            raise ValueError("Кінець слоту має бути пізніше за початок")
        
        if self.date < now.date() or (self.date == now.date() and self.start_time <= now.time()):
            raise ValueError("Не можна створити слот у минулому")

        if self.date > now.date() + datetime.timedelta(days=14):
            raise ValueError("Слот можна створити не більше ніж на 14 днів уперед")
        
        return self


class StateChangeInfo(BaseModel):
    state: Literal[SlotState.ACTIVE, SlotState.DISABLED]


class BookingInfo(BaseModel):
    comment: str | None = None

    @field_validator("comment")
    @classmethod
    def validate_comment(cls, value: str | None) -> str | None:
        return clean_comment(value)