import aiosqlite
import asyncio
from typing import Optional, List, Dict

class Database:
    def __init__(self, db_path: str = "dating_bot.db"):
        self.db_path = db_path

    async def init_db(self):
        """Ma'lumotlar bazasini yaratish"""
        async with aiosqlite.connect(self.db_path) as db:
            # Foydalanuvchilar jadvali
            await db.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY,
                    username TEXT,
                    name TEXT NOT NULL,
                    age INTEGER NOT NULL,
                    city TEXT NOT NULL,
                    interests TEXT,
                    photo_id TEXT,
                    gender TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    is_active BOOLEAN DEFAULT 1,
                    is_premium BOOLEAN DEFAULT 0
                )
            """)
            
            # is_premium ustunini qo'shish (agar mavjud bo'lmasa)
            try:
                await db.execute("ALTER TABLE users ADD COLUMN is_premium BOOLEAN DEFAULT 0")
                await db.commit()
            except:
                pass  # Ustun allaqachon mavjud
            
            # Likelar jadvali
            await db.execute("""
                CREATE TABLE IF NOT EXISTS likes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    liker_id INTEGER NOT NULL,
                    liked_id INTEGER NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (liker_id) REFERENCES users (user_id),
                    FOREIGN KEY (liked_id) REFERENCES users (user_id),
                    UNIQUE(liker_id, liked_id)
                )
            """)
            
            # Matchlar jadvali
            await db.execute("""
                CREATE TABLE IF NOT EXISTS matches (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user1_id INTEGER NOT NULL,
                    user2_id INTEGER NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user1_id) REFERENCES users (user_id),
                    FOREIGN KEY (user2_id) REFERENCES users (user_id),
                    UNIQUE(user1_id, user2_id)
                )
            """)
            
            # Xabarlar jadvali
            await db.execute("""
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    match_id INTEGER NOT NULL,
                    sender_id INTEGER NOT NULL,
                    message_text TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (match_id) REFERENCES matches (id),
                    FOREIGN KEY (sender_id) REFERENCES users (user_id)
                )
            """)
            
            # Shikoyatlar jadvali
            await db.execute("""
                CREATE TABLE IF NOT EXISTS complaints (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    reporter_id INTEGER NOT NULL,
                    reported_id INTEGER NOT NULL,
                    reason TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (reporter_id) REFERENCES users (user_id),
                    FOREIGN KEY (reported_id) REFERENCES users (user_id)
                )
            """)
            
            # Majburiy kanallar jadvali
            await db.execute("""
                CREATE TABLE IF NOT EXISTS required_channels (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            await db.commit()
    


    async def create_user(self, user_data: Dict) -> bool:
        """Yangi foydalanuvchi yaratish"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                await db.execute("""
                    INSERT OR REPLACE INTO users 
                    (user_id, username, name, age, city, interests, photo_id, gender)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    user_data['user_id'],
                    user_data['username'],
                    user_data['name'],
                    user_data['age'],
                    user_data['city'],
                    user_data['interests'],
                    user_data['photo_id'],
                    user_data['gender']
                ))
                await db.commit()
                return True
        except Exception as e:
            print(f"Foydalanuvchi yaratishda xatolik: {e}")
            return False

    async def get_user(self, user_id: int) -> Optional[Dict]:
        """Foydalanuvchi ma'lumotlarini olish"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                db.row_factory = aiosqlite.Row
                cursor = await db.execute(
                    "SELECT * FROM users WHERE user_id = ?", (user_id,)
                )
                row = await cursor.fetchone()
                return dict(row) if row else None
        except Exception as e:
            print(f"Foydalanuvchi olishda xatolik: {e}")
            return None

    async def update_user(self, user_id: int, field: str, value) -> bool:
        """Foydalanuvchi ma'lumotlarini yangilash"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                await db.execute(
                    f"UPDATE users SET {field} = ? WHERE user_id = ?",
                    (value, user_id)
                )
                await db.commit()
                return True
        except Exception as e:
            print(f"Foydalanuvchi yangilashda xatolik: {e}")
            return False

    async def search_users(self, current_user_id: int, gender: str = None, 
                          age_min: int = 16, age_max: int = 80, 
                          city: str = None, limit: int = 10) -> List[Dict]:
        """Foydalanuvchilarni qidirish"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                db.row_factory = aiosqlite.Row
                
                # Foydalanuvchilarni qidirish (matchlar emas)
                query = """
                    SELECT * FROM users 
                    WHERE user_id != ? 
                    AND is_active = 1
                    AND user_id NOT IN (
                        SELECT liked_id FROM likes WHERE liker_id = ?
                    )
                    AND user_id NOT IN (
                        SELECT CASE WHEN user1_id = ? THEN user2_id ELSE user1_id END 
                        FROM matches WHERE user1_id = ? OR user2_id = ?
                    )
                """
                # Parametrlarni o'rnatish
                params = [current_user_id, current_user_id, current_user_id, current_user_id, current_user_id]
                
                if gender:
                    query += " AND gender = ?"
                    params.append(gender)
                
                if age_min and age_max:
                    query += " AND age BETWEEN ? AND ?"
                    params.extend([age_min, age_max])
                
                if city:
                    query += " AND city LIKE ?"
                    params.append(f"%{city}%")
                
                query += " ORDER BY RANDOM() LIMIT ?"
                params.append(limit)
                
                cursor = await db.execute(query, params)
                rows = await cursor.fetchall()
                result = [dict(row) for row in rows]
                

                
                return result
        except Exception as e:
            print(f"Qidirishda xatolik: {e}")
            return []

    async def add_like(self, liker_id: int, liked_id: int) -> bool:
        """Like qo'shish"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                await db.execute("""
                    INSERT OR IGNORE INTO likes (liker_id, liked_id)
                    VALUES (?, ?)
                """, (liker_id, liked_id))
                await db.commit()
                return True
        except Exception as e:
            print(f"Like qo'shishda xatolik: {e}")
            return False

    async def check_mutual_like(self, user1_id: int, user2_id: int) -> bool:
        """Mutual like tekshirish"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                cursor = await db.execute("""
                    SELECT COUNT(*) FROM likes 
                    WHERE (liker_id = ? AND liked_id = ?) 
                    OR (liker_id = ? AND liked_id = ?)
                """, (user1_id, user2_id, user2_id, user1_id))
                
                count = await cursor.fetchone()
                
                if count[0] >= 2:  # Ikkala tomon ham like qilgan
                    # Match yaratish
                    await self.create_match(user1_id, user2_id)
                    return True
                return False
        except Exception as e:
            print(f"Mutual like tekshirishda xatolik: {e}")
            return False

    async def create_match(self, user1_id: int, user2_id: int) -> bool:
        """Match yaratish"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                # Kichik ID ni birinchi qo'yamiz
                if user1_id > user2_id:
                    user1_id, user2_id = user2_id, user1_id
                
                await db.execute("""
                    INSERT OR IGNORE INTO matches (user1_id, user2_id)
                    VALUES (?, ?)
                """, (user1_id, user2_id))
                await db.commit()
                return True
        except Exception as e:
            print(f"Match yaratishda xatolik: {e}")
            return False

    async def get_user_matches(self, user_id: int) -> List[Dict]:
        """Foydalanuvchi matchlarini olish"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                db.row_factory = aiosqlite.Row
                cursor = await db.execute("""
                    SELECT m.*, 
                           CASE 
                               WHEN m.user1_id = ? THEN u2.name 
                               ELSE u1.name 
                           END as match_name,
                           CASE 
                               WHEN m.user1_id = ? THEN u2.user_id 
                               ELSE u1.user_id 
                           END as match_user_id,
                           CASE 
                               WHEN m.user1_id = ? THEN u2.photo_id 
                               ELSE u1.photo_id 
                           END as match_photo_id
                    FROM matches m
                    JOIN users u1 ON m.user1_id = u1.user_id
                    JOIN users u2 ON m.user2_id = u2.user_id
                    WHERE m.user1_id = ? OR m.user2_id = ?
                    ORDER BY m.created_at DESC
                """, (user_id, user_id, user_id, user_id, user_id))
                
                rows = await cursor.fetchall()
                return [dict(row) for row in rows]
        except Exception as e:
            print(f"Matchlarni olishda xatolik: {e}")
            return []

    async def get_user_stats(self, user_id: int) -> Dict:
        """Foydalanuvchi statistikasi"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                # Berilgan likelar
                cursor = await db.execute(
                    "SELECT COUNT(*) FROM likes WHERE liker_id = ?", (user_id,)
                )
                given_likes = (await cursor.fetchone())[0]
                
                # Olingan likelar
                cursor = await db.execute(
                    "SELECT COUNT(*) FROM likes WHERE liked_id = ?", (user_id,)
                )
                received_likes = (await cursor.fetchone())[0]
                
                # Matchlar
                cursor = await db.execute(
                    "SELECT COUNT(*) FROM matches WHERE user1_id = ? OR user2_id = ?",
                    (user_id, user_id)
                )
                matches = (await cursor.fetchone())[0]
                
                return {
                    'given_likes': given_likes,
                    'received_likes': received_likes,
                    'matches': matches
                }
        except Exception as e:
            print(f"Statistika olishda xatolik: {e}")
            return {'given_likes': 0, 'received_likes': 0, 'matches': 0}

    async def get_random_users(self, current_user_id: int, limit: int = 5) -> List[Dict]:
        """Tasodifiy foydalanuvchilarni olish"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                db.row_factory = aiosqlite.Row
                # Foydalanuvchilarni qidirish (matchlarni chiqarib)
                cursor = await db.execute("""
                    SELECT * FROM users 
                    WHERE user_id != ? AND is_active = 1
                    AND user_id NOT IN (
                        SELECT CASE WHEN user1_id = ? THEN user2_id ELSE user1_id END 
                        FROM matches WHERE user1_id = ? OR user2_id = ?
                    )
                    ORDER BY RANDOM() LIMIT ?
                """, (current_user_id, current_user_id, current_user_id, current_user_id, limit))
                
                rows = await cursor.fetchall()
                result = [dict(row) for row in rows]
                

                
                return result
        except Exception as e:
            print(f"Tasodifiy foydalanuvchilar olishda xatolik: {e}")
            return []

    async def get_users_by_city(self, current_user_id: int, city: str, limit: int = 10) -> List[Dict]:
        """Shahar bo'yicha foydalanuvchilarni qidirish"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                db.row_factory = aiosqlite.Row
                cursor = await db.execute("""
                    SELECT * FROM users 
                    WHERE user_id != ? AND city = ? AND is_active = 1
                    ORDER BY RANDOM() LIMIT ?
                """, (current_user_id, city, limit))
                
                rows = await cursor.fetchall()
                return [dict(row) for row in rows]
        except Exception as e:
            print(f"Shahar bo'yicha qidirishda xatolik: {e}")
            return []
    
    async def remove_match(self, user1_id: int, user2_id: int) -> bool:
        """Matchni o'chirish"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                await db.execute("""
                    DELETE FROM matches 
                    WHERE (user1_id = ? AND user2_id = ?) OR (user1_id = ? AND user2_id = ?)
                """, (user1_id, user2_id, user2_id, user1_id))
                await db.commit()
                return True
        except Exception as e:
            print(f"Match o'chirishda xatolik: {e}")
            return False
    
    async def add_complaint(self, reporter_id: int, reported_id: int, reason: str) -> bool:
        """Shikoyat qo'shish"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                await db.execute("""
                    INSERT INTO complaints (reporter_id, reported_id, reason)
                    VALUES (?, ?, ?)
                """, (reporter_id, reported_id, reason))
                await db.commit()
                return True
        except Exception as e:
            print(f"Shikoyat qo'shishda xatolik: {e}")
            return False
    
    async def get_complaint_count(self, user_id: int) -> int:
        """Foydalanuvchiga qarshi shikoyatlar sonini olish"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                cursor = await db.execute(
                    "SELECT COUNT(*) FROM complaints WHERE reported_id = ?", (user_id,)
                )
                count = (await cursor.fetchone())[0]
                return count
        except Exception as e:
            print(f"Shikoyat sonini olishda xatolik: {e}")
            return 0
    
    async def block_user(self, user_id: int) -> bool:
        """Foydalanuvchini bloklash"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                await db.execute(
                    "UPDATE users SET is_active = 0 WHERE user_id = ?", (user_id,)
                )
                await db.commit()
                return True
        except Exception as e:
            print(f"Foydalanuvchini bloklashda xatolik: {e}")
            return False
    
    async def delete_user(self, user_id: int) -> bool:
        """Foydalanuvchini to'liq o'chirish"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                # Foydalanuvchi ma'lumotlarini o'chirish
                await db.execute("DELETE FROM users WHERE user_id = ?", (user_id,))
                # Likelarni o'chirish
                await db.execute("DELETE FROM likes WHERE liker_id = ? OR liked_id = ?", (user_id, user_id))
                # Matchlarni o'chirish
                await db.execute("DELETE FROM matches WHERE user1_id = ? OR user2_id = ?", (user_id, user_id))
                # Shikoyatlarni o'chirish
                await db.execute("DELETE FROM complaints WHERE reporter_id = ? OR reported_id = ?", (user_id, user_id))
                await db.commit()
                return True
        except Exception as e:
            print(f"Foydalanuvchini o'chirishda xatolik: {e}")
            return False
    
    async def get_admin_stats(self) -> Dict:
        """Admin statistikasi"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                stats = {}
                
                # Jami foydalanuvchilar
                cursor = await db.execute("SELECT COUNT(*) FROM users")
                stats['total_users'] = (await cursor.fetchone())[0]
                
                # Faol foydalanuvchilar
                cursor = await db.execute("SELECT COUNT(*) FROM users WHERE is_active = 1")
                stats['active_users'] = (await cursor.fetchone())[0]
                
                # Bloklangan foydalanuvchilar
                cursor = await db.execute("SELECT COUNT(*) FROM users WHERE is_active = 0")
                stats['blocked_users'] = (await cursor.fetchone())[0]
                
                # Premium foydalanuvchilar
                cursor = await db.execute("SELECT COUNT(*) FROM users WHERE is_premium = 1")
                stats['premium_users'] = (await cursor.fetchone())[0]
                
                # Jami matchlar
                cursor = await db.execute("SELECT COUNT(*) FROM matches")
                stats['total_matches'] = (await cursor.fetchone())[0]
                
                # Jami likelar
                cursor = await db.execute("SELECT COUNT(*) FROM likes")
                stats['total_likes'] = (await cursor.fetchone())[0]
                
                # Jami shikoyatlar
                cursor = await db.execute("SELECT COUNT(*) FROM complaints")
                stats['total_complaints'] = (await cursor.fetchone())[0]
                
                return stats
        except Exception as e:
            print(f"Statistika olishda xatolik: {e}")
            return {}
    
    async def get_all_active_users(self) -> List[Dict]:
        """Barcha faol foydalanuvchilar"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                db.row_factory = aiosqlite.Row
                cursor = await db.execute("SELECT user_id FROM users WHERE is_active = 1")
                rows = await cursor.fetchall()
                return [dict(row) for row in rows]
        except Exception as e:
            print(f"Foydalanuvchilarni olishda xatolik: {e}")
            return []
    
    async def get_recent_users(self, limit: int = 10) -> List[Dict]:
        """So'nggi foydalanuvchilar"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                db.row_factory = aiosqlite.Row
                cursor = await db.execute(
                    "SELECT user_id, name, is_active, is_premium FROM users ORDER BY created_at DESC LIMIT ?", 
                    (limit,)
                )
                rows = await cursor.fetchall()
                return [dict(row) for row in rows]
        except Exception as e:
            print(f"So'nggi foydalanuvchilarni olishda xatolik: {e}")
            return []
    
    async def clear_complaints(self, user_id: int) -> bool:
        """Foydalanuvchi shikoyatlarini tozalash"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                await db.execute("DELETE FROM complaints WHERE reported_id = ?", (user_id,))
                await db.commit()
                return True
        except Exception as e:
            print(f"Shikoyatlarni tozalashda xatolik: {e}")
            return False
    
    async def add_required_channel(self, username: str) -> bool:
        """Majburiy kanal qo'shish"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                await db.execute(
                    "INSERT OR IGNORE INTO required_channels (username) VALUES (?)", 
                    (username,)
                )
                await db.commit()
                return True
        except Exception as e:
            print(f"Kanal qo'shishda xatolik: {e}")
            return False
    
    async def get_required_channels(self) -> List[Dict]:
        """Majburiy kanallar ro'yxati"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                db.row_factory = aiosqlite.Row
                cursor = await db.execute("SELECT * FROM required_channels ORDER BY created_at")
                rows = await cursor.fetchall()
                return [dict(row) for row in rows]
        except Exception as e:
            print(f"Kanallarni olishda xatolik: {e}")
            return []
    
    async def remove_required_channel(self, channel_id: int) -> bool:
        """Majburiy kanalni o'chirish"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                await db.execute("DELETE FROM required_channels WHERE id = ?", (channel_id,))
                await db.commit()
                return True
        except Exception as e:
            print(f"Kanalni o'chirishda xatolik: {e}")
            return False
    
    async def check_user_subscriptions(self, user_id: int, bot) -> List[str]:
        """Foydalanuvchi obunalarini tekshirish"""
        try:
            channels = await self.get_required_channels()
            not_subscribed = []
            
            for channel in channels:
                try:
                    member = await bot.get_chat_member(channel['username'], user_id)
                    if member.status in ['left', 'kicked']:
                        not_subscribed.append(channel['username'])
                except:
                    not_subscribed.append(channel['username'])
            
            return not_subscribed
        except Exception as e:
            print(f"Obuna tekshirishda xatolik: {e}")
            return []