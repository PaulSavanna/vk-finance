import pytest
from datetime import date
from bot.services.database import Database
from bot.models.expense import Category, Expense


@pytest.fixture
def db(tmp_path):
    return Database(str(tmp_path / "test.db"))


@pytest.mark.asyncio
async def test_init_db(db):
    await db.init()
    categories = await db.get_categories(123)
    assert categories == []


@pytest.mark.asyncio
async def test_add_category(db):
    await db.init()
    cat = Category(user_id=123, name="Еда", emoji="🍕")
    cat_id = await db.add_category(cat)

    categories = await db.get_categories(123)
    assert len(categories) == 1
    assert categories[0].name == "Еда"
    assert categories[0].emoji == "🍕"


@pytest.mark.asyncio
async def test_add_expense(db):
    await db.init()
    cat = Category(user_id=123, name="Еда")
    cat_id = await db.add_category(cat)

    expense = Expense(user_id=123, category_id=cat_id, amount=500, description="Обед", expense_date=date.today())
    exp_id = await db.add_expense(expense)

    expenses = await db.get_expenses(123)
    assert len(expenses) == 1
    assert expenses[0]["amount"] == 500


@pytest.mark.asyncio
async def test_monthly_stats(db):
    await db.init()
    cat = Category(user_id=123, name="Еда")
    cat_id = await db.add_category(cat)

    expense = Expense(user_id=123, category_id=cat_id, amount=500, expense_date=date.today())
    await db.add_expense(expense)

    stats = await db.get_monthly_stats(123, date.today().month, date.today().year)
    assert stats["total"] == 500
    assert len(stats["categories"]) == 1


@pytest.mark.asyncio
async def test_delete_category(db):
    await db.init()
    cat = Category(user_id=123, name="Еда")
    cat_id = await db.add_category(cat)
    expense = Expense(user_id=123, category_id=cat_id, amount=100, expense_date=date.today())
    await db.add_expense(expense)

    await db.delete_category(cat_id, 123)
    categories = await db.get_categories(123)
    assert len(categories) == 0
