from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from aiogram.exceptions import TelegramNetworkError
from aiogram.methods import GetUserProfilePhotos

from src.config import settings
from src.enums import UserRole
from src.handlers.host import setup_schedule
from src.handlers.user import delete_confirm
from src.services.registration import refresh_avatar, save_avatar
from tests.bot_fakes import fetch_user, make_callback, make_message
from tests.helpers import make_user

USER_ID = 1
OTHER_ID = 2


@pytest.fixture(autouse=True)
def avatars_dir(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "AVATARS_DIR", str(tmp_path))
    return tmp_path


def avatar_url(unique_id: str) -> str:
    return f"/static/avatars/{USER_ID}_{unique_id}.jpg"


def with_photo(message, unique_id: str = "uniq1"):
    """Підробляє бота так, ніби в Telegram у користувача є фото з таким file_unique_id."""
    async def download(file_path, destination):
        with open(destination, "wb") as f:
            f.write(unique_id.encode())

    bot = message.bot
    bot.get_user_profile_photos = AsyncMock(return_value=SimpleNamespace(
        total_count=1,
        photos=[[SimpleNamespace(file_id=f"file-{unique_id}", file_unique_id=unique_id)]],
    ))
    bot.get_file = AsyncMock(return_value=SimpleNamespace(file_path=f"photos/{unique_id}.jpg"))
    bot.download_file = AsyncMock(side_effect=download)
    return bot


# --- save_avatar ---

async def test_save_avatar_downloads_photo(avatars_dir):
    bot = with_photo(make_message(USER_ID))

    url = await save_avatar(bot, USER_ID)

    assert url == avatar_url("uniq1")
    assert (avatars_dir / f"{USER_ID}_uniq1.jpg").read_bytes() == b"uniq1"


async def test_save_avatar_same_photo_not_downloaded_again(avatars_dir):
    bot = with_photo(make_message(USER_ID))
    current = await save_avatar(bot, USER_ID)
    bot.get_file.reset_mock()
    bot.download_file.reset_mock()

    url = await save_avatar(bot, USER_ID, current)

    assert url == current
    bot.get_file.assert_not_awaited()
    bot.download_file.assert_not_awaited()
    assert (avatars_dir / f"{USER_ID}_uniq1.jpg").exists()


async def test_save_avatar_new_photo_replaces_old_file(avatars_dir):
    message = make_message(USER_ID)
    current = await save_avatar(with_photo(message, "uniq1"), USER_ID)

    url = await save_avatar(with_photo(message, "uniq2"), USER_ID, current)

    assert url == avatar_url("uniq2")
    assert not (avatars_dir / f"{USER_ID}_uniq1.jpg").exists()
    assert (avatars_dir / f"{USER_ID}_uniq2.jpg").read_bytes() == b"uniq2"


async def test_save_avatar_without_photo_removes_old_file(avatars_dir):
    old_file = avatars_dir / f"{USER_ID}_uniq1.jpg"
    old_file.write_bytes(b"old photo")
    bot = make_message(USER_ID).bot

    url = await save_avatar(bot, USER_ID, avatar_url("uniq1"))

    assert url is None
    assert not old_file.exists()


# --- delete_confirm ---

async def test_delete_confirm_removes_only_own_avatar_files(session, avatars_dir):
    await make_user(session, USER_ID)
    own_files = [avatars_dir / f"{USER_ID}_uniq1.jpg", avatars_dir / f"{USER_ID}.jpg"]
    other_file = avatars_dir / f"{OTHER_ID}_uniq9.jpg"
    for path in [*own_files, other_file]:
        path.write_bytes(b"photo")

    await delete_confirm(make_callback(USER_ID, "delete:yes"), session)

    assert not any(path.exists() for path in own_files)
    assert other_file.exists()


async def test_delete_confirm_without_avatar_file(session):
    await make_user(session, USER_ID)
    callback = make_callback(USER_ID, "delete:yes")

    await delete_confirm(callback, session)

    callback.message.edit_text.assert_awaited_once_with("Акаунт успішно видалено")


# --- refresh_avatar / setup_schedule ---

async def test_refresh_avatar_updates_db(session):
    await make_user(session, USER_ID, UserRole.HOST)
    bot = with_photo(make_message(USER_ID))

    await refresh_avatar(bot, session, USER_ID)

    user = await fetch_user(session, USER_ID)
    assert user.avatar == avatar_url("uniq1")


async def test_refresh_avatar_telegram_error_keeps_old_avatar(session, avatars_dir):
    await make_user(session, USER_ID, UserRole.HOST)
    await refresh_avatar(with_photo(make_message(USER_ID)), session, USER_ID)

    bot = make_message(USER_ID).bot
    bot.get_user_profile_photos = AsyncMock(side_effect=TelegramNetworkError(
        method=GetUserProfilePhotos(user_id=USER_ID), message="timeout",
    ))
    await refresh_avatar(bot, session, USER_ID)

    user = await fetch_user(session, USER_ID)
    assert user.avatar == avatar_url("uniq1")
    assert (avatars_dir / f"{USER_ID}_uniq1.jpg").exists()


async def test_setup_schedule_sends_button_and_refreshes_avatar(session):
    await make_user(session, USER_ID, UserRole.HOST)
    message = make_message(USER_ID)
    with_photo(message)

    await setup_schedule(message, session)

    assert message.answer.await_args.args[0] == "Налаштувати графік"
    user = await fetch_user(session, USER_ID)
    assert user.avatar == avatar_url("uniq1")
