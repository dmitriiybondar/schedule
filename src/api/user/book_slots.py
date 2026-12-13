from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.schemas import BookingInfo
from src.api.errors import NotRegistered, SlotUnavailable
from src.api.dependencies import get_telegram_id
from src.database.connection import get_db
from src.database.crud.users import get_user
from src.database.crud.slots import book_slot

router = APIRouter(prefix="/slots", tags=["user"])

@router.post("/{slot_id}/booking", status_code=status.HTTP_204_NO_CONTENT)
async def create_booking(slot_id: int, data: BookingInfo, session: AsyncSession = Depends(get_db), user_id: int = Depends(get_telegram_id)) -> None:
    user = await get_user(session, user_id)
    if not user:
        raise NotRegistered()

    is_booked = await book_slot(session, slot_id, user_id, data.comment)
    if not is_booked:
        raise SlotUnavailable()

    await session.commit()
