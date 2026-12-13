import datetime

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.schemas import HostOut, SlotPublicOut
from src.api.dependencies import get_telegram_id
from src.database.crud.slots import get_available_slots
from src.database.crud.users import get_hosts
from src.database.connection import get_db

router = APIRouter(prefix="/hosts", tags=["user"])

@router.get("", response_model=list[HostOut])
async def show_users(session: AsyncSession = Depends(get_db), _: int = Depends(get_telegram_id)):
    return await get_hosts(session)


@router.get("/{host_id}/slots", response_model=list[SlotPublicOut])
async def get_slot_list(host_id: int, date: datetime.date, session: AsyncSession = Depends(get_db), _: int = Depends(get_telegram_id)):
    return await get_available_slots(session, host_id, date)