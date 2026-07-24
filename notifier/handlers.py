from telegram import Update
from telegram.ext import ContextTypes
from notifier.keyboards import Keyboards
from notifier.message_formatter import MessageFormatter


class Handlers:

    def __init__(self, parser_app):
        self.app = parser_app
        self.fmt = MessageFormatter()
        self.kb = Keyboards()

    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        await update.message.reply_text(
            "🏠 *Поиск домов в Сербии*\n\n"
            "/new — новые объявления\n"
            "/stats — статистика\n"
            "/search — найти дома\n"
            "/help — помощь",
            parse_mode='Markdown',
            reply_markup=self.kb.main_menu()
        )

    async def help(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        await update.message.reply_text(
            "🔍 /new — проверить новые дома\n"
            "📊 /stats — статистика по городам\n"
            "🔍 /search — выбрать город\n"
            "⏰ Авто-проверка каждый день в 10:00",
            parse_mode='Markdown',
            reply_markup=self.kb.main_menu()
        )

    async def stats(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        stats = self.app.get_stats()
        text = self.fmt.format_stats(stats, self.app.all_houses)
        if len(text) > 4000:
            text = self.fmt.format_stats(stats)
        msg = update.message or update.callback_query.message
        await msg.reply_text(text, parse_mode='Markdown', reply_markup=self.kb.cities_list(stats),
                             disable_web_page_preview=True)

    async def show_cities(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        stats = self.app.get_stats()
        msg = update.message or update.callback_query.message
        await msg.reply_text("🏙️ *Выберите город:*", parse_mode='Markdown',
                             reply_markup=self.kb.cities_list(stats))

    async def select_city(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        city = update.callback_query.data.replace('city_', '')
        total = self.app.get_city_count(city)
        text = f"🏙️ *{city}*\n📊 Доступно: *{total}*\n\nСколько показать?"
        await update.callback_query.message.edit_text(
            text, parse_mode='Markdown', reply_markup=self.kb.count_options(city, total)
        )

    async def show_houses(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        _, city, count = update.callback_query.data.split('_')
        houses = self.app.get_city_houses(city, int(count) if count.isdigit() else None)
        text = self.fmt.format_houses_list(houses, city, len(houses))
        if len(text) > 4000:
            text = text[:4000] + "\n\n... (обрезано)"
        await update.callback_query.message.edit_text(
            text, parse_mode='Markdown', reply_markup=self.kb.house_actions(city),
            disable_web_page_preview=True
        )

    async def new_houses(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        msg = update.message or update.callback_query.message

        if self.app.is_parsing:
            await msg.reply_text("⏳ *Парсинг уже выполняется, подождите...*", parse_mode='Markdown')
            return

        await msg.reply_text("🔍 *Проверяю новые объявления... (это займет ~3 минуты)*", parse_mode='Markdown')

        import asyncio
        new = await asyncio.get_event_loop().run_in_executor(None, self.app.find_new_houses)

        text = self.fmt.format_new_houses(new)
        await msg.reply_text(text, parse_mode='Markdown', disable_web_page_preview=True)

    async def refresh(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        if self.app.is_parsing:
            await update.callback_query.answer("⏳ Уже выполняется, подождите", show_alert=True)
            return

        await update.callback_query.message.edit_text("🔄 *Обновляю данные... (~3 минуты)*", parse_mode='Markdown')
        import asyncio
        await asyncio.get_event_loop().run_in_executor(None, self.app.search_all_cities)
        await self.stats(update, context)

    async def main_menu(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        await update.callback_query.message.edit_text(
            "🏠 *Главное меню*", parse_mode='Markdown', reply_markup=self.kb.main_menu()
        )

    async def handle_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        query = update.callback_query
        await query.answer()
        data = query.data

        routes = {
            'stats': self.stats,
            'show_cities': self.show_cities,
            'main': self.main_menu,
            'help': self.help,
            'refresh': self.refresh,
            'new': self.new_houses
        }

        if data in routes:
            await routes[data](update, context)
        elif data.startswith('city_'):
            await self.select_city(update, context)
        elif data.startswith('show_'):
            await self.show_houses(update, context)
