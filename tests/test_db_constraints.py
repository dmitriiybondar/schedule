import datetime
import pytest

from sqlalchemy import delete, select
from sqlalchemy.exc import IntegrityError, DBAPIError

from src.constants import FULL_NAME_MAX_LENGTH
from src.database.crud.users import delete_user
from src.database.crud.slots import count_upcoming_booked
from src.database.models import Slot, User
from src.enums import UserRole, SlotState
from tests.helpers import make_user, make_slot, tomorrow

HOST_ID = 1
OTHER_HOST_ID = 2
CLIENT_ID = 3


async def test_overlap_rejected(session):
    await make_user(session, HOST_ID, UserRole.HOST)
    await make_slot(session, HOST_ID, tomorrow(), "10:00", "11:00")

    with pytest.raises(IntegrityError):
        await make_slot(session, HOST_ID, tomorrow(), "10:30", "11:30")
    await session.rollback()


async def test_same_time_different_hosts(session):
    await make_user(session, HOST_ID, UserRole.HOST)
    await make_user(session, OTHER_HOST_ID, UserRole.HOST)

    await make_slot(session, HOST_ID, tomorrow(), "10:00", "11:00")
    await make_slot(session, OTHER_HOST_ID, tomorrow(), "10:00", "11:00")


async def test_time_order(session):
    await make_user(session, HOST_ID, UserRole.HOST)

    with pytest.raises(IntegrityError):
        await make_slot(session, HOST_ID, tomorrow(), "11:00", "10:00")
    await session.rollback()


async def test_booked_without_client(session):
    await make_user(session, HOST_ID, UserRole.HOST)

    with pytest.raises(IntegrityError):
        await make_slot(session, HOST_ID, tomorrow(), state=SlotState.BOOKED)
    await session.rollback()


async def test_client_without_booked(session):
    await make_user(session, HOST_ID, UserRole.HOST)
    await make_user(session, CLIENT_ID)

    with pytest.raises(IntegrityError):
        await make_slot(session, HOST_ID, tomorrow(), client_id=CLIENT_ID)
    await session.rollback()


async def test_host_delete_cascades_slots(session):
    await make_user(session, HOST_ID, UserRole.HOST)
    await make_slot(session, HOST_ID, tomorrow())

    await session.execute(delete(User).where(User.telegram_id == HOST_ID))
    await session.commit()

    slots = await session.scalars(select(Slot))
    assert slots.all() == []


async def test_raw_client_delete_breaks_booked_slot(session):
    await make_user(session, HOST_ID, UserRole.HOST)
    await make_user(session, CLIENT_ID)
    await make_slot(session, HOST_ID, tomorrow(), state=SlotState.BOOKED, client_id=CLIENT_ID)

    with pytest.raises(IntegrityError):
        await session.execute(delete(User).where(User.telegram_id == CLIENT_ID))
        await session.commit()
    await session.rollback()


async def test_delete_user_frees_slot(session):
    await make_user(session, HOST_ID, UserRole.HOST)
    await make_user(session, CLIENT_ID)
    slot_id = await make_slot(session, HOST_ID, tomorrow(), state=SlotState.BOOKED, client_id=CLIENT_ID)

    await delete_user(session, CLIENT_ID)
    await session.commit()

    session.expire_all()
    slot = await session.get(Slot, slot_id)
    assert slot.state == SlotState.ACTIVE
    assert slot.client_id is None
    assert slot.comment is None


async def test_full_name_too_long(session):
    with pytest.raises(DBAPIError):
        await make_user(session, CLIENT_ID, full_name="x" * (FULL_NAME_MAX_LENGTH + 1))
    await session.rollback()


async def test_count_upcoming_booked(session):
    await make_user(session, HOST_ID, UserRole.HOST)
    await make_user(session, CLIENT_ID)

    await make_slot(session, HOST_ID, tomorrow(), "10:00", "11:00", SlotState.BOOKED, CLIENT_ID)
    await make_slot(session, HOST_ID, tomorrow(), "12:00", "13:00", SlotState.BOOKED, CLIENT_ID)
    await make_slot(session, HOST_ID, tomorrow(), "14:00", "15:00")
    await make_slot(session, HOST_ID, tomorrow() - datetime.timedelta(days=2), "10:00", "11:00", SlotState.BOOKED, CLIENT_ID)

    assert await count_upcoming_booked(session, HOST_ID) == 2