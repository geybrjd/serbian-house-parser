import re
from typing import List
from bs4 import BeautifulSoup
from core.base_parser import BaseParser
from core.models import House, SearchParams
from utils.text_utils import is_house


class FourZidaParser(BaseParser):
    """Парсер 4zida.rs с пагинацией"""

    def get_source_name(self) -> str:
        return "4zida.rs"

    def get_search_url(self, params: SearchParams) -> str:
        return f"https://www.4zida.rs/prodaja-kuca/{params.city.lower()}"

    def parse_page(self, soup: BeautifulSoup) -> List[House]:
        """Парсинг одной страницы"""
        houses = []
        links = soup.find_all('a', href=re.compile(r'/prodaja-kuca/.*/kuca/[a-f0-9]+'))
        
        grouped = {}
        for link in links:
            href = link.get('href', '')
            text = link.get_text(strip=True)
            grouped.setdefault(href, []).append(text)

        for href, texts in grouped.items():
            try:
                texts = [t for t in texts if t != 'Pogledaj detaljnije']
                if not texts:
                    continue
                
                full_text = ' '.join(texts)
                
                # Цена
                price = 0
                pm = re.search(r'(\d+\.?\d*)\s*€', full_text)
                if pm:
                    price = int(pm.group(1).replace('.', ''))

                # Площадь
                area = 'N/A'
                am = re.search(r'(\d+)\s*m²', full_text)
                if am:
                    area = f"{am.group(1)}m²"

                # Название
                title = full_text.split('€')[0].strip() if '€' in full_text else full_text[:100]
                title = re.sub(r'\d+\s*m².*$', '', title).strip()
                title = ' '.join(title.split())

                if not title or len(title) < 3:
                    continue

                link_url = f"https://www.4zida.rs{href}" if href.startswith('/') else href

                houses.append(House(
                    title=title,
                    price=price,
                    location='',
                    area=area,
                    link=link_url,
                    source=self.get_source_name()
                ))
            except:
                continue

        return houses

    def search(self, params: SearchParams) -> List[House]:
        self.logger.info(f"Поиск на {self.get_source_name()} в {params.city}")
        
        url = self.get_search_url(params)
        all_houses = []
        
        try:
            page = self.http_client.browser.new_page()
            page.goto(url, wait_until='networkidle', timeout=30000)
            page.wait_for_timeout(1000)
            
            soup = BeautifulSoup(page.content(), 'html.parser')
            
            # Сколько страниц?
            buttons = soup.find_all(['button', 'a'], string=re.compile(r'^\d+$'))
            max_pages = max(int(b.get_text(strip=True)) for b in buttons) if buttons else 1
            self.logger.info(f"Всего страниц: {max_pages}")
            
            # Парсим первую
            all_houses.extend(self.parse_page(soup))
            
            # Остальные страницы
            for p in range(2, max_pages + 1):
                self.logger.info(f"Страница {p}/{max_pages}")
                # Кликаем кнопку
                btn = page.locator(f'button:text-is("{p}")')
                if btn.count() > 0:
                    btn.first.click()
                    page.wait_for_timeout(500)
                    soup = BeautifulSoup(page.content(), 'html.parser')
                    all_houses.extend(self.parse_page(soup))
            
            page.close()
            
        except Exception as e:
            self.logger.error(f"Ошибка: {e}")

        # Фильтрация
        filtered = []
        for h in all_houses:
            if not is_house(h.title, h.link, h.link):
                continue
            if params.min_price and h.price < params.min_price:
                continue
            if params.max_price and h.price > params.max_price:
                continue
            h.location = params.city
            filtered.append(h)

        self.logger.info(f"Найдено: {len(filtered)} из {len(all_houses)}")
        return filtered
