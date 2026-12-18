import sys
import asyncio
import logging 

from aiogram import Bot, Dispatcher

from src.config import settings
from src.handlers.commands import router as command_router
from src.handlers.host import router as host_router
from src.handlers.booking import router as booking_router
from src.handlers.profile import router as profile_router
from src.handlers.registration import router as registration_router
from src.database.connection import AsyncSessionLocal
from src.middlewares.database import DbSessionMiddleware


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger(__name__)

bot = Bot(token=settings.BOT_TOKEN)

async def main() -> None:
    dp = Dispatcher()
    dp.update.middleware(DbSessionMiddleware(session_pool=AsyncSessionLocal))

    dp.include_router(command_router)
    dp.include_router(host_router)
    dp.include_router(booking_router)
    dp.include_router(profile_router)
    dp.include_router(registration_router)

    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())