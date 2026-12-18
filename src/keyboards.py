from aiogram.types.web_app_info import WebAppInfo
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

from src.config import settings

WEBAPP_VERSION = "21"

def _webapp_button(text: str, path: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(
            text=text,
            web_app=WebAppInfo(url=f"{settings.WEBAPP_URL.rstrip('/')}{path}?v={WEBAPP_VERSION}")
        )]
    ])

def get_schedule_keyboard() -> InlineKeyboardMarkup:
    return _webapp_button("Відкрити застосунок", "/user/hostlist/index.html")

def setup_schedule_keyboard() -> InlineKeyboardMarkup:
    return _webapp_button("Налаштувати графік", "/admin/dashboard/index.html")

def delete_confirm_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text="Так", callback_data="delete:yes"),
        InlineKeyboardButton(text="Ні", callback_data="delete:no"),
    ]])