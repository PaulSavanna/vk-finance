def validate_amount(amount_str: str) -> tuple[float | None, str | None]:
    if not amount_str:
        return None, "Invalid amount."
    try:
        amount = float(str(amount_str).replace(",", "."))
    except (ValueError, TypeError):
        return None, "Invalid amount."

    if amount <= 0:
        return None, "Amount must be greater than zero."

    return amount, None


def validate_category_name(name: str) -> str | None:
    if not name or not name.strip():
        return "Category name cannot be empty."
    return None
