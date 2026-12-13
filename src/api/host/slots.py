import datetime

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError

from src.api.dependencies import get_host_id
from src.api.schemas import CreateSlotInfo, SlotHostOut, StateChangeInfo, SlotCreatedOut
from src.api.errors import SlotOverlap, SlotNotEditable
from src.database.connection import get_db
from src.database.crud.slots import create_slot, delete_slot, change_state, get_host_slots, has_overlap

router = APIRouter(prefix="/host/slots", tags=["host"])

@router.post("", response_model=SlotCreatedOut, status_code=status.HTTP_201_CREATED)
async def create_slot_api(data: CreateSlotInfo, session: AsyncSession = Depends(get_db), host_id: int = Depends(get_host_id)):
    if await has_overlap(session, host_id, data.date, data.start_time, data.end_time):
        raise SlotOverlap()

    try:
        slot_id = await create_slot(session, host_id, data.date, data.start_time, data.end_time)
        await session.commit()
    except IntegrityError:
        await session.rollback()
        raise SlotOverlap()
    
    return SlotCreatedOut(slot_id=slot_id)


@router.get("", response_model=list[SlotHostOut])
async def load_slots(date: datetime.date, session: AsyncSession = Depends(get_db), host_id: int = Depends(get_host_id)):
    return await get_host_slots(session, host_id, date)


@router.delete("/{slot_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_slot_api(slot_id: int, session: AsyncSession = Depends(get_db), host_id: int = Depends(get_host_id)) -> None:
    is_deleted = await delete_slot(session, slot_id, host_id)

    if not is_deleted:
        raise SlotNotEditable()

    await session.commit()


@router.patch("/{slot_id}", status_code=status.HTTP_204_NO_CONTENT)
async def change_state_api(slot_id: int, data: StateChangeInfo, session: AsyncSession = Depends(get_db), host_id: int = Depends(get_host_id)) -> None:
    if not await change_state(session, slot_id, data.state, host_id):
        raise SlotNotEditable()

    await session.commit()
