from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

from aiogram.fsm.context import FSMContext
from aiogram.fsm.storage.base import StorageKey
from aiogram.fsm.storage.memory import MemoryStorage
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.database.models import User


def make_message(user_id: int, text: str | None = None, contact: SimpleNamespace | None = None) -> MagicMock:
    message = MagicMock()
    message.from_user.id = user_id
    message.from_user.username = "tester"
    message.text = text
    message.contact = contact
    message.answer = AsyncMock()
    message.bot.get_user_profile_photos = AsyncMock(return_value=SimpleNamespace(total_count=0))
    return message


def make_contact(user_id: int | None, phone_number: str = "380501234567") -> SimpleNamespace:
    return SimpleNamespace(user_id=user_id, phone_number=phone_number)


def make_callback(user_id: int, data: str) -> MagicMock:
    callback = MagicMock()
    callback.from_user.id = user_id
    callback.data = data
    callback.message.edit_text = AsyncMock()
    callback.answer = AsyncMock()
    return callback


def make_state(user_id: int) -> FSMContext:
    key = StorageKey(bot_id=1, chat_id=user_id, user_id=user_id)
    return FSMContext(storage=MemoryStorage(), key=key)


def answers(message: MagicMock) -> list[str]:
    return [call.args[0] for call in message.answer.await_args_list]


async def fetch_user(session: AsyncSession, telegram_id: int) -> User | None:
    stmt = select(User).where(User.telegram_id == telegram_id).execution_options(populate_existing=True)
    return await session.scalar(stmt)
