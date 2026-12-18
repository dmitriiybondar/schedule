from src.config import settings
from src.keyboards import get_schedule_keyboard, setup_schedule_keyboard, WEBAPP_VERSION


def _url(keyboard) -> str:
    return keyboard.inline_keyboard[0][0].web_app.url


def test_webapp_urls_join_with_single_slash():
    base = settings.WEBAPP_URL.rstrip("/")
    assert _url(get_schedule_keyboard()) == f"{base}/user/hostlist/index.html?v={WEBAPP_VERSION}"
    assert _url(setup_schedule_keyboard()) == f"{base}/admin/dashboard/index.html?v={WEBAPP_VERSION}"