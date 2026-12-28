from aiogram import Bot
from fastapi import APIRouter, BackgroundTasks, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.schemas import BookingInfo
from src.api.errors import NotRegistered, SlotUnavailable, OwnSlot
from src.api.dependencies import get_telegram_id, get_bot
from src.database.connection import get_db
from src.database.crud.users import get_user, get_host_by_slot
from src.database.crud.slots import book_slot
from src.services.notifications import notify_booking

router = APIRouter(prefix="/slots", tags=["user"])

@router.post("/{slot_id}/booking", status_code=status.HTTP_204_NO_CONTENT)
async def create_booking(
        slot_id: int, 
        data: BookingInfo, 
        background_tasts: BackgroundTasks,
        session: AsyncSession = Depends(get_db), 
        user_id: int = Depends(get_telegram_id),
        bot: Bot = Depends(get_bot)
    ) -> None:

    user = await get_user(session, user_id)
    host_id = await get_host_by_slot(session, slot_id)

    if not user:
        raise NotRegistered()
    if host_id == user_id:
        raise OwnSlot()

    slot = await book_slot(session, slot_id, user_id, data.comment)

    if not slot:
        raise SlotUnavailable()

    host = await get_user(session, slot.host_id)
    
    await session.commit()

    if host:
        background_tasts.add_task(notify_booking, bot, slot, user, host)