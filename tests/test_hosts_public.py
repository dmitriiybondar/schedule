import datetime

from src.enums import UserRole, SlotState
from src.utils import now_local
from tests.helpers import auth, make_user, make_slot, tomorrow

HOST_ID = 1
CLIENT_ID = 2
USER_ID = 3


async def test_hosts_only_hosts_sorted(client, session):
    await make_user(session, 1, UserRole.HOST, full_name="Яна")
    await make_user(session, 2, UserRole.HOST, full_name="Андрій")
    await make_user(session, 3, UserRole.USER, full_name="Борис")

    response = await client.get("/api/hosts", headers=auth(3))

    assert response.status_code == 200
    assert [h["full_name"] for h in response.json()] == ["Андрій", "Яна"]


async def test_public_slots_only_active(client, session):
    await make_user(session, HOST_ID, UserRole.HOST)
    await make_user(session, CLIENT_ID)
    await make_slot(session, HOST_ID, tomorrow(), "10:00", "11:00")
    await make_slot(session, HOST_ID, tomorrow(), "11:00", "12:00", state=SlotState.DISABLED)
    await make_slot(session, HOST_ID, tomorrow(), "12:00", "13:00", state=SlotState.BOOKED, client_id=CLIENT_ID)

    response = await client.get(
        f"/api/hosts/{HOST_ID}/slots",
        params={"date": tomorrow().isoformat()},
        headers=auth(USER_ID),
    )

    assert response.status_code == 200
    assert [s["start_time"] for s in response.json()] == ["10:00"]


async def test_public_slots_hide_past(client, session):
    await make_user(session, HOST_ID, UserRole.HOST)
    yesterday = now_local().date() - datetime.timedelta(days=1)
    await make_slot(session, HOST_ID, yesterday)

    response = await client.get(
        f"/api/hosts/{HOST_ID}/slots",
        params={"date": yesterday.isoformat()},
        headers=auth(USER_ID),
    )

    assert response.status_code == 200
    assert response.json() == []


async def test_public_slots_hide_private_fields(client, session):
    await make_user(session, HOST_ID, UserRole.HOST)
    await make_slot(session, HOST_ID, tomorrow())

    response = await client.get(
        f"/api/hosts/{HOST_ID}/slots",
        params={"date": tomorrow().isoformat()},
        headers=auth(USER_ID),
    )

    slot = response.json()[0]
    assert "client_id" not in slot
    assert "comment" not in slot
