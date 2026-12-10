from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.schemas import HostOut
from src.api.dependencies import get_telegram_id
from src.database.crud.users import get_hosts
from src.database.connection import get_db

router = APIRouter()

@router.get("/", response_model=list[HostOut])
async def show_users(session: AsyncSession = Depends(get_db), _:int = Depends(get_telegram_id)):
    return await get_hosts(session)
