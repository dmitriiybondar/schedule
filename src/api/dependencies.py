from fastapi import Depends, Header, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from aiogram.utils.web_app import safe_parse_webapp_init_data

from src.database.connection import get_db
from src.database.crud.users import get_role
from src.database.models import UserRole
from src.config import settings

async def get_telegram_id(x_telegram_init_data: str = Header()) -> int:
    try:
        web_app_data = safe_parse_webapp_init_data(
            token=settings.BOT_TOKEN,
            init_data=x_telegram_init_data
        )

        return web_app_data.user.id

    except ValueError:
        raise HTTPException(status_code=403, detail="Недійсні дані авторизації Telegram")

async def get_host_id(session: AsyncSession = Depends(get_db), telegram_id: int = Depends(get_telegram_id)) -> int:
    role = await get_role(session, telegram_id)
    if role != UserRole.HOST:
        raise HTTPException(status_code=403, detail="Доступно тільки для хостів")
    return telegram_id