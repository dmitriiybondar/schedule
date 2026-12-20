import html
import logging 

from aiogram import Bot
from aiogram.enums import ParseMode
from aiogram.exceptions import TelegramAPIError

from src.database.models import User, Slot

logger = logging.getLogger(__name__)


def _slot_time(slot: Slot) -> str:
    return f"{slot.date:%d.%m.%Y} {slot.start_time:%H:%M}-{slot.end_time:%H:%M}"

async def _send(bot: Bot, chat_id: int, text: str) -> None:
    try:
        await bot.send_message(chat_id, text, parse_mode=ParseMode.HTML)
    except TelegramAPIError:
        logger.exception("Failed to send booking notification to %s", chat_id)


async def notify_booking(bot: Bot, slot: Slot, client: User, host: User) -> None:
    time = _slot_time(slot)

    client_text = (
        "✅ Час успішно заброньовано:\n\n"
        f"<b>Хост</b>: {html.escape(host.full_name)} " 
        + (f"@{html.escape(host.username)}" if host.username else "")
        + (f"\n<b>Час</b>: {time}")
    )

    host_text = (
        "📅 Нове бронювання:\n"
        f"\n<b>Клієнт</b>: {html.escape(client.full_name)} "
        + (f"@{html.escape(client.username)}" if client.username else "")
        + (f"\n<b>Телефон</b>: {html.escape(client.phone_number)}")
        + (f"\n<b>Час</b>: {time}")
        + (f"\n<b>Коментар</b>: {html.escape(slot.comment)}" if slot.comment else "")
    )

    await _send(bot, client.telegram_id, client_text)
    await _send(bot, host.telegram_id, host_text)