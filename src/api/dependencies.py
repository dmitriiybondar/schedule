import datetime

from fastapi import Depends, Header, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from aiogram.utils.web_app import safe_parse_webapp_init_data

from src.database.connection import get_db
from src.database.crud.users import get_role
from src.enums import UserRole
from src.config import settings

INIT_DATA_TTL = datetime.timedelta(hours=24)

async def get_telegram_id(x_telegram_init_data: str = Header()) -> int:
    try:
        web_app_data = safe_parse_webapp_init_data(token=settings.BOT_TOKEN, init_data=x_telegram_init_data)
    except ValueError:
        raise HTTPException(status_code=401, detail="Недійсні дані авторизації Telegram")

    if web_app_data.user is None:
        raise HTTPException(status_code=401, detail="Недійсні дані авторизації Telegram")

    if datetime.datetime.now(datetime.timezone.utc) - web_app_data.auth_date > INIT_DATA_TTL:
        raise HTTPException(status_code=401, detail="Сесія застаріла, відкрийте застосунок знову")
    
    return web_app_data.user.id

async def get_host_id(session: AsyncSession = Depends(get_db), telegram_id: int = Depends(get_telegram_id)) -> int:
    role = await get_role(session, telegram_id)
    if role != UserRole.HOST:
        raise HTTPException(status_code=403, detail="Доступно тільки для хостів")
    return telegram_id