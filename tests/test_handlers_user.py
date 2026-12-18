from src.enums import RegActions, SlotState, UserRole
from src.handlers.profile import (
    become_host,
    change_name,
    delete_cancel,
    delete_confirm,
    delete_user_cmd,
    new_full_name,
)
from src.handlers.registration import contact_success, full_name
from src.services.registration import sign_up
from src.states.user_states import ChangeName, SignUp
from tests.bot_fakes import answers, fetch_user, make_callback, make_contact, make_message, make_state
from tests.helpers import make_slot, make_user, tomorrow

USER_ID = 1
OTHER_ID = 2


async def start_phone_step(user_id: int, next_action: RegActions | None = None):
    state = make_state(user_id)
    await state.update_data(
        telegram_id=user_id,
        username="tester",
        full_name="Test User",
        next_action=next_action,
    )
    await state.set_state(SignUp.phone_number)
    return state


# --- full_name ---

async def test_full_name_too_short_keeps_state():
    state = make_state(USER_ID)
    await state.set_state(SignUp.full_name)
    message = make_message(USER_ID, text="a")

    await full_name(message, state)

    assert answers(message) == ["Ім'я занадто коротке"]
    assert await state.get_state() == SignUp.full_name


async def test_full_name_valid_moves_to_phone():
    state = make_state(USER_ID)
    await state.set_state(SignUp.full_name)
    message = make_message(USER_ID, text="  Іван   Петренко ")

    await full_name(message, state)

    assert await state.get_state() == SignUp.phone_number
    assert (await state.get_data())["full_name"] == "Іван Петренко"


# --- contact_success ---

async def test_contact_of_other_person_rejected(session):
    state = await start_phone_step(USER_ID)
    message = make_message(USER_ID, contact=make_contact(OTHER_ID))

    await contact_success(message, state, session)

    assert await fetch_user(session, USER_ID) is None
    assert await state.get_state() == SignUp.phone_number


async def test_contact_without_telegram_account_rejected(session):
    state = await start_phone_step(USER_ID)
    message = make_message(USER_ID, contact=make_contact(None))

    await contact_success(message, state, session)

    assert await fetch_user(session, USER_ID) is None


async def test_contact_invalid_phone_rejected(session):
    state = await start_phone_step(USER_ID)
    message = make_message(USER_ID, contact=make_contact(USER_ID, phone_number="123"))

    await contact_success(message, state, session)

    assert answers(message) == ["Некоректний номер телефону"]
    assert await fetch_user(session, USER_ID) is None
    assert await state.get_state() == SignUp.phone_number


async def test_contact_creates_user(session):
    state = await start_phone_step(USER_ID, RegActions.OPEN_SCHEDULE)
    message = make_message(USER_ID, contact=make_contact(USER_ID, "+38 050 123 45 67"))

    await contact_success(message, state, session)

    user = await fetch_user(session, USER_ID)
    assert user.full_name == "Test User"
    assert user.phone_number == "+380501234567"
    assert user.role == UserRole.USER
    assert await state.get_state() is None
    assert answers(message) == ["Реєстрація успішно завершена", "Забронювати час"]


async def test_contact_with_host_action_creates_host(session):
    state = await start_phone_step(USER_ID, RegActions.BECOME_HOST)
    message = make_message(USER_ID, contact=make_contact(USER_ID))

    await contact_success(message, state, session)

    assert (await fetch_user(session, USER_ID)).role == UserRole.HOST


async def test_contact_when_already_registered(session):
    await make_user(session, USER_ID, full_name="Old Name")
    state = await start_phone_step(USER_ID, RegActions.BECOME_HOST)
    message = make_message(USER_ID, contact=make_contact(USER_ID))

    await contact_success(message, state, session)

    user = await fetch_user(session, USER_ID)
    assert user.full_name == "Old Name"
    assert user.role == UserRole.USER
    assert answers(message) == ["Ви вже зареєстровані"]
    assert await state.get_state() is None


# --- change_name ---

async def test_change_name_unregistered_starts_signup(session):
    state = make_state(USER_ID)
    message = make_message(USER_ID)

    await change_name(message, state, session)

    assert await state.get_state() == SignUp.full_name
    assert answers(message)[0] == "Спочатку вам необхідно пройти реєстрацію"


async def test_change_name_registered_asks_new_name(session):
    await make_user(session, USER_ID)
    state = make_state(USER_ID)
    message = make_message(USER_ID)

    await change_name(message, state, session)

    assert await state.get_state() == ChangeName.full_name


