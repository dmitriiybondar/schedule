import time 

from tests.helpers import auth, make_user, make_init_data
from src.enums import UserRole

async def test_no_header(client):
    response = await client.get("/api/hosts")
    assert response.status_code == 422


async def test_bad_signature(client):
    headers = {"X-Telegram-Init-Data": make_init_data(1, bot_token="123:fake")}
    response = await client.get("/api/hosts", headers=headers)
    assert response.status_code == 401


async def test_expired(client):
    old = int(time.time()) - 25 * 3600
    response = await client.get("/api/hosts", headers=auth(1, auth_date=old))
    assert response.status_code == 401


async def test_valid(client):
    response = await client.get("/api/hosts", headers=auth(1))
    assert response.status_code == 200


async def test_user_cannot_user_host_api(client, session):
    await make_user(session, 1, UserRole.USER)
    response = await client.get("/api/host/slots", params={"date": "2030-01-01"}, headers=auth(1))
    assert response.status_code == 403