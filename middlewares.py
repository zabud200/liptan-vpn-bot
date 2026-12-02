from aiogram import BaseMiddleware
from aiogram.types import TelegramObject
from config import load_config

config = load_config()

class RoleMiddleware(BaseMiddleware):
    async def __call__(self, handler, event, data):
        user = data.get("event_from_user")
        data["is_owner"] = user is not None and user.id == config.owner_id
        data["is_co_admin"] = user is not None and user.id == config.co_admin_id
        data["is_admin"] = data["is_owner"] or data["is_co_admin"]
        return await handler(event, data)
