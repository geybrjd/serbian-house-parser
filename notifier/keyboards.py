from telegram import InlineKeyboardButton, InlineKeyboardMarkup
from typing import Dict

class Keyboards:
    
    
    @staticmethod
    def main_menu() -> InlineKeyboardMarkup:
        return InlineKeyboardMarkup([
            [InlineKeyboardButton("🆕 Новые объявления", callback_data='new')],
            [InlineKeyboardButton("📊 Статистика", callback_data='stats')],
            [InlineKeyboardButton("🔍 Поиск домов", callback_data='show_cities')],
            [InlineKeyboardButton("❓ Помощь", callback_data='help')]
        ])
    @staticmethod
    def cities_list(stats: Dict[str, int]) -> InlineKeyboardMarkup:
        keyboard = []
        for city, count in sorted(stats.items(), key=lambda x: x[1], reverse=True):
            if count > 0:
                keyboard.append([
                    InlineKeyboardButton(f"🔍 {city} ({count})", callback_data=f'city_{city}')
                ])
        
        keyboard.append([InlineKeyboardButton("🔄 Обновить", callback_data='refresh')])
        keyboard.append([InlineKeyboardButton("🔙 Назад", callback_data='main')])
        return InlineKeyboardMarkup(keyboard)
    
    @staticmethod
    def count_options(city: str, total: int) -> InlineKeyboardMarkup:
        options = [5, 10, 15, 20, 25]
        available = [opt for opt in options if opt <= total]
        if total not in available and total > 0:
            available.append(total)
        
        keyboard = []
        row = []
        for count in available:
            label = f"Все ({count})" if count == total else str(count)
            row.append(InlineKeyboardButton(label, callback_data=f'show_{city}_{count}'))
            if len(row) == 3:
                keyboard.append(row)
                row = []
        if row:
            keyboard.append(row)
        
        keyboard.append([InlineKeyboardButton("🔙 К городам", callback_data='show_cities')])
        return InlineKeyboardMarkup(keyboard)
    
    @staticmethod
    def house_actions(city: str) -> InlineKeyboardMarkup:
        return InlineKeyboardMarkup([
            [
                InlineKeyboardButton("🔄 Другое кол-во", callback_data=f'city_{city}'),
                InlineKeyboardButton("🏙️ Другой город", callback_data='show_cities')
            ],
            [InlineKeyboardButton("📊 Статистика", callback_data='stats')],
            [InlineKeyboardButton("🔙 Меню", callback_data='main')]
        ])
