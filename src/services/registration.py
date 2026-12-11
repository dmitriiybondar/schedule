import os

from aiogram import Bot
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from src.config import settings
from src.enums import RegActions
from src.states.user_states import SignUp

async def sign_up(message: Message, state: FSMContext, next_action: RegActions | None = None):
    user_id = message.from_user.id
    username = message.from_user.username

    avatar = await save_avatar(message.bot, user_id)

    await state.update_data(
        telegram_id=user_id,
        username=username,
        next_action=next_action,
        avatar=avatar
    )

    await state.set_state(SignUp.full_name)
    await message.answer("Введіть своє ПІБ")


async def save_avatar(bot: Bot, user_id: int) -> str | None:
    photos = await bot.get_user_profile_photos(user_id, limit=1)

    if photos.total_count == 0:
        return None

    file_id = photos.photos[0][-1].file_id
    file = await bot.get_file(file_id)

    os.makedirs(settings.AVATARS_DIR, exist_ok=True)
    save_path = os.path.join(settings.AVATARS_DIR, f"{user_id}.jpg")

    await bot.download_file(file.file_path, destination=save_path)
    return f"/static/avatars/{user_id}.jpg"