import time
from typing import List, Dict

from config import Config
from core.models import House, SearchParams
from parsers.fourzida import FourZidaParser
from storage.deduplicator import Deduplicator
from notifier.telegram_bot import TelegramBot
from utils.logger import setup_logger

logger = setup_logger('main')


class HouseParserApp:

    def __init__(self):
        self.deduplicator = Deduplicator()
        self.all_houses: Dict[str, List[House]] = {}
        self.seen_links: set = set()
        self.available_cities = Config.SEARCH_CITIES
        self._parser = None
        self.is_parsing = False

    @property
    def parser(self):
        if self._parser is None:
            self._parser = FourZidaParser()
        return self._parser

    def close_parser(self):
        if self._parser:
            self._parser.http_client.close()
            self._parser = None

    def get_stats(self) -> Dict[str, int]:
        return {city: len(houses) for city, houses in self.all_houses.items()}

    def get_city_count(self, city: str) -> int:
        return len(self.all_houses.get(city, []))

    def get_city_houses(self, city: str, count: int = None) -> List[House]:
        houses = self.all_houses.get(city, [])
        return houses[:count] if count else houses

    def search_all_cities(self) -> Dict[str, List[House]]:
        if self.is_parsing:
            logger.warning("Парсинг уже выполняется, пропускаем")
            return self.all_houses

        self.is_parsing = True
        try:
            results = {}
            for city in self.available_cities:
                houses = self._search_city(city)
                results[city] = houses
                time.sleep(1)
            return results
        finally:
            self.is_parsing = False

    def _search_city(self, city: str) -> List[House]:
        logger.info(f"🔍 {city}")
        params = SearchParams(
            city=city.strip(),
            min_price=Config.MIN_PRICE,
            max_price=Config.MAX_PRICE
        )
        try:
            houses = self.parser.search(params)
        except Exception as e:
            logger.error(f"Ошибка {city}: {e}")
            houses = []

        unique = self.deduplicator.remove_duplicates(houses)
        unique.sort(key=lambda x: x.price)
        self.all_houses[city] = unique
        return unique

    def find_new_houses(self) -> List[House]:
        if self.is_parsing:
            logger.warning("Парсинг уже выполняется, пропускаем")
            return []

        self.is_parsing = True
        try:
            new_houses = []
            self.search_all_cities()
            for city, houses in self.all_houses.items():
                for house in houses:
                    if house.link not in self.seen_links:
                        new_houses.append(house)
                        self.seen_links.add(house.link)
            return new_houses
        finally:
            self.is_parsing = False

    def run_bot(self):
        logger.info("🤖 Запуск бота")
        logger.info("Первичный сбор данных...")
        self.search_all_cities()
        for houses in self.all_houses.values():
            for h in houses:
                self.seen_links.add(h.link)
        logger.info(f"В базе: {len(self.seen_links)} объявлений")

        self.close_parser()
        bot = TelegramBot(Config.TELEGRAM_BOT_TOKEN, self)
        bot.run()


if __name__ == "__main__":
    import sys
    app = HouseParserApp()

    if len(sys.argv) > 1:
        if sys.argv[1] == '--bot':
            app.run_bot()
        elif sys.argv[1] == '--parse':
            app.search_all_cities()
            stats = app.get_stats()
            for city, count in sorted(stats.items(), key=lambda x: x[1], reverse=True):
                if count > 0:
                    print(f"  {city}: {count}")
            print(f"  ВСЕГО: {sum(stats.values())}")
            app.close_parser()
        elif sys.argv[1] == '--new':
            new = app.find_new_houses()
            print(f"Новых: {len(new)}")
            for h in new:
                print(f"  {h.price:,}€ - {h.title[:60]} - {h.link}")
            app.close_parser()
        else:
            print("python3 main.py --parse | --bot | --new")
    else:
        app.search_all_cities()
        stats = app.get_stats()
        print(f"Всего: {sum(stats.values())} домов")
        app.close_parser()
