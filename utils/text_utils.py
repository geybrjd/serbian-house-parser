import re

def clean_price(price_text: str) -> int:
    """Очистка и конвертация цены в число"""
    text = price_text.replace('€', '').replace('EUR', '').strip()
    text = re.sub(r'[^\d]', '', text)
    return int(text) if text else 0

def is_house(title: str, description: str = '', url: str = '') -> bool:
    """Проверка: дом или квартира"""
    # Если URL содержит /kuca/ — точно дом
    if '/kuca/' in url.lower():
        return True
    
    # Если URL содержит /stan/ — точно квартира
    if '/stan/' in url.lower():
        return False
    
    text = (title + ' ' + description).lower()
    
    house_words = ['kuća', 'kuca', 'kuce', 'house', 'villa', 'vikendica']
    flat_words = ['stan', 'apartment', 'apartman']
    
    has_house = any(w in text for w in house_words)
    has_flat = any(w in text for w in flat_words)
    
    return has_house and not has_flat