async def test_new_full_name_saved(session):
    await make_user(session, USER_ID, full_name="Old Name")
    state = make_state(USER_ID)
    await state.update_data(telegram_id=USER_ID)
    await state.set_state(ChangeName.full_name)
    message = make_message(USER_ID, text="New Name")

    await new_full_name(message, state, session)

    assert (await fetch_user(session, USER_ID)).full_name == "New Name"
    assert await state.get_state() is None


async def test_new_full_name_invalid_keeps_state(session):
    await make_user(session, USER_ID, full_name="Old Name")
    state = make_state(USER_ID)
    await state.update_data(telegram_id=USER_ID)
    await state.set_state(ChangeName.full_name)
    message = make_message(USER_ID, text="a")

    await new_full_name(message, state, session)

    assert (await fetch_user(session, USER_ID)).full_name == "Old Name"
    assert await state.get_state() == ChangeName.full_name


# --- become_host ---

async def test_become_host_unregistered_starts_signup(session):
    state = make_state(USER_ID)
    message = make_message(USER_ID)

    await become_host(message, session, state)

    assert await state.get_state() == SignUp.full_name
    assert (await state.get_data())["next_action"] == RegActions.BECOME_HOST


async def test_become_host_changes_role(session):
    await make_user(session, USER_ID)
    message = make_message(USER_ID)

    await become_host(message, session, make_state(USER_ID))

    assert (await fetch_user(session, USER_ID)).role == UserRole.HOST


async def test_become_host_already_host(session):
    await make_user(session, USER_ID, UserRole.HOST)
    message = make_message(USER_ID)

    await become_host(message, session, make_state(USER_ID))

    assert answers(message) == ["Ви вже і так адмін"]


# --- delete ---

async def test_delete_unregistered(session):
    message = make_message(USER_ID)

    await delete_user_cmd(message, session)

    assert answers(message) == ["Ви ще не зареєстровані"]


async def test_delete_user_asks_confirmation(session):
    await make_user(session, USER_ID)
    message = make_message(USER_ID)

    await delete_user_cmd(message, session)

    assert answers(message) == ["Ви впевнені, що хочете видалити акаунт?"]
    assert message.answer.await_args.kwargs["reply_markup"] is not None


async def test_delete_host_warns_about_booked_slots(session):
    await make_user(session, USER_ID, UserRole.HOST)
    await make_user(session, OTHER_ID)
    await make_slot(session, USER_ID, tomorrow(), "10:00", "11:00", SlotState.BOOKED, OTHER_ID)
    await make_slot(session, USER_ID, tomorrow(), "12:00", "13:00")
    message = make_message(USER_ID)

    await delete_user_cmd(message, session)

    assert "У вас 1 заброньованих записів" in answers(message)[0]


async def test_delete_host_without_bookings_no_warning(session):
    await make_user(session, USER_ID, UserRole.HOST)
    await make_slot(session, USER_ID, tomorrow())
    message = make_message(USER_ID)

    await delete_user_cmd(message, session)

    assert answers(message) == ["Ви впевнені, що хочете видалити акаунт?"]


async def test_delete_confirm_removes_user(session):
    await make_user(session, USER_ID)
    callback = make_callback(USER_ID, "delete:yes")

    await delete_confirm(callback, session)

    assert await fetch_user(session, USER_ID) is None
    callback.message.edit_text.assert_awaited_once_with("Акаунт успішно видалено")
    callback.answer.assert_awaited_once()


async def test_delete_confirm_already_deleted(session):
    callback = make_callback(USER_ID, "delete:yes")

    await delete_confirm(callback, session)

    callback.message.edit_text.assert_awaited_once_with("Акаунт вже видалено")
    callback.answer.assert_awaited_once()


async def test_delete_cancel_keeps_user(session):
    await make_user(session, USER_ID)
    callback = make_callback(USER_ID, "delete:no")

    await delete_cancel(callback)

    assert await fetch_user(session, USER_ID) is not None
    callback.message.edit_text.assert_awaited_once_with("Видалення скасовано")
    callback.answer.assert_awaited_once()


# --- sign_up ---

async def test_sign_up_does_not_download_avatar():
    state = make_state(USER_ID)
    message = make_message(USER_ID)

    await sign_up(message, state)

    message.bot.get_user_profile_photos.assert_not_awaited()
    assert "avatar" not in await state.get_data()
    assert await state.get_state() == SignUp.full_name
