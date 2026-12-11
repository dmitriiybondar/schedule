from aiogram import Router
from aiogram.types import Message
from aiogram.filters import Command

from src.middlewares.host import HostCheckMiddleware
from src.keyboards import setup_schedule_keyboard


router = Router()
router.message.middleware(HostCheckMiddleware())

@router.message(Command("setup_schedule"))
async def setup_schedule(message: Message):
    await message.answer("Налаштувати графік", reply_markup=setup_schedule_keyboard())