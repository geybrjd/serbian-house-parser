from typing import List
from bs4 import BeautifulSoup
from core.base_parser import BaseParser
from core.models import House, SearchParams
from utils.text_utils import clean_price

class NekretnineParser(BaseParser):
    """Парсер nekretnine.rs"""
    
    def get_source_name(self) -> str:
        return "nekretnine.rs"
    
    def get_search_url(self, params: SearchParams) -> str:
        city_slug = params.city.lower().replace(' ', '-')
        return f"https://www.nekretnine.rs/stambeni-objekti/kuce/{city_slug}/prodaja/"
    
    def parse_page(self, soup: BeautifulSoup, params: SearchParams) -> List[House]:
        houses = []
        offers = soup.find_all('div', class_='offer')
        
        for offer in offers:
            try:
                # Заголовок и ссылка
                title_elem = offer.find('h2', class_='offer-title')
                if not title_elem:
                    continue
                
                link_elem = title_elem.find('a')
                if not link_elem:
                    continue
                
                title = link_elem.text.strip()
                link = link_elem.get('href', '')
                if link and not link.startswith('http'):
                    link = 'https://www.nekretnine.rs' + link
                
                # Цена
                price_elem = offer.find('span', class_='price')
                price = clean_price(price_elem.text) if price_elem else 0
                
                # Площадь
                area_elem = offer.find('span', class_='area')
                area = area_elem.text.strip() if area_elem else 'N/A'
                
                # Комнаты
                rooms_elem = offer.find('span', class_='rooms')
                rooms = rooms_elem.text.strip() if rooms_elem else 'N/A'
                
                # Описание
                desc_elem = offer.find('div', class_='offer-description')
                description = desc_elem.text.strip() if desc_elem else ''
                
                # Изображение
                img_elem = offer.find('img')
                image_url = img_elem.get('src', '') if img_elem else ''
                
                house = House(
                    title=title,
                    price=price,
                    location=params.city,
                    area=area,
                    rooms=rooms,
                    link=link,
                    source=self.get_source_name(),
                    description=description,
                    image_url=image_url
                )
                houses.append(house)
                
            except Exception as e:
                self.logger.error(f"Ошибка парсинга: {e}")
                continue
        
        return houses
