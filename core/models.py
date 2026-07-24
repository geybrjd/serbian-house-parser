from dataclasses import dataclass, asdict
from datetime import datetime
from typing import Optional

@dataclass
class House:
    """Модель данных дома"""
    title: str
    price: int
    location: str
    area: str = 'N/A'
    rooms: str = 'N/A'
    link: str = ''
    source: str = ''
    description: str = ''
    image_url: str = ''
    timestamp: str = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    def to_dict(self) -> dict:
        return asdict(self)
    
    def __hash__(self):
        return hash((self.title.lower(), self.price, self.link))
    
    def __eq__(self, other):
        if not isinstance(other, House):
            return False
        return self.title.lower() == other.title.lower() and self.price == other.price

@dataclass
class SearchParams:
    """Параметры поиска"""
    city: str
    min_price: Optional[int] = None
    max_price: Optional[int] = None
