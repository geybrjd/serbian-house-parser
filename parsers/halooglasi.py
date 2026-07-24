from typing import List
from bs4 import BeautifulSoup
from core.base_parser import BaseParser
from core.models import House, SearchParams
from utils.text_utils import clean_price

class HaloOglasiParser(BaseParser):
    """Парсер halooglasi.com"""
    
    def get_source_name(self) -> str:
        return "halooglasi.com"
    
    def get_search_url(self, params: SearchParams) -> str:
        city_param = params.city.lower().replace(' ', '-')
        return f"https://www.halooglasi.com/nekretnine/prodaja-kuca/{city_param}"
    
    def parse_page(self, soup: BeautifulSoup, params: SearchParams) -> List[House]:
        houses = []
        ads = soup.find_all('div', class_='product-item')
        
        for ad in ads:
            try:
                # Заголовок
                title_elem = ad.find('h3', class_='product-title')
                if not title_elem:
                    continue
                
                title = title_elem.text.strip()
                
                # Ссылка
                link_elem = title_elem.find('a')
                link = link_elem.get('href', '') if link_elem else ''
                
                # Цена
                price_elem = ad.find('div', class_='price') or ad.find('span', class_='price')
                price = clean_price(price_elem.text) if price_elem else 0
                
                house = House(
                    title=title,
                    price=price,
                    location=params.city,
                    link=link,
                    source=self.get_source_name()
                )
                houses.append(house)
                
            except Exception as e:
                self.logger.error(f"Ошибка парсинга halooglasi: {e}")
                continue
        
        return houses
