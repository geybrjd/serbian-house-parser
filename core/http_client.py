from typing import Optional, Dict
from playwright.sync_api import sync_playwright
from config import Config
from utils.logger import setup_logger

logger = setup_logger('http_client')


class HttpClient:
    """HTTP клиент через Playwright для JS-сайтов"""

    def __init__(self):
        self.playwright = None
        self.browser = None
        self._init_browser()

    def _init_browser(self):
        """Инициализация браузера"""
        if not self.playwright:
            self.playwright = sync_playwright().start()
        if self.browser:
            try:
                self.browser.close()
            except:
                pass
        self.browser = self.playwright.chromium.launch(headless=True)

    def get(self, url: str, params: Dict = None) -> Optional[str]:
        """GET запрос — каждый раз новая страница"""
        try:
            page = self.browser.new_page()
            page.goto(url, wait_until='networkidle', timeout=Config.REQUEST_TIMEOUT * 1000)
            page.wait_for_timeout(3000)
            html = page.content()
            page.close()
            return html
        except Exception as e:
            logger.error(f"Ошибка загрузки {url}: {e}")
            self._init_browser()  # Пересоздаем браузер при ошибке
            return None

    def close(self):
        if self.browser:
            try:
                self.browser.close()
            except:
                pass
        if self.playwright:
            try:
                self.playwright.stop()
            except:
                pass
