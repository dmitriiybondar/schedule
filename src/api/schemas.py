import datetime
from pydantic import BaseModel, ConfigDict, field_serializer, model_validator
from src.database.models import SlotState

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


class CreateSlotInfo(BaseModel):
    date: datetime.date
    start_time: datetime.time
    end_time: datetime.time

    @model_validator(mode="after")
    def check_order(self):
        if self.end_time <= self.start_time:
            raise ValueError("Кінець слоту має бути пізніше за початок")
        return self