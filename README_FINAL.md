# 🎉 Tanishuv Bot - Tayyor Loyha

## ✅ Tayyor funksiyalar:

### 👥 **Foydalanuvchi tizimi:**
- Ro'yxatdan o'tish (ism, yosh, jins, shahar, qiziqishlar, media)
- Profil ko'rish va tahrirlash
- Profil o'chirish

### 🔍 **Qidiruv tizimi:**
- Tasodifiy qidiruv
- Jins bo'yicha qidiruv
- Kunlik 3 ta qidiruv limiti (premium uchun cheksiz)

### 💕 **Like va Match tizimi:**
- Like yuborish
- Like qabul qilish/rad etish (sabab bilan)
- Avtomatik match yaratish
- Do'stlar ro'yxati

### 💬 **Chat tizimi:**
- Ikki tomonlama xabar almashish
- Media yuborish (rasm, ovoz, video)
- Javob berish tizimi

### 👑 **Premium tizimi:**
- Kunlik qidiruv limiti
- Premium obuna (admin orqali)
- Cheksiz qidiruv imkoniyati

### 🔧 **Admin panel:**
- `/admin` - Admin panelni ochish
- Premium berish
- Foydalanuvchilarni blokdan chiqarish
- Bot statistikasi
- Barcha foydalanuvchilarga xabar yuborish
- Majburiy obuna kanallar boshqaruvi

### 📺 **Majburiy obuna:**
- Bir nechta kanal qo'shish
- Avtomatik obuna tekshirish
- Bot admin huquqi tekshirish

### ⚠️ **Shikoyat tizimi:**
- Foydalanuvchilarga shikoyat yuborish
- 3 ta shikoyat = avtomatik blok
- Dostlikni uzish

## 🚀 Ishga tushirish:

### 1. Bot yaratish:
- @BotFather ga `/newbot` yuboring
- Bot nomini kiriting
- Bot tokenini oling

### 2. Konfiguratsiya:
```bash
# Bot tokenini o'rnating
export BOT_TOKEN="your_bot_token_here"

# Yoki config.py da to'g'ridan-to'g'ri o'zgartiring
BOT_TOKEN = "your_bot_token_here"
```

### 3. Admin ID o'rnatish:
- Telegram da @userinfobot ga `/start` yuboring
- O'z ID ingizni oling
- `config.py` da `ADMIN_IDS` ga qo'shing:
```python
ADMIN_IDS = [your_telegram_id_here]
```

### 4. Botni ishga tushirish:
```bash
python main.py
```

## 📋 Admin funksiyalari:

### `/admin` - Admin panel
- 👑 Premium berish
- 🔓 Blokdan chiqarish  
- 📊 Statistika
- 📢 Xabar yuborish
- 📺 Majburiy obuna
- 👥 Foydalanuvchilar

### Majburiy obuna o'rnatish:
1. Kanalingizni yarating
2. Botni kanalga admin qiling
3. Admin panelda "Majburiy obuna" > "Kanal qo'shish"
4. Kanal username ini kiriting (@channel_name)

## 🎯 Foydalanish:

### Foydalanuvchilar uchun:
1. `/start` - Botni boshlash
2. Majburiy kanallarga obuna bo'lish
3. Ro'yxatdan o'tish
4. Qidiruv va tanishuv

### Asosiy tugmalar:
- 🎆 **Odamlarni qidirish** - Tasodifiy tanishuv
- 💕 **Mening do'stlarim** - Match bo'lgan odamlar
- 👤 **Mening profilim** - Profil va sozlamalar

## 🔒 Xavfsizlik:
- Ma'lumotlar SQLite bazasida saqlanadi
- Shikoyat tizimi mavjud
- Admin nazorati
- Majburiy obuna himoyasi

## 📈 Kengaytirish imkoniyatlari:
- To'lov tizimi qo'shish
- Geo-lokatsiya qidiruvi
- Video chat
- Guruh chat
- Reklama tizimi

---

**Bot tayyor va ishlatishga yaroqli!** 🎉

Muammolar bo'lsa admin bilan bog'laning: @pohlmary