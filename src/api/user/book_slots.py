from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.dependencies import get_telegram_id
from src.database.connection import get_db
from src.database.crud.slots import get_slots

router = APIRouter()

@router.get("/booking/{host_id}/{date}")
async def get_slot_list(host_id: int, date: str, session: AsyncSession = Depends(get_db), _: int = Depends(get_telegram_id)):
    return await get_slots(session, host_id, date)
