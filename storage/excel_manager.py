import pandas as pd
from typing import List, Dict
from pathlib import Path
from core.models import House
from utils.logger import setup_logger

logger = setup_logger('excel_manager')

class ExcelManager:
    """Сохранение в Excel"""
    
    def __init__(self, filename: str = 'houses.xlsx'):
        self.filename = filename
    
    def save_all(self, results: Dict[str, List[House]]) -> str:
        """Сохранение всех городов в один файл"""
        Path('output').mkdir(exist_ok=True)
        filepath = f'output/{self.filename}'
        
        with pd.ExcelWriter(filepath, engine='openpyxl') as writer:
            # Сводный лист
            summary = []
            for city, houses in results.items():
                prices = [h.price for h in houses if h.price > 0]
                summary.append({
                    'Город': city,
                    'Количество': len(houses),
                    'Средняя цена': sum(prices) // len(prices) if prices else 0,
                    'Мин. цена': min(prices) if prices else 0,
                    'Макс. цена': max(prices) if prices else 0
                })
            
            df_summary = pd.DataFrame(summary)
            df_summary.to_excel(writer, sheet_name='Сводка', index=False)
            
            # Листы по городам
            columns_map = {
                'title': 'Название',
                'price': 'Цена (€)',
                'location': 'Город',
                'area': 'Площадь',
                'rooms': 'Комнаты',
                'link': 'Ссылка',
                'source': 'Источник',
                'description': 'Описание',
                'timestamp': 'Дата поиска'
            }
            
            for city, houses in results.items():
                if houses:
                    data = [h.to_dict() for h in houses]
                    df = pd.DataFrame(data)
                    df = df.rename(columns=columns_map)
                    if 'Цена (€)' in df.columns:
                        df = df.sort_values('Цена (€)')
                    
                    sheet_name = city[:31]
                    df.to_excel(writer, sheet_name=sheet_name, index=False)
        
        logger.info(f"Сохранено: {filepath}")
        return filepath
