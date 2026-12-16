from sqlalchemy import func, select

from src.database.crud.users import create_user
from src.database.models import User
from src.enums import UserRole

USER_ID = 1


async def test_create_user_twice_is_ignored(session):
    first = await create_user(session, USER_ID, None, "First Name", "+380000000000", UserRole.USER)
    second = await create_user(session, USER_ID, None, "Second Name", "+380000000001", UserRole.HOST)
    await session.commit()

    second = await create_user(session, USER_ID, None, "Second Name", "+380000000001", UserRole.HOST)
    await session.commit()

    assert first is True
    assert second is False

    count = await session.scalar(select(func.count()).select_from(User))
    user = await session.get(User, USER_ID)
    assert count == 1
    assert user.full_name == "First Name"
    assert user.role == UserRole.USER