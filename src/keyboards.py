from aiogram.types.web_app_info import WebAppInfo
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

from src.config import settings

def _webapp_button(text: str, path: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(
            text=text,
            web_app=WebAppInfo(url=f"{settings.WEBAPP_URL.rstrip('/')}{path}")
        )]
    ])

def get_schedule_keyboard():
    return _webapp_button("Відкрити застосунок", "/user/hostlist/index.html")

def setup_schedule_keyboard():
    return _webapp_button("Налаштувати графік", "/admin/dashboard/index.html")