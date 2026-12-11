from sqlalchemy import select, delete, update
from sqlalchemy.ext.asyncio import AsyncSession

from src.enums import UserRole, SlotState
from src.database.models import User, Slot

async def create_user(
        session: AsyncSession, 
        telegram_id: int, 
        username: str | None, 
        full_name: str, 
        phone_number: str,  
        role: UserRole = UserRole.USER, 
        avatar: str | None = None
    ):

    new_user = User(
        telegram_id = telegram_id,
        username = username,
        full_name = full_name,
        phone_number = phone_number,
        role = role,
        avatar = avatar
    )
    session.add(new_user)
    await session.commit()


async def delete_user(session: AsyncSession, telegram_id: int):
    slot_update = (
        update(Slot)
        .where(Slot.client_id == telegram_id, Slot.state == SlotState.BOOKED)
        .values(state=SlotState.ACTIVE, client_id=None)
    )
    stmt = delete(User).where(User.telegram_id == telegram_id)

    await session.execute(slot_update)
    await session.execute(stmt)
    await session.commit()


async def get_user(session: AsyncSession, telegram_id: int) -> User | None:
    stmt = select(User).where(User.telegram_id == telegram_id)
    result = await session.execute(stmt)
    return result.scalar_one_or_none()


async def get_hosts(session: AsyncSession) -> list[User]:
    stmt = select(User).where(User.role == UserRole.HOST).order_by(User.full_name)
    result = await session.execute(stmt)
    return list(result.scalars().all())


async def get_role(session: AsyncSession, telegram_id: int) -> UserRole | None:
    stmt = select(User.role).where(User.telegram_id == telegram_id)
    result = await session.execute(stmt)
    return result.scalar_one_or_none()


async def update_full_name(session: AsyncSession, telegram_id: int, full_name: str):
    stmt = update(User).where(User.telegram_id == telegram_id).values(full_name=full_name)
    await session.execute(stmt)
    await session.commit()
    

async def set_role(session: AsyncSession, telegram_id: int, role: UserRole):
    stmt = update(User).where(User.telegram_id == telegram_id).values(role=role)
    await session.execute(stmt)
    await session.commit()
