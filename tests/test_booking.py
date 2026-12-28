import datetime
from unittest.mock import MagicMock

from src.database.models import Slot
from src.enums import UserRole, SlotState
from src.utils import now_local
from tests.helpers import auth, make_user, make_slot, tomorrow

HOST_ID = 1
CLIENT_ID = 2
OTHER_CLIENT_ID = 3


def booking_url(slot_id: int) -> str:
    return f"/api/slots/{slot_id}/booking"


async def setup_host_and_client(session) -> None:
    await make_user(session, HOST_ID, UserRole.HOST)
    await make_user(session, CLIENT_ID)


async def test_book_slot(client, session):
    await setup_host_and_client(session)
    slot_id = await make_slot(session, HOST_ID, tomorrow())

    response = await client.post(booking_url(slot_id), json={"comment": "  Привіт  "}, headers=auth(CLIENT_ID))

    assert response.status_code == 204
    session.expire_all()
    slot = await session.get(Slot, slot_id)
    assert slot.state == SlotState.BOOKED
    assert slot.client_id == CLIENT_ID
    assert slot.comment == "Привіт"


async def test_book_unregistered(client, session):
    await make_user(session, HOST_ID, UserRole.HOST)
    slot_id = await make_slot(session, HOST_ID, tomorrow())

    response = await client.post(booking_url(slot_id), json={}, headers=auth(CLIENT_ID))

    assert response.status_code == 403


async def test_book_twice(client, session):
    await setup_host_and_client(session)
    await make_user(session, OTHER_CLIENT_ID)
    slot_id = await make_slot(session, HOST_ID, tomorrow())

    first = await client.post(booking_url(slot_id), json={}, headers=auth(CLIENT_ID))
    second = await client.post(booking_url(slot_id), json={}, headers=auth(OTHER_CLIENT_ID))

    assert first.status_code == 204
    assert second.status_code == 409


async def test_book_disabled(client, session):
    await setup_host_and_client(session)
    slot_id = await make_slot(session, HOST_ID, tomorrow(), state=SlotState.DISABLED)

    response = await client.post(booking_url(slot_id), json={}, headers=auth(CLIENT_ID))

    assert response.status_code == 409


async def test_host_cannot_book_own_slot(client, session):
    await setup_host_and_client(session)
    slot_id = await make_slot(session, HOST_ID, tomorrow())

    response = await client.post(booking_url(slot_id), json={}, headers=auth(HOST_ID))

    assert response.status_code == 403
    assert response.json()["detail"] == "Не можна забронювати свій слот"
    session.expire_all()
    slot = await session.get(Slot, slot_id)
    assert slot.state == SlotState.ACTIVE


async def test_book_past_slot(client, session):
    await setup_host_and_client(session)
    yesterday = now_local().date() - datetime.timedelta(days=1)
    slot_id = await make_slot(session, HOST_ID, yesterday)

    response = await client.post(booking_url(slot_id), json={}, headers=auth(CLIENT_ID))

    assert response.status_code == 409


async def test_book_missing_slot(client, session):
    await setup_host_and_client(session)

    response = await client.post(booking_url(999999), json={}, headers=auth(CLIENT_ID))

    assert response.status_code == 409


async def test_book_comment_too_long(client, session):
    await setup_host_and_client(session)
    slot_id = await make_slot(session, HOST_ID, tomorrow())

    response = await client.post(booking_url(slot_id), json={"comment": "x" * 501}, headers=auth(CLIENT_ID))

    assert response.status_code == 422


def sent_messages(fake_bot) -> dict[int, str]:
    return {call.args[0]: call.args[1] for call in fake_bot.send_message.await_args_list}


async def test_book_notifies_client_and_host(client, session, fake_bot):
    await make_user(session, HOST_ID, UserRole.HOST, full_name="Host Name")
    await make_user(session, CLIENT_ID, full_name="Client Name")
    slot_id = await make_slot(session, HOST_ID, tomorrow(), start="10:00", end="11:00")

    response = await client.post(booking_url(slot_id), json={"comment": "Привіт"}, headers=auth(CLIENT_ID))

    assert response.status_code == 204
    messages = sent_messages(fake_bot)
    assert set(messages) == {CLIENT_ID, HOST_ID}
    for text in messages.values():
        assert isinstance(text, str)
        assert tomorrow().strftime("%d.%m.%Y") in text
        assert "10:00" in text and "11:00" in text
    assert "Host Name" in messages[CLIENT_ID]
    assert "Client Name" in messages[HOST_ID]
    assert "+380000000000" in messages[HOST_ID]
    assert "Привіт" in messages[HOST_ID]


async def test_book_notification_escapes_html(client, session, fake_bot):
    await make_user(session, HOST_ID, UserRole.HOST, full_name="<b>Host</b>")
    await make_user(session, CLIENT_ID, full_name="A & B")
    slot_id = await make_slot(session, HOST_ID, tomorrow())

    await client.post(booking_url(slot_id), json={"comment": "<script>"}, headers=auth(CLIENT_ID))

    messages = sent_messages(fake_bot)
    assert "&lt;b&gt;Host&lt;/b&gt;" in messages[CLIENT_ID]
    assert "A &amp; B" in messages[HOST_ID]
    assert "&lt;script&gt;" in messages[HOST_ID]
    assert "<script>" not in messages[HOST_ID]


async def test_book_without_comment_has_no_comment_line(client, session, fake_bot):
    await setup_host_and_client(session)
    slot_id = await make_slot(session, HOST_ID, tomorrow())

    await client.post(booking_url(slot_id), json={}, headers=auth(CLIENT_ID))

    assert "Коментар" not in sent_messages(fake_bot)[HOST_ID]


async def test_failed_booking_sends_nothing(client, session, fake_bot):
    await setup_host_and_client(session)
    slot_id = await make_slot(session, HOST_ID, tomorrow(), state=SlotState.DISABLED)

    response = await client.post(booking_url(slot_id), json={}, headers=auth(CLIENT_ID))

    assert response.status_code == 409
    fake_bot.send_message.assert_not_awaited()


async def test_blocked_client_still_notifies_host(client, session, fake_bot):
    from aiogram.exceptions import TelegramForbiddenError

    await setup_host_and_client(session)
    slot_id = await make_slot(session, HOST_ID, tomorrow())

    async def send(chat_id, text, **kwargs):
        if chat_id == CLIENT_ID:
            raise TelegramForbiddenError(method=MagicMock(), message="bot was blocked by the user")

    fake_bot.send_message.side_effect = send

    response = await client.post(booking_url(slot_id), json={}, headers=auth(CLIENT_ID))

    assert response.status_code == 204
    assert {call.args[0] for call in fake_bot.send_message.await_args_list} == {CLIENT_ID, HOST_ID}
    session.expire_all()
    slot = await session.get(Slot, slot_id)
    assert slot.state == SlotState.BOOKED
