from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.schemas import BookingInfo
from src.api.dependencies import get_telegram_id
from src.database.connection import get_db
from src.database.crud.users import get_user
from src.database.crud.slots import book_slot

router = APIRouter(prefix="/slots", tags=["user"])

@router.post("/{slot_id}/booking")
async def create_booking(slot_id: int, data: BookingInfo, session: AsyncSession = Depends(get_db), user_id: int = Depends(get_telegram_id)):
    user = await get_user(session, user_id)
    if not user:
        raise HTTPException(status_code=403, detail="Спочатку зареєструйтесь у боті")

    is_booked = await book_slot(session, slot_id, user_id, data.comment)
    if not is_booked:
        raise HTTPException(status_code=409, detail="Слот вже зайнятий або не існує")

    await session.commit()
    return {"ok": True}