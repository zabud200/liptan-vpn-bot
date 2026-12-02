import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage

from config import load_config
from database import init_db, async_session
from middlewares import RoleMiddleware
from handlers import user, payment, support, admin

logging.basicConfig(level=logging.INFO)

async def main():
    cfg = load_config()
    await init_db()

    bot = Bot(token=cfg.bot_token)
    dp = Dispatcher(storage=MemoryStorage())

    # Пробрасываем сессию БД в каждый хендлер
    async def session_middleware(handler, event, data):
        async with async_session() as session:
            data["session"] = session
            return await handler(event, data)

    dp.message.middleware(session_middleware)
    dp.callback_query.middleware(session_middleware)
    dp.message.middleware(RoleMiddleware())
    dp.callback_query.middleware(RoleMiddleware())

    dp.include_routers(user.router, payment.router, support.router, admin.router)
    payment.stars.setup(dp)

    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
