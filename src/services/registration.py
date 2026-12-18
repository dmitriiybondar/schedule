from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from src.enums import RegActions
from src.states.user_states import SignUp


async def sign_up(message: Message, state: FSMContext, next_action: RegActions | None = None) -> None:
    await state.update_data(
        telegram_id=message.from_user.id,
        username=message.from_user.username,
        next_action=next_action,
    )

    await state.set_state(SignUp.full_name)
    await message.answer("Введіть своє ПІБ")
