import datetime
import hashlib
import hmac
import json
import time

from urllib.parse import urlencode
from sqlalchemy.ext.asyncio import AsyncSession

from src.config import settings
from src.database.crud.users import create_user
from src.database.models import Slot
from src.enums import UserRole, SlotState
from src.utils import now_local

def make_init_data(user_id: int, auth_date: int | None = None, bot_token: str | None = None) -> str:
    fields = {
        "auth_date": str(auth_date or int (time.time())),
        "user": json.dumps({"id": user_id, "first_name": "Test"}),
    }
    check_string = "\n".join(f"{k}={v}" for k, v in sorted(fields.items()))
    secret = hmac.new(b"WebAppData", (bot_token or settings.BOT_TOKEN).encode(), hashlib.sha256).digest()
    fields["hash"] = hmac.new(secret, check_string.encode(), hashlib.sha256).hexdigest()
    return urlencode(fields)

def auth(user_id: int, **kwargs) -> dict[str, str]:
    return {"X-Telegram-Init-Data": make_init_data(user_id, **kwargs)}

def tomorrow() -> datetime.date:
    return now_local().date() + datetime.timedelta(days=1)

async def make_user(session: AsyncSession, telegram_id: int, role: UserRole = UserRole.USER, full_name: str = "Test User") -> None:
    await create_user(session, telegram_id, None, full_name, "+380000000000", role)
    await session.commit()

async def make_slot(
        session: AsyncSession,
        host_id: int, 
        date: datetime.date,
        start: str = "10:00",
        end: str = "11:00",
        state: SlotState = SlotState.ACTIVE,
        client_id: int | None = None,
    ) -> int:

    slot = Slot(
        host_id=host_id,
        date=date,
        start_time=datetime.time.fromisoformat(start),
        end_time=datetime.time.fromisoformat(end),
        state=state,
        client_id=client_id,
    )

    session.add(slot)
    await session.commit()
    return slot.id