from abc import ABC, abstractmethod
from typing import List
from bs4 import BeautifulSoup
from core.http_client import HttpClient
from core.models import House, SearchParams
from utils.logger import setup_logger
from utils.text_utils import is_house

class BaseParser(ABC):
    """Базовый класс парсера"""
    
    def __init__(self):
        self.http_client = HttpClient()
        self.logger = setup_logger(self.__class__.__name__)
    
    @abstractmethod
    def get_source_name(self) -> str:
        """Название источника"""
        pass
    
    @abstractmethod
    def parse_page(self, soup: BeautifulSoup, params: SearchParams) -> List[House]:
        """Парсинг страницы"""
        pass
    
    @abstractmethod
    def get_search_url(self, params: SearchParams) -> str:
        """URL поиска"""
        pass
    
    def search(self, params: SearchParams) -> List[House]:
        """Поиск домов"""
        self.logger.info(f"Поиск на {self.get_source_name()} в {params.city}")
        
        url = self.get_search_url(params)
        html = self.http_client.get(url)
        
        if not html:
            return []
        
        soup = BeautifulSoup(html, 'html.parser')
        houses = self.parse_page(soup, params)
        
        # Фильтрация
        filtered = []
        for house in houses:
            if not is_house(house.title, house.description, house.link):
                continue
            if params.min_price and house.price < params.min_price:
                continue
            if params.max_price and house.price > params.max_price:
                continue
            filtered.append(house)
        
        self.logger.info(f"Найдено: {len(filtered)} домов")
        return filtered
