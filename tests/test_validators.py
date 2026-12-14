import pytest

from src.validators import normalize_phone

@pytest.mark.parametrize("raw, expected", [
    ("380501234567", "+380501234567"),
    ("+380501234567", "+380501234567"),
    ("+38 (050) 123-45-67", "+380501234567"),
    ("38-050-123-45-67", "+380501234567"),
    (" +380501234567 ", "+380501234567"),
    ("+1 202 555 0143", "+12025550143"),
    ("+44 20 7946 0958", "+442079460958"),
])
def test_normalize_phone_ok(raw, expected):
    assert normalize_phone(raw) == expected


@pytest.mark.parametrize("raw", [
    "",
    "abc",
    "+",
    "0501234567",
    "+0501234567",
    "12345",
    "1" * 30,
])
def test_normalize_phone_invalid(raw):
    with pytest.raises(ValueError):
        normalize_phone(raw)