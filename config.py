import os
from dotenv import load_dotenv

# .env faylini yuklash
load_dotenv()

class Config:
    # Bot sozlamalari
    BOT_TOKEN = os.getenv("BOT_TOKEN", "YOUR_BOT_TOKEN_HERE")
    
    # Ma'lumotlar bazasi
    DB_PATH = os.getenv("DB_PATH", "dating_bot.db")
    
    # Qidiruv sozlamalari
    MAX_SEARCH_RESULTS = int(os.getenv("MAX_SEARCH_RESULTS", "10"))
    MIN_AGE = int(os.getenv("MIN_AGE", "16"))
    MAX_AGE = int(os.getenv("MAX_AGE", "80"))
    
    # Rasm sozlamalari
    MAX_PHOTO_SIZE = 10 * 1024 * 1024  # 10MB
    
    # Admin ID
    ADMIN_IDS = [int(x) for x in os.getenv("ADMIN_IDS", "2114098498").split(",")]
    
    # Premium sozlamalari
    ADMIN_USERNAME = "@pohlmary"
    PREMIUM_PRICE = "5 ming som"
    
    # Majburiy obuna
    REQUIRED_CHANNEL = os.getenv("REQUIRED_CHANNEL", "")
    
    # Premium tekshirish
    async def is_premium_user(self, user_id: int) -> bool:
        from database import Database
        db = Database()
        user = await db.get_user(user_id)
        return user.get('is_premium', 0) == 1 if user else False

# Global config obyekti
config = Config()