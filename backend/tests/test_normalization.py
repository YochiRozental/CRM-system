import pytest

from app.utils.normalization import (
    PhoneNormalizationError,
    normalize_email,
    normalize_phone,
)


class TestNormalizePhone:
    @pytest.mark.parametrize(
        "raw,expected",
        [
            ("0501234567", "+972501234567"),
            ("050-1234567", "+972501234567"),
            ("+972501234567", "+972501234567"),
            ("972501234567", "+972501234567"),
            ("(050) 123-4567", "+972501234567"),
        ],
    )
    def test_israeli_mobile_variants_normalize_to_e164(self, raw, expected):
        assert normalize_phone(raw) == expected

    def test_landline_number(self):
        # Israeli landline, Tel Aviv area code
        assert normalize_phone("03-1234567") == "+97231234567"

    def test_empty_string_raises(self):
        with pytest.raises(PhoneNormalizationError):
            normalize_phone("")

    def test_garbage_input_raises(self):
        with pytest.raises(PhoneNormalizationError):
            normalize_phone("not-a-phone-number")

    def test_too_short_raises(self):
        with pytest.raises(PhoneNormalizationError):
            normalize_phone("123")


class TestNormalizeEmail:
    def test_lowercases(self):
        assert normalize_email("User@Example.COM") == "user@example.com"

    def test_trims_whitespace(self):
        assert normalize_email("  user@example.com  ") == "user@example.com"

    def test_empty_raises(self):
        with pytest.raises(ValueError):
            normalize_email("   ")
