import datetime

from sqlalchemy import select, delete, update
from sqlalchemy.ext.asyncio import AsyncSession

from src.database.models import Slot, SlotState


async def has_overlap(session: AsyncSession, host_id: int, date: datetime.date, start_time: datetime.time, end_time: datetime.time) -> bool:
    stmt = (
        select(Slot.id)
        .where(
            Slot.host_id == host_id, 
            Slot.date == date, 
            Slot.start_time < end_time, 
            Slot.end_time > start_time)
        .limit(1)
    )
    result = await session.execute(stmt)
    return result.first() is not None


async def create_slot(session: AsyncSession, host_id: int, date: datetime.date, start_time: datetime.time, end_time: datetime.time) -> int:
    new_slot = Slot(
        host_id = host_id,
        date = date,
        start_time = start_time,
        end_time = end_time,
    )
    session.add(new_slot)

    await session.commit()
    await session.refresh(new_slot)
    return new_slot.id


async def delete_slot(session: AsyncSession, slot_id: int, host_id: int) -> bool:
    stmt = delete(Slot).where(Slot.id == slot_id, Slot.host_id == host_id)
    result = await session.execute(stmt)

    await session.commit()
    return result.rowcount > 0


async def get_host_slots(session: AsyncSession, host_id: int, date: datetime.date) -> list[Slot]:
    stmt = (
        select(Slot)
        .where(Slot.host_id == host_id, Slot.date == date)
        .order_by(Slot.start_time)
    )
    result = await session.execute(stmt)
    return list(result.scalars().all())

async def get_available_slots(session:AsyncSession, host_id: int, date: datetime.date) -> list[Slot]:
    stmt = (
        select(Slot)
        .where(Slot.host_id == host_id, Slot.date == date, Slot.state == SlotState.ACTIVE)
        .order_by(Slot.start_time)
    )
    result = await session.execute(stmt)
    return list(result.scalars().all())

async def change_state(session: AsyncSession, slot_id: int, new_state: SlotState, host_id: int) -> bool:
    stmt = (
        update(Slot)
        .where(Slot.id == slot_id, Slot.host_id == host_id, Slot.state != SlotState.BOOKED)
        .values(state = new_state)
    )
    result = await session.execute(stmt)
    await session.commit()
    return result.rowcount > 0


async def book_slot(session: AsyncSession, slot_id: int, user_id: int) -> bool:
    stmt = (
        update(Slot)
        .where(Slot.id == slot_id, Slot.state == SlotState.ACTIVE)
        .values(state = SlotState.BOOKED, client_id = user_id)
    )
    result = await session.execute(stmt)
    await session.commit()
    return result.rowcount > 0
