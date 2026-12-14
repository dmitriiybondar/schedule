import re

from src.constants import FULL_NAME_MAX_LENGTH, COMMENT_MAX_LENGTH, PHONE_MAX_LENGTH, PHONE_MIN_DIGITS

def clean_full_name(text: str | None) -> str:
    name = " ".join((text or "").split())
    if len(name) < 2:
        raise ValueError("Ім'я занадто коротке")
    if len(name) > FULL_NAME_MAX_LENGTH:
        raise ValueError(f"Ім'я не може бути довшим за {FULL_NAME_MAX_LENGTH} символів")
    return name

def clean_comment(text: str | None) -> str | None:
    comment = (text or "").strip()

    if not comment:
        return None
    if len(comment) > COMMENT_MAX_LENGTH:
        raise ValueError(f"Коментар не може бути довшим за {COMMENT_MAX_LENGTH} символів")
    return comment

def normalize_phone(phone: str) -> str:
    digits = re.sub(r"\D", "", phone)
    if len(digits) < PHONE_MIN_DIGITS or digits.startswith("0"):
        raise ValueError("Некоректний номер телефону")

    normalized = f"+{digits}"
    if len(normalized) > PHONE_MAX_LENGTH:
        raise ValueError("Некоректний номер телефону")
    return normalized