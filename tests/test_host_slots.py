import datetime

import pytest

from src.enums import UserRole, SlotState
from tests.helpers import auth, make_user, make_slot, tomorrow

HOST_ID = 1
OTHER_HOST_ID = 2
CLIENT_ID = 3
URL = "/api/host/slots"


@pytest.fixture
async def host(session):
    await make_user(session, HOST_ID, UserRole.HOST)


def slot_body(date: datetime.date, start: str = "10:00", end: str = "11:00") -> dict:
    return {"date": date.isoformat(), "start_time": start, "end_time": end}


# ---------- створення ----------

async def test_create_slot(client, host):
    response = await client.post(URL, json=slot_body(tomorrow()), headers=auth(HOST_ID))

    assert response.status_code == 201
    assert isinstance(response.json()["slot_id"], int)


async def test_create_overlap(client, host):
    await client.post(URL, json=slot_body(tomorrow(), "10:00", "11:00"), headers=auth(HOST_ID))
    response = await client.post(URL, json=slot_body(tomorrow(), "10:30", "11:30"), headers=auth(HOST_ID))

    assert response.status_code == 409


async def test_create_adjacent_allowed(client, host):
    first = await client.post(URL, json=slot_body(tomorrow(), "10:00", "11:00"), headers=auth(HOST_ID))
    second = await client.post(URL, json=slot_body(tomorrow(), "11:00", "12:00"), headers=auth(HOST_ID))

    assert first.status_code == 201
    assert second.status_code == 201


@pytest.mark.parametrize("date, start, end", [
    (tomorrow(), "11:00", "10:00"),
    (tomorrow() - datetime.timedelta(days=2), "10:00", "11:00"),
    (tomorrow() + datetime.timedelta(days=14), "10:00", "11:00"),
])
async def test_create_invalid(client, host, date, start, end):
    response = await client.post(URL, json=slot_body(date, start, end), headers=auth(HOST_ID))

    assert response.status_code == 422


# Формат помилок, який розбирає errorMessage() у frontend/js/api.js
async def test_error_format_for_frontend(client, host):
    invalid = await client.post(URL, json=slot_body(tomorrow(), "11:00", "10:00"), headers=auth(HOST_ID))
    await client.post(URL, json=slot_body(tomorrow(), "12:00", "13:00"), headers=auth(HOST_ID))
    overlap = await client.post(URL, json=slot_body(tomorrow(), "12:30", "13:30"), headers=auth(HOST_ID))

    assert invalid.json()["detail"][0]["msg"] == "Value error, Кінець слоту має бути пізніше за початок"
    assert overlap.json()["detail"] == "Слот перетинається з існуючим"


# ---------- список ----------

async def test_list_sorted(client, session, host):
    await make_slot(session, HOST_ID, tomorrow(), "12:00", "13:00")
    await make_slot(session, HOST_ID, tomorrow(), "10:00", "11:00")

    response = await client.get(URL, params={"date": tomorrow().isoformat()}, headers=auth(HOST_ID))

    assert response.status_code == 200
    assert [s["start_time"] for s in response.json()] == ["10:00", "12:00"]


# ---------- видалення ----------

async def test_delete_slot(client, session, host):
    slot_id = await make_slot(session, HOST_ID, tomorrow())

    first = await client.delete(f"{URL}/{slot_id}", headers=auth(HOST_ID))
    second = await client.delete(f"{URL}/{slot_id}", headers=auth(HOST_ID))

    assert first.status_code == 204
    assert second.status_code == 404


async def test_delete_foreign_slot(client, session, host):
    await make_user(session, OTHER_HOST_ID, UserRole.HOST)
    slot_id = await make_slot(session, HOST_ID, tomorrow())

    response = await client.delete(f"{URL}/{slot_id}", headers=auth(OTHER_HOST_ID))

    assert response.status_code == 404


async def test_delete_booked_slot(client, session, host):
    await make_user(session, CLIENT_ID)
    slot_id = await make_slot(session, HOST_ID, tomorrow(), state=SlotState.BOOKED, client_id=CLIENT_ID)

    response = await client.delete(f"{URL}/{slot_id}", headers=auth(HOST_ID))

    assert response.status_code == 409
    assert response.json()["detail"] == "Слот уже заброньований, його не можна змінити"


# ---------- зміна стану ----------

async def test_disable_slot(client, session, host):
    slot_id = await make_slot(session, HOST_ID, tomorrow())

    response = await client.patch(f"{URL}/{slot_id}", json={"state": "disabled"}, headers=auth(HOST_ID))
    slots = await client.get(URL, params={"date": tomorrow().isoformat()}, headers=auth(HOST_ID))

    assert response.status_code == 204
    assert slots.json()[0]["state"] == "disabled"


async def test_set_booked_state_forbidden(client, session, host):
    slot_id = await make_slot(session, HOST_ID, tomorrow())

    response = await client.patch(f"{URL}/{slot_id}", json={"state": "booked"}, headers=auth(HOST_ID))

    assert response.status_code == 422


async def test_change_state_of_booked_slot(client, session, host):
    await make_user(session, CLIENT_ID)
    slot_id = await make_slot(session, HOST_ID, tomorrow(), state=SlotState.BOOKED, client_id=CLIENT_ID)

    response = await client.patch(f"{URL}/{slot_id}", json={"state": "disabled"}, headers=auth(HOST_ID))

    assert response.status_code == 409


async def test_delete_foreign_booked_slot(client, session, host):
    await make_user(session, OTHER_HOST_ID, UserRole.HOST)
    await make_user(session, CLIENT_ID)
    slot_id = await make_slot(session, HOST_ID, tomorrow(), state=SlotState.BOOKED, client_id=CLIENT_ID)

    response = await client.delete(f"{URL}/{slot_id}", headers=auth(OTHER_HOST_ID))

    assert response.status_code == 404
    