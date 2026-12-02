from aiogram import BaseMiddleware
from config import cfg

class RoleMiddleware(BaseMiddleware):
    async def __call__(self, handler, event, data):
        user = data.get("event_from_user")
        data["is_owner"] = user is not None and user.id == cfg.OWNER_ID
        data["is_co_admin"] = user is not None and user.id == cfg.CO_ADMIN_ID
        data["is_admin"] = data["is_owner"] or data["is_co_admin"]
        return await handler(event, data)
