from sqlalchemy import select, delete, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.dialects.postgresql import insert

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
    ) -> bool:
    stmt = (
        insert(User).values(
            telegram_id = telegram_id,
            username = username,
            full_name = full_name,
            phone_number = phone_number,
            role = role,
            avatar = avatar
        )
        .on_conflict_do_nothing(index_elements=[User.telegram_id])
        .returning(User.telegram_id)
    )

    result = await session.execute(stmt)
    return result.scalar_one_or_none() is not None


async def delete_user(session: AsyncSession, telegram_id: int) -> bool:
    slot_update = (
        update(Slot)
        .where(Slot.client_id == telegram_id, Slot.state == SlotState.BOOKED)
        .values(
            state=SlotState.ACTIVE, 
            client_id=None,
            comment=None
        )
    )
    stmt = delete(User).where(User.telegram_id == telegram_id)

    await session.execute(slot_update)
    result = await session.execute(stmt)
    return result.rowcount > 0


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


async def update_full_name(session: AsyncSession, telegram_id: int, full_name: str) -> None:
    stmt = update(User).where(User.telegram_id == telegram_id).values(full_name=full_name)
    await session.execute(stmt)


async def update_avatar(session: AsyncSession, telegram_id: int, avatar: str | None) -> None:
    stmt = update(User).where(User.telegram_id == telegram_id).values(avatar=avatar)
    await session.execute(stmt)


async def set_role(session: AsyncSession, telegram_id: int, role: UserRole) -> None:
    stmt = update(User).where(User.telegram_id == telegram_id).values(role=role)
    await session.execute(stmt)


async def get_host_by_slot(session: AsyncSession, slot_id: int) -> int | None:
    stmt = select(Slot.host_id).where(Slot.id == slot_id)
    result = await session.execute(stmt)
    return result.scalar_one_or_none()