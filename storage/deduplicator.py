from typing import List
from core.models import House
from utils.logger import setup_logger

logger = setup_logger('deduplicator')

class Deduplicator:
    """Удаление дубликатов"""
    
    @staticmethod
    def remove_duplicates(houses: List[House]) -> List[House]:
        seen = set()
        unique = []
        
        for house in houses:
            identifier = house.link if house.link else house.title.lower()
            if identifier not in seen:
                seen.add(identifier)
                unique.append(house)
        
        removed = len(houses) - len(unique)
        if removed > 0:
            logger.info(f"Удалено дубликатов: {removed}")
        
        return unique
