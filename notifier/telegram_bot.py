from telegram.ext import Application, CommandHandler, CallbackQueryHandler
from notifier.handlers import Handlers
from utils.logger import setup_logger

logger = setup_logger('telegram_bot')


class TelegramBot:

    def __init__(self, token: str, parser_app):
        self.app = Application.builder().token(token).build()
        self.handlers = Handlers(parser_app)
        self.parser_app = parser_app
        self._register_handlers()

    def _register_handlers(self):
        self.app.add_handler(CommandHandler('start', self.handlers.start))
        self.app.add_handler(CommandHandler('stats', self.handlers.stats))
        self.app.add_handler(CommandHandler('search', self.handlers.show_cities))
        self.app.add_handler(CommandHandler('help', self.handlers.help))
        self.app.add_handler(CommandHandler('new', self.handlers.new_houses))
        self.app.add_handler(CallbackQueryHandler(self.handlers.handle_callback))

    def run(self):
        logger.info("🤖 Бот запущен")
        self.app.run_polling()
