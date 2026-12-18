from aiogram import Router
from aiogram.types import Message
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from sqlalchemy.ext.asyncio import AsyncSession

from src.database.crud.users import get_user
from src.keyboards import get_schedule_keyboard
from src.services.registration import sign_up
from src.enums import RegActions

router = Router()

@router.message(Command("book_time"))
async def open_schedule(message: Message, state: FSMContext, session: AsyncSession) -> None:
    user_id = message.from_user.id
    user = await get_user(session, user_id)

    if user:
        await message.answer("Забронювати час", reply_markup=get_schedule_keyboard())

    else:
        await message.answer("Для початку пройдіть реєстрацію. Вона проходиться один раз при першому бронюванні")
        await sign_up(message, state, next_action=RegActions.OPEN_SCHEDULE)