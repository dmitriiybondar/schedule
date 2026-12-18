import re
from pathlib import Path

import pytest

from src.keyboards import WEBAPP_VERSION

FRONTEND = Path(__file__).resolve().parent.parent / "frontend"
PAGES = sorted(FRONTEND.glob("*/*/index.html"))
SCRIPTS = sorted(FRONTEND.glob("*/*/app.js"))

# Локальні файли, підключені в HTML: <script src="..."> і <link href="...">
LOCAL_ASSET = re.compile(r'(?:src|href)="(?!https?://)([^"]+\.(?:js|css)[^"]*)"')
# Переходи між сторінками в JS: location.href = "..." і location.replace("...")
NAVIGATION = re.compile(r'location(?:\.href\s*=\s*|\.replace\()\s*"([^"]+\.html[^"]*)"')
VERSION = re.compile(r"\?v=([0-9.]+)$")


def collect_urls() -> list[tuple[str, str]]:
    urls = []
    for page in PAGES:
        urls += [(str(page.relative_to(FRONTEND)), url) for url in LOCAL_ASSET.findall(page.read_text())]
    for script in SCRIPTS:
        urls += [(str(script.relative_to(FRONTEND)), url) for url in NAVIGATION.findall(script.read_text())]
    return urls


URLS = collect_urls()


def test_frontend_files_found():
    assert len(PAGES) == 4
    assert len(SCRIPTS) == 4
    assert URLS


@pytest.mark.parametrize("file, url", URLS)
def test_url_has_current_version(file, url):
    match = VERSION.search(url)

    assert match, f"{file}: {url} без ?v="
    assert match.group(1) == WEBAPP_VERSION, f"{file}: {url} має бути ?v={WEBAPP_VERSION}"
