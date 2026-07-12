from vkbottle.bot import BotLabeler
from bot.handlers.finance import labeler as finance_labeler


def setup_handlers(dp: BotLabeler):
    dp.load(finance_labeler)
