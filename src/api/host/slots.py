import datetime
from typing import Literal

from pydantic import BaseModel
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError

from src.api.dependencies import get_host_id
from src.api.schemas import CreateSlotInfo, SlotHostOut
from src.database.connection import get_db
from src.database.crud.slots import create_slot, delete_slot, change_state, get_host_slots, has_overlap
from src.enums import SlotState

router = APIRouter()

class StateChangeInfo(BaseModel):
    slot_id: int
    state: Literal[SlotState.ACTIVE, SlotState.DISABLED]


@router.post("/create")
async def create_slot_api(data: CreateSlotInfo, session: AsyncSession = Depends(get_db), host_id: int = Depends(get_host_id)):
    if await has_overlap(session, host_id, data.date, data.start_time, data.end_time):
        raise HTTPException(status_code=409, detail="Слот перетинається з існуючим")

    try:
        slot_id = await create_slot(session, host_id, data.date, data.start_time, data.end_time)
        await session.commit()
    except IntegrityError:
        await session.rollback()
        raise HTTPException(status_code=409, detail="Слот перетинається з існуючим")
    
    return {"ok": True, "slot_id": slot_id}


@router.delete("/delete/{slot_id}")
async def delete_slot_api(slot_id: int, session: AsyncSession = Depends(get_db), host_id: int = Depends(get_host_id)):
    is_deleted = await delete_slot(session, slot_id, host_id)

    if not is_deleted:
        raise HTTPException(status_code=404, detail="Слот не знайдено, він чужий або вже заброньований")

    await session.commit()
    return {"ok": True}


@router.post("/change-state")
async def change_state_api(data: StateChangeInfo, session: AsyncSession = Depends(get_db), host_id: int = Depends(get_host_id)):
    if not await change_state(session, data.slot_id, data.state, host_id):
        raise HTTPException(status_code=404, detail="Слот не знайдено, він чужий або вже заброньований")

    await session.commit()
    return {"ok": True}


@router.get("/admin-slot-list/{date}", response_model=list[SlotHostOut])
async def load_slots(date: datetime.date, session: AsyncSession = Depends(get_db), host_id: int = Depends(get_host_id)):
    return await get_host_slots(session, host_id, date)
