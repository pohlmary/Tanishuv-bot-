import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from config import config
from database import Database
from handlers import user_handlers, search_handlers, settings_handlers, chat_handlers, profile_handlers, admin_handlers

# Logging sozlash
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

async def main():
    """Asosiy funksiya"""
    # Bot va Dispatcher yaratish
    bot = Bot(token=config.BOT_TOKEN)
    storage = MemoryStorage()
    dp = Dispatcher(storage=storage)
    
    # Ma'lumotlar bazasini ishga tushirish
    db = Database(config.DB_PATH)
    await db.init_db()
    
    # Handlerlarni ro'yxatdan o'tkazish
    dp.include_router(admin_handlers.router)
    dp.include_router(user_handlers.router)
    dp.include_router(search_handlers.router)
    dp.include_router(settings_handlers.router)
    dp.include_router(chat_handlers.router)
    dp.include_router(profile_handlers.router)
    
    # Botni ishga tushirish
    logger.info("Bot ishga tushmoqda...")
    try:
        await dp.start_polling(bot)
    except Exception as e:
        logger.error(f"Bot ishga tushishda xatolik: {e}")
    finally:
        await bot.session.close()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Bot to'xtatildi")