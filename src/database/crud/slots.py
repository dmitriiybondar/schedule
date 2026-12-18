import datetime

from sqlalchemy import select, delete, update, and_, or_, func
from sqlalchemy.ext.asyncio import AsyncSession

from src.utils import now_local
from src.enums import SlotState
from src.database.models import Slot

def _is_upcoming():
    now =  now_local()
    today = now.date() 
    current_time = now.time()

    return or_(
        Slot.date > today,
        and_(Slot.date == today, Slot.start_time > current_time),
    )

async def has_overlap(session: AsyncSession, host_id: int, date: datetime.date, start_time: datetime.time, end_time: datetime.time) -> bool:
    stmt = (
        select(Slot.id)
        .where(
            Slot.host_id == host_id, 
            Slot.date == date, 
            Slot.start_time < end_time, 
            Slot.end_time > start_time
        )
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

    await session.flush()
    return new_slot.id


async def get_host_slot(session: AsyncSession, slot_id: int, host_id: int) -> Slot | None:
    stmt = select(Slot).where(Slot.id == slot_id, Slot.host_id == host_id)
    return await session.scalar(stmt)


async def delete_slot(session: AsyncSession, slot_id: int, host_id: int) -> bool:
    stmt = delete(Slot).where(
        Slot.id == slot_id, 
        Slot.host_id == host_id,
        Slot.state != SlotState.BOOKED
    )
    result = await session.execute(stmt)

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
        .where(
            Slot.host_id == host_id, 
            Slot.date == date, 
            Slot.state == SlotState.ACTIVE,
            _is_upcoming()
        )
        .order_by(Slot.start_time)
    )
    result = await session.execute(stmt)
    return list(result.scalars().all())


async def count_upcoming_booked(session: AsyncSession, host_id: int) -> int:
    stmt = select(func.count()).select_from(Slot).where(
        Slot.host_id == host_id, 
        Slot.state == SlotState.BOOKED,
        _is_upcoming()
    )
    return await session.scalar(stmt)


async def change_state(session: AsyncSession, slot_id: int, new_state: SlotState, host_id: int) -> bool:
    stmt = (
        update(Slot)
        .where(Slot.id == slot_id, Slot.host_id == host_id, Slot.state != SlotState.BOOKED)
        .values(state = new_state)
    )
    result = await session.execute(stmt)
    return result.rowcount > 0


async def book_slot(session: AsyncSession, slot_id: int, user_id: int, comment: str | None = None) -> bool:
    stmt = (
        update(Slot)
        .where(
            Slot.id == slot_id, 
            Slot.state == SlotState.ACTIVE,
            Slot.host_id != user_id,
            _is_upcoming()
        )
        .values(
            state = SlotState.BOOKED, 
            client_id = user_id,
            comment = comment
        )
    )
    result = await session.execute(stmt)
    return result.rowcount > 0
