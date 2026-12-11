import datetime

from pydantic import BaseModel
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.schemas import SlotPublicOut
from src.api.dependencies import get_telegram_id
from src.database.connection import get_db
from src.database.crud.slots import get_available_slots, book_slot

router = APIRouter()

class BookingInfo(BaseModel):
    comment: str | None = None

@router.get("/booking/{host_id}/{date}", response_model=list[SlotPublicOut])
async def get_slot_list(host_id: int, date: datetime.date, session: AsyncSession = Depends(get_db), _: int = Depends(get_telegram_id)):
    return await get_available_slots(session, host_id, date)


@router.post("/booking/{slot_id}")
async def create_booking(slot_id: int, data: BookingInfo, session: AsyncSession = Depends(get_db), user_id = Depends(get_telegram_id)):
    is_booked =  await book_slot(session, slot_id, user_id, data.comment)

    if not is_booked:
        raise HTTPException(status_code=409, detail="Слот вже зайнятий або не існує")

    await session.commit()
    return {"status": "ok"}