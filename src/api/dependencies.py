import datetime

from fastapi import Depends, Header, Request
from sqlalchemy.ext.asyncio import AsyncSession

from aiogram import Bot
from aiogram.utils.web_app import safe_parse_webapp_init_data

from src.database.connection import get_db
from src.database.crud.users import get_role
from src.enums import UserRole
from src.config import settings
from src.api.errors import InvalidInitData, InitDataExpired, HostOnly

INIT_DATA_TTL = datetime.timedelta(hours=24)


async def get_telegram_id(x_telegram_init_data: str = Header()) -> int:
    try:
        web_app_data = safe_parse_webapp_init_data(token=settings.BOT_TOKEN, init_data=x_telegram_init_data)
    except ValueError:
        raise InvalidInitData()

    if web_app_data.user is None:
        raise InvalidInitData()

    if datetime.datetime.now(datetime.timezone.utc) - web_app_data.auth_date > INIT_DATA_TTL:
        raise InitDataExpired()
    
    return web_app_data.user.id

async def get_host_id(session: AsyncSession = Depends(get_db), telegram_id: int = Depends(get_telegram_id)) -> int:
    role = await get_role(session, telegram_id)
    if role != UserRole.HOST:
        raise HostOnly()
    return telegram_id

async def get_bot(request: Request):
    return request.app.state.bot