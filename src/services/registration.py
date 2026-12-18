import os

from aiogram import Bot
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from src.config import settings
from src.enums import RegActions
from src.states.user_states import SignUp


def _avatar_path(user_id: int) -> str:
    return os.path.join(settings.AVATARS_DIR, f"{user_id}.jpg")


async def sign_up(message: Message, state: FSMContext, next_action: RegActions | None = None):
    await state.update_data(
        telegram_id=message.from_user.id,
        username=message.from_user.username,
        next_action=next_action,
    )

    await state.set_state(SignUp.full_name)
    await message.answer("Введіть своє ПІБ")


async def save_avatar(bot: Bot, user_id: int) -> str | None:
    photos = await bot.get_user_profile_photos(user_id, limit=1)

    if photos.total_count == 0:
        delete_avatar(user_id)
        return None

    file_id = photos.photos[0][-1].file_id
    file = await bot.get_file(file_id)

    os.makedirs(settings.AVATARS_DIR, exist_ok=True)

    await bot.download_file(file.file_path, destination=_avatar_path(user_id))
    return f"/static/avatars/{user_id}.jpg"


def delete_avatar(user_id: int) -> None:
    path = _avatar_path(user_id)
    if os.path.exists(path):
        os.remove(path)