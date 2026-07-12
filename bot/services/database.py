import aiosqlite
from datetime import date
from bot.models.expense import Expense, Category


class Database:
    def __init__(self, db_path: str):
        self.db_path = db_path

    async def init(self):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                CREATE TABLE IF NOT EXISTS categories (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    name TEXT NOT NULL,
                    emoji TEXT DEFAULT '📦',
                    budget REAL DEFAULT 0
                )
            """)
            await db.execute("""
                CREATE TABLE IF NOT EXISTS expenses (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    category_id INTEGER NOT NULL,
                    amount REAL NOT NULL,
                    description TEXT DEFAULT '',
                    expense_date TEXT NOT NULL,
                    FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE CASCADE
                )
            """)
            await db.commit()

    async def add_category(self, category: Category) -> int:
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                "INSERT INTO categories (user_id, name, emoji, budget) VALUES (?, ?, ?, ?)",
                (category.user_id, category.name, category.emoji, category.budget),
            )
            await db.commit()
            return cursor.lastrowid

    async def get_categories(self, user_id: int) -> list[Category]:
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute(
                "SELECT * FROM categories WHERE user_id = ?", (user_id,)
            ) as cursor:
                rows = await cursor.fetchall()
                return [
                    Category(
                        id=row["id"],
                        user_id=row["user_id"],
                        name=row["name"],
                        emoji=row["emoji"],
                        budget=row["budget"],
                    )
                    for row in rows
                ]

    async def delete_category(self, category_id: int, user_id: int):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("DELETE FROM categories WHERE id = ? AND user_id = ?", (category_id, user_id))
            await db.execute("DELETE FROM expenses WHERE category_id = ?", (category_id,))
            await db.commit()

    async def add_expense(self, expense: Expense) -> int:
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                "INSERT INTO expenses (user_id, category_id, amount, description, expense_date) VALUES (?, ?, ?, ?, ?)",
                (expense.user_id, expense.category_id, expense.amount, expense.description, expense.expense_date.isoformat()),
            )
            await db.commit()
            return cursor.lastrowid

    async def get_expenses(self, user_id: int, month: int | None = None, year: int | None = None) -> list[dict]:
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            query = """
                SELECT e.*, c.name as category_name, c.emoji as category_emoji 
                FROM expenses e 
                JOIN categories c ON e.category_id = c.id 
                WHERE e.user_id = ?
            """
            params = [user_id]

            if month and year:
                query += " AND strftime('%m', e.expense_date) = ? AND strftime('%Y', e.expense_date) = ?"
                params.extend([f"{month:02d}", str(year)])

            query += " ORDER BY e.expense_date DESC"
            async with db.execute(query, params) as cursor:
                rows = await cursor.fetchall()
                return [dict(row) for row in rows]

    async def delete_expense(self, expense_id: int, user_id: int):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("DELETE FROM expenses WHERE id = ? AND user_id = ?", (expense_id, user_id))
            await db.commit()

    async def get_monthly_stats(self, user_id: int, month: int, year: int) -> dict:
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute(
                """SELECT c.name, c.emoji, SUM(e.amount) as total 
                   FROM expenses e 
                   JOIN categories c ON e.category_id = c.id 
                   WHERE e.user_id = ? 
                   AND strftime('%m', e.expense_date) = ? 
                   AND strftime('%Y', e.expense_date) = ?
                   GROUP BY c.id""",
                (user_id, f"{month:02d}", str(year)),
            ) as cursor:
                rows = await cursor.fetchall()
                categories = [{"name": r[0], "emoji": r[1], "total": r[2]} for r in rows]
                total = sum(c["total"] for c in categories)
                return {"categories": categories, "total": total}

    async def get_category_stats(self, user_id: int, category_id: int, month: int, year: int) -> dict:
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute(
                """SELECT SUM(amount) as total, COUNT(*) as count 
                   FROM expenses 
                   WHERE user_id = ? AND category_id = ? 
                   AND strftime('%m', expense_date) = ? 
                   AND strftime('%Y', expense_date) = ?""",
                (user_id, category_id, f"{month:02d}", str(year)),
            ) as cursor:
                row = await cursor.fetchone()
                return {"total": row["total"] or 0, "count": row["count"] or 0}
