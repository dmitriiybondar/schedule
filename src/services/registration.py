import os
import glob
import logging

from aiogram import Bot
from aiogram.fsm.context import FSMContext
from aiogram.exceptions import TelegramAPIError
from aiogram.types import Message
from sqlalchemy.ext.asyncio import AsyncSession

from src.config import settings
from src.enums import RegActions
from src.states.user_states import SignUp
from src.database.crud.users import update_avatar, get_user

logger = logging.getLogger(__name__)


def _avatar_filename(user_id: int, file_unique_id: str) -> str:
    return f"{user_id}_{file_unique_id}.jpg"

def delete_avatar(user_id: int) -> None:
    pattern = os.path.join(settings.AVATARS_DIR, f"{user_id}_*.jpg")
    for path in glob.glob(pattern) + [os.path.join(settings.AVATARS_DIR, f"{user_id}.jpg")]:
        if os.path.exists(path):
            os.remove(path)


async def sign_up(message: Message, state: FSMContext, next_action: RegActions | None = None):
    await state.update_data(
        telegram_id=message.from_user.id,
        username=message.from_user.username,
        next_action=next_action,
    )

    await state.set_state(SignUp.full_name)
    await message.answer("Введіть своє ПІБ")


async def save_avatar(bot: Bot, user_id: int, current: str | None = None) -> str | None:
    photos = await bot.get_user_profile_photos(user_id, limit=1)

    if photos.total_count == 0:
        delete_avatar(user_id)
        return None

    photo = photos.photos[0][-1]
    filename = _avatar_filename(user_id, photo.file_unique_id)
    url = f"/static/avatars/{filename}"

    if url == current:
        return current

    delete_avatar(user_id)
    file = await bot.get_file(photo.file_id)
    os.makedirs(settings.AVATARS_DIR, exist_ok=True)

    await bot.download_file(file.file_path, destination=os.path.join(settings.AVATARS_DIR, filename))
    return url


async def refresh_avatar(bot: Bot, session: AsyncSession, user_id: int) -> None:
    user = await get_user(session, user_id)

    try:
        avatar = await save_avatar(bot, user_id, user.avatar)
    except TelegramAPIError:
        logger.warning("Не вдалося оновити аватар користувача %s", user_id, exc_info=True)
        return

    if avatar != user.avatar:
        await update_avatar(session, user_id, avatar)
        await session.commit()
