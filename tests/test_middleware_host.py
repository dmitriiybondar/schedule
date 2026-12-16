from unittest.mock import AsyncMock

from src.enums import RegActions, UserRole
from src.middlewares.host import HostCheckMiddleware
from src.states.user_states import SignUp
from tests.bot_fakes import answers, make_message, make_state
from tests.helpers import make_user

USER_ID = 1


async def run_middleware(session, user_id: int):
    handler = AsyncMock()
    message = make_message(user_id)
    state = make_state(user_id)
    await HostCheckMiddleware()(handler, message, {"session": session, "state": state})
    return handler, message, state


async def test_unregistered_starts_signup(session):
    handler, message, state = await run_middleware(session, USER_ID)

    handler.assert_not_awaited()
    assert await state.get_state() == SignUp.full_name
    assert (await state.get_data())["next_action"] == RegActions.SETUP_SCHEDULE


async def test_regular_user_blocked(session):
    await make_user(session, USER_ID)

    handler, message, _ = await run_middleware(session, USER_ID)

    handler.assert_not_awaited()
    assert "/become_host" in answers(message)[0]


async def test_host_passes(session):
    await make_user(session, USER_ID, UserRole.HOST)

    handler, message, _ = await run_middleware(session, USER_ID)

    handler.assert_awaited_once()
    assert answers(message) == []
