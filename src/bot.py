import sys
import asyncio
import logging 

from aiogram import Bot, Dispatcher

from src.config import settings
from src.handlers.user import router as user_router
from src.handlers.host import router as host_router
from src.handlers.commands import router as command_router
from src.handlers.schedule import router as schedule_router
from src.database.connection import AsyncSessionLocal
from src.middlewares.database import DbSessionMiddleware


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger(__name__)

bot = Bot(token=settings.BOT_TOKEN)
admin = settings.ADMIN_USER_ID

async def main():
    dp = Dispatcher()
    dp.update.middleware(DbSessionMiddleware(session_pool=AsyncSessionLocal))

    dp.include_router(user_router)
    dp.include_router(host_router)
    dp.include_router(command_router)
    dp.include_router(schedule_router)

    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())