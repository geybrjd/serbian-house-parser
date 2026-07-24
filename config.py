import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Telegram
    TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN', '')
    ALLOWED_USERS = os.getenv('ALLOWED_USERS', '')
    ALLOWED_USERS = [int(uid.strip()) for uid in ALLOWED_USERS.split(',') if uid.strip()]
    
    # Поиск
    SEARCH_CITIES = os.getenv('SEARCH_CITIES', 'Beograd').split(',')
    SEARCH_CITIES = [city.strip() for city in SEARCH_CITIES]
    MIN_PRICE = int(os.getenv('MIN_PRICE', '0'))
    MAX_PRICE = int(os.getenv('MAX_PRICE', '1000000'))
    
    # Мониторинг
    MONITOR_INTERVAL = int(os.getenv('MONITOR_INTERVAL', '60'))
    
    # Файлы
    EXCEL_FILENAME = os.getenv('EXCEL_FILENAME', 'houses.xlsx')
    
    # HTTP
    USER_AGENT = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    REQUEST_TIMEOUT = 30
    MAX_RETRIES = 2
    MIN_DELAY = 3
    MAX_DELAY = 7
