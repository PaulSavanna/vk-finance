from datetime import date
from vkbottle.bot import BotLabeler, Message
from vkbottle import Keyboard, KeyboardButtonColor, Text
from bot.services.database import Database
from bot.services.excel import export_to_excel
from bot.services.validators import validate_amount, validate_category_name
from bot.models.expense import Category, Expense
from bot.config import get_settings

labeler = BotLabeler()


def _get_db():
    settings = get_settings()
    return Database(settings.db_path)


def get_main_menu():
    return (
        Keyboard(inline=True)
        .add(Text("➕ Расход"), color=KeyboardButtonColor.POSITIVE)
        .add(Text("📊 Статистика"), color=KeyboardButtonColor.PRIMARY)
        .row()
        .add(Text("📁 Категории"), color=KeyboardButtonColor.SECONDARY)
        .add(Text("📥 Экспорт"), color=KeyboardButtonColor.SECONDARY)
        .row()
        .add(Text("❓ Помощь"), color=KeyboardButtonColor.SECONDARY)
    )


@labeler.message(text="/start")
async def cmd_start(message: Message):
    await message.answer(
        "💰 Финансовый учёт\n\n"
        "Отслеживай расходы по категориям.",
        keyboard=get_main_menu()
    )


@labeler.message(text="/help")
async def cmd_help(message: Message):
    await message.answer(
        "📝 Как пользоваться:\n\n"
        "• «+500 еда обед» — добавить расход\n"
        "• «+1500 транспорт такси» — с описанием\n\n"
        "Команды:\n"
        "/categories — список категорий\n"
        "/stats — статистика за месяц\n"
        "/export — экспорт в Excel",
        keyboard=get_main_menu()
    )


@labeler.message(text="➕ Расход")
async def btn_add(message: Message):
    db = _get_db()
    categories = await db.get_categories(message.from_user.id)
    if not categories:
        await message.answer(
            "⚠️ Сначала создай категории!\n"
            "Напиши: +категория Еда 🍕",
            keyboard=get_main_menu()
        )
        return

    kb = Keyboard(inline=True)
    for cat in categories:
        kb.add(Text(f"{cat.emoji} {cat.name}"), color=KeyboardButtonColor.SECONDARY)
        if categories.index(cat) % 2 == 1:
            kb.row()
    kb.row()
    kb.add(Text("Назад"), color=KeyboardButtonColor.NEGATIVE)

    await message.answer("Выбери категорию:", keyboard=kb)


@labeler.message(text="📊 Статистика")
async def btn_stats(message: Message):
    db = _get_db()
    today = date.today()
    stats = await db.get_monthly_stats(message.from_user.id, today.month, today.year)

    if not stats["categories"]:
        await message.answer(
            "📊 Нет расходов за этот месяц.",
            keyboard=get_main_menu()
        )
        return

    text = f"📊 Статистика за {today.month:02d}.{today.year}:\n\n"
    for cat in stats["categories"]:
        bar_len = int(cat["total"] / stats["total"] * 20) if stats["total"] > 0 else 0
        bar = "█" * bar_len + "░" * (20 - bar_len)
        text += f"{cat['emoji']} {cat['name']}: {cat['total']:.0f} ₽\n{bar}\n\n"
    text += f"💰 Итого: {stats['total']:.0f} ₽"

    await message.answer(text, keyboard=get_main_menu())


@labeler.message(text="📁 Категории")
async def btn_categories(message: Message):
    db = _get_db()
    categories = await db.get_categories(message.from_user.id)

    kb = Keyboard(inline=True)
    for cat in categories:
        kb.add(Text(f"{cat.emoji} {cat.name}"), color=KeyboardButtonColor.SECONDARY)
        if categories.index(cat) % 2 == 1:
            kb.row()
    kb.row()
    kb.add(Text("➕ Добавить"), color=KeyboardButtonColor.POSITIVE)
    kb.add(Text("Назад"), color=KeyboardButtonColor.NEGATIVE)

    if categories:
        text = "📁 Твои категории:\n\n"
        for cat in categories:
            text += f"{cat.emoji} {cat.name}"
            if cat.budget > 0:
                text += f" (бюджет: {cat.budget:.0f} ₽)"
            text += "\n"
    else:
        text = "📁 Пока нет категорий.\n\nСоздай: +категория Еда 🍕"

    await message.answer(text, keyboard=kb)


@labeler.message(text="➕ Добавить")
async def btn_add_category(message: Message):
    await message.answer(
        "➕ Напиши название и эмодзи категории:\n\n"
        "Пример: Еда 🍕",
        keyboard=Keyboard(inline=True).add(Text("Назад"), color=KeyboardButtonColor.NEGATIVE)
    )


@labeler.message(text="📥 Экспорт")
async def btn_export(message: Message):
    db = _get_db()
    today = date.today()
    expenses = await db.get_expenses(message.from_user.id, today.month, today.year)
    stats = await db.get_monthly_stats(message.from_user.id, today.month, today.year)

    if not expenses:
        await message.answer(
            "📥 Нет данных для экспорта.",
            keyboard=get_main_menu()
        )
        return

    excel = export_to_excel(expenses, today.month, today.year, stats)

    from vkbottle import BinaryAttachment
    await message.answer(
        f"📥 Экспорт за {today.month:02d}.{today.year}",
        attachment=BinaryAttachment(file=excel.read(), file_name=f"finance_{today.month:02d}_{today.year}.xlsx"),
        keyboard=get_main_menu()
    )


@labeler.message(text="Назад")
async def btn_back(message: Message):
    await message.answer("Выбери действие:", keyboard=get_main_menu())


@labeler.message()
async def handle_text(message: Message):
    text = message.text.strip()
    user_id = message.from_user.id
    db = _get_db()

    if text.startswith("+категория") or text.startswith("+Категория"):
        parts = text.split(maxsplit=1)
        if len(parts) < 2:
            await message.answer("Укажи название: +категория Еда 🍕")
            return
        cat_parts = parts[1].rsplit(maxsplit=1)
        name = cat_parts[0]
        emoji = cat_parts[1] if len(cat_parts) > 1 else "📦"

        name_error = validate_category_name(name)
        if name_error:
            await message.answer(name_error)
            return

        category = Category(user_id=user_id, name=name, emoji=emoji)
        await db.add_category(category)
        await message.answer(f"✅ Категория «{emoji} {name}» создана!", keyboard=get_main_menu())
        return

    if text.startswith("+") and not text.startswith("+категория"):
        parts = text[1:].split(maxsplit=1)
        try:
            amount_str = parts[0]
        except IndexError:
            return

        amount, amount_error = validate_amount(amount_str)
        if amount_error:
            await message.answer(amount_error)
            return

        categories = await db.get_categories(user_id)
        if not categories:
            await message.answer("⚠️ Сначала создай категорию!")
            return

        cat_name = parts[1].split()[0] if len(parts) > 1 else ""
        category = next((c for c in categories if cat_name.lower() in c.name.lower()), categories[0])

        description = " ".join(parts[1].split()[1:]) if len(parts) > 1 else ""
        expense = Expense(
            user_id=user_id,
            category_id=category.id,
            amount=amount,
            description=description,
            expense_date=date.today(),
        )
        await db.add_expense(expense)
        await message.answer(
            f"✅ +{amount:.0f} ₽ → {category.emoji} {category.name}",
            keyboard=get_main_menu()
        )
        return
