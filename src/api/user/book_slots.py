import datetime

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.schemas import SlotPublicOut
from src.api.dependencies import get_telegram_id
from src.database.connection import get_db
from src.database.crud.slots import get_available_slots

router = APIRouter()

@router.get("/booking/{host_id}/{date}", response_model=list[SlotPublicOut])
async def get_slot_list(host_id: int, date: datetime.date, session: AsyncSession = Depends(get_db), _: int = Depends(get_telegram_id)):
    return await get_available_slots(session, host_id, date)
