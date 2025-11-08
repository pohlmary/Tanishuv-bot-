# 💕 Tanishuv Bot

Python va SQLite yordamida yaratilgan to'liq funksional tanishuv bot.

## 🚀 Xususiyatlar

- ✅ To'liq foydalanuvchi ro'yxatdan o'tishi (ism, yosh, jins, shahar, qiziqishlar, media)
- 🔍 Jins va yosh bo'yicha qidiruv
- ❤️ Like/Dislike tizimi
- 🎯 Match va chat tizimi
- 💬 To'liq chat funksiyasi (matn, rasm, ovoz, video)
- 👥 Do'stlik tizimi
- 🚫 Shikoyat va bloklash tizimi
- 💎 Premium obuna (kunlik qidiruv limiti)
- 📢 Majburiy kanal obunasi
- 👨‍💼 To'liq admin panel
- 📊 Statistika va broadcasting
- 📱 Responsive klaviaturalar
- 🗄️ SQLite ma'lumotlar bazasi

## 📋 Talablar

- Python 3.8+
- aiogram 3.15.0
- aiosqlite 0.19.0

## 🛠️ O'rnatish

1. Repozitoriyani klonlash:
```bash
git clone <repository_url>
cd Tanishingendi
```

2. Kerakli kutubxonalarni o'rnatish:
```bash
pip install -r requirements.txt
```

3. Bot tokenini sozlash:
- `config.py` faylida `BOT_TOKEN` ni o'zgartiring
- Yoki environment variable sifatida o'rnating:
```bash
export BOT_TOKEN="your_bot_token_here"
```

## 🚀 Ishga tushirish

```bash
python main.py
```

## 📁 Fayl tuzilishi

```
Tanishingendi/
├── main.py              # Asosiy fayl
├── database.py          # Ma'lumotlar bazasi
├── config.py            # Konfiguratsiya
├── keyboards.py         # Klaviaturalar
├── requirements.txt     # Kutubxonalar
├── handlers/            # Handler fayllari
│   ├── __init__.py
│   ├── user_handlers.py
│   ├── search_handlers.py
│   ├── chat_handlers.py
│   └── admin_handlers.py
└── README.md           # Bu fayl
```

## 🎯 Foydalanish

### Foydalanuvchilar uchun:
1. `/start` - Botni ishga tushirish
2. Majburiy kanallarga obuna bo'lish
3. Ro'yxatdan o'tish:
   - Ism (avtomatik Telegram ismidan olinadi)
   - Yosh (16-80)
   - Jins tanlash
   - Shahar kiriting
   - Qiziqishlar yozing
   - Media yuklang (rasm/ovoz/video)

4. Asosiy funksiyalar:
   - 👤 **Profil** - Profil ko'rish va tahrirlash
   - 🔍 **Qidiruv** - Foydalanuvchilarni qidirish (3 bepul/kun)
   - 💬 **Chatlar** - Matchlar va do'stlar bilan suhbat

### Admin uchun:
- `/admin` - Admin panelga kirish
- Foydalanuvchilarni boshqarish
- Statistika ko'rish
- Broadcasting
- Kanal boshqaruvi
- Premium boshqaruvi

## 💎 Premium xususiyatlari

- Cheksiz qidiruv
- Premium badge
- Qo'shimcha funksiyalar

## 🛡️ Xavfsizlik va moderatsiya

- Avtomatik bloklash (3 shikoyatdan keyin)
- Shikoyat tizimi
- Admin nazorati
- Majburiy kanal obunasi

## 🔧 Kengaytirish

Bot oson kengaytirilishi uchun modulli tuzilmada yaratilgan:

- Yangi handlerlar `handlers/` papkasiga qo'shiladi
- Yangi klaviaturalar `keyboards.py` ga qo'shiladi
- Ma'lumotlar bazasi metodlari `database.py` da
- Konfiguratsiya `config.py` da

## 📊 Ma'lumotlar bazasi

SQLite ma'lumotlar bazasi quyidagi jadvallarni o'z ichiga oladi:

- `users` - Foydalanuvchi ma'lumotlari
- `likes` - Like/dislike ma'lumotlari
- `matches` - Match ma'lumotlari
- `messages` - Chat xabarlari
- `complaints` - Shikoyatlar
- `required_channels` - Majburiy kanallar

## ⚙️ Sozlash

1. `config.py` da admin ID larini o'rnating
2. Premium narxlarini sozlang
3. Majburiy kanallarni qo'shing
4. Bot tokenini environment variable sifatida o'rnating

## 🔄 Yangilanishlar

- v2.0: To'liq chat tizimi qo'shildi
- v2.1: Premium obuna va admin panel
- v2.2: Majburiy kanal obunasi
- v2.3: Media qo'llab-quvvatlash
- v2.4: Moderatsiya tizimi

## 🤝 Hissa qo'shish

1. Fork qiling
2. Feature branch yarating
3. O'zgarishlarni commit qiling
4. Pull request yuboring

## 📞 Qo'llab-quvvatlash

Savollar uchun admin bilan bog'laning.

## 📄 Litsenziya

MIT License