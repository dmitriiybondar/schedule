from aiogram import Router
from aiogram.types import Message
from aiogram.filters import Command
from sqlalchemy.ext.asyncio import AsyncSession

from src.middlewares.host import HostCheckMiddleware
from src.keyboards import setup_schedule_keyboard
from src.services.avatars import refresh_avatar

router = Router()
router.message.middleware(HostCheckMiddleware())

@router.message(Command("setup_schedule"))
async def setup_schedule(message: Message, session: AsyncSession) -> None:
    await message.answer("Налаштувати графік", reply_markup=setup_schedule_keyboard())
    await refresh_avatar(message.bot, session, message.from_user.id)