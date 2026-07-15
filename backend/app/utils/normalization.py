"""Normalization helpers used before any duplicate-check or write.

Phone numbers are normalized to E.164 (default region: IL, since the
office's primary market is Israel). Email is lowercased and trimmed.
"""
import phonenumbers
from phonenumbers import NumberParseException

DEFAULT_REGION = "IL"


class PhoneNormalizationError(Exception):
    pass


def normalize_phone(raw_phone: str, default_region: str = DEFAULT_REGION) -> str:
    """Return the E.164 representation of a phone number, e.g. +972501234567.

    Raises PhoneNormalizationError if the number cannot be parsed.
    """
    if not raw_phone or not raw_phone.strip():
        raise PhoneNormalizationError("Phone number is empty")

    try:
        parsed = phonenumbers.parse(raw_phone, default_region)
    except NumberParseException as exc:
        raise PhoneNormalizationError(f"Could not parse phone number: {raw_phone}") from exc

    if not phonenumbers.is_possible_number(parsed):
        raise PhoneNormalizationError(f"Not a valid phone number: {raw_phone}")

    return phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.E164)


def normalize_email(raw_email: str) -> str:
    """Lowercase + trim. Does not validate deliverability."""
    if raw_email is None:
        raise ValueError("Email is empty")
    normalized = raw_email.strip().lower()
    if not normalized:
        raise ValueError("Email is empty")
    return normalized
