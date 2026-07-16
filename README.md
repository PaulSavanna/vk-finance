# VK Finance Tracker Bot

A VK (VKontakte) bot for tracking personal expenses.

## Features

- Add expenses
- Categories with emoji and budgets
- Monthly statistics with bar charts
- Excel export
- Category search

## Setup

```bash
pip install -r requirements.txt
cp .env.example .env
# Set VK_TOKEN in .env
python -m bot.main
```

## Adding an Expense

Type: `+500 food lunch`

Format: `+amount category description`

## Creating a Category

Type: `+category Food`

## Commands

- `/start` — main menu
- `/help` — help

## Buttons

- Add Expense — add a new expense
- Statistics — current month stats
- Categories — manage categories
- Export — download Excel file
