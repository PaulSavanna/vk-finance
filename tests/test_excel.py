import pytest
from datetime import date
from bot.services.excel import export_to_excel


def test_export_to_excel():
    expenses = [
        {
            "expense_date": "2024-01-15",
            "category_name": "Еда",
            "category_emoji": "🍕",
            "amount": 500,
            "description": "Обед",
        },
        {
            "expense_date": "2024-01-16",
            "category_name": "Транспорт",
            "category_emoji": "🚗",
            "amount": 300,
            "description": "Такси",
        },
    ]
    stats = {
        "total": 800,
        "categories": [
            {"name": "Еда", "emoji": "🍕", "total": 500},
            {"name": "Транспорт", "emoji": "🚗", "total": 300},
        ],
    }

    excel = export_to_excel(expenses, 1, 2024, stats)
    assert len(excel.read()) > 0


def test_export_empty():
    excel = export_to_excel([], 1, 2024, {"total": 0, "categories": []})
    assert len(excel.read()) > 0
