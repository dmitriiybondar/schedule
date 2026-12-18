from aiogram.types import ReplyKeyboardRemove

from src.enums import RegActions
from src.handlers.commands import cancel_cmd
from src.handlers.schedule import open_schedule
from src.states.user_states import SignUp
from tests.bot_fakes import answers, make_message, make_state
from tests.helpers import make_user

USER_ID = 1


async def test_book_time_registered_gets_button(session):
    await make_user(session, USER_ID)
    message = make_message(USER_ID)

    await open_schedule(message, make_state(USER_ID), session)

    assert answers(message) == ["Забронювати час"]
    assert message.answer.await_args.kwargs["reply_markup"] is not None


async def test_book_time_unregistered_starts_signup(session):
    state = make_state(USER_ID)
    message = make_message(USER_ID)

    await open_schedule(message, state, session)

    assert await state.get_state() == SignUp.full_name
    assert (await state.get_data())["next_action"] == RegActions.OPEN_SCHEDULE


async def test_cancel_clears_state():
    state = make_state(USER_ID)
    await state.set_state(SignUp.phone_number)
    await state.update_data(full_name="Test User")
    message = make_message(USER_ID)

    await cancel_cmd(message, state)

    assert await state.get_state() is None
    assert await state.get_data() == {}
    assert answers(message) == ["Дія скасована"]


async def test_cancel_removes_reply_keyboard():
    message = make_message(USER_ID)

    await cancel_cmd(message, make_state(USER_ID))

    assert isinstance(message.answer.await_args.kwargs["reply_markup"], ReplyKeyboardRemove)
