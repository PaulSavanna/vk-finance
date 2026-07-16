import pytest
from bot.services.validators import validate_amount, validate_category_name


class TestValidateAmount:
    def test_valid_integer(self):
        amount, error = validate_amount("500")
        assert amount == 500.0
        assert error is None

    def test_valid_decimal(self):
        amount, error = validate_amount("150.50")
        assert amount == 150.50
        assert error is None

    def test_comma_decimal(self):
        amount, error = validate_amount("150,50")
        assert amount == 150.50
        assert error is None

    def test_negative_amount(self):
        amount, error = validate_amount("-500")
        assert amount is None
        assert error is not None

    def test_zero_amount(self):
        amount, error = validate_amount("0")
        assert amount is None
        assert error is not None

    def test_non_numeric(self):
        amount, error = validate_amount("abc")
        assert amount is None
        assert error is not None

    def test_empty_string(self):
        amount, error = validate_amount("")
        assert amount is None
        assert error is not None

    def test_none_input(self):
        amount, error = validate_amount(None)
        assert amount is None
        assert error is not None


class TestValidateCategoryName:
    def test_valid_name(self):
        assert validate_category_name("Food") is None

    def test_empty_name(self):
        assert validate_category_name("") is not None

    def test_whitespace_only(self):
        assert validate_category_name("   ") is not None

    def test_none_name(self):
        assert validate_category_name(None) is not None
