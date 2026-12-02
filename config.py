import os

class Config:
    # Обязательные настройки (ты вводишь их в Bothost)
    BOT_TOKEN = os.getenv("BOT_TOKEN", "")
    OWNER_ID = int(os.getenv("OWNER_ID", 0))
    CO_ADMIN_ID = int(os.getenv("CO_ADMIN_ID", 0))
    
    # Для будущего (пока пусто, бот будет использовать заглушки)
    XUI_BASE_URL = os.getenv("XUI_BASE_URL", "")
    XUI_TOKEN = os.getenv("XUI_TOKEN", "")
    XUI_SUB_DOMAIN = os.getenv("XUI_SUB_DOMAIN", "")
    
    # Для оплаты звездами (aiogram-stars)
    # Если не указать эти переменные в Bothost, бот подставит дефолтные значения
    # и будет использовать локальный файл для хранения платежей
    STARS_STORAGE = os.getenv("STARS_STORAGE", "sqlite+aiosqlite:///./stars.db")

cfg = Config()
