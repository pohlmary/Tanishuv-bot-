import asyncio
import logging
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery
from aiogram.filters import CommandStart, Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from database import Database

# Bot token
BOT_TOKEN = "YOUR_BOT_TOKEN_HERE"

# Logging
logging.basicConfig(level=logging.INFO)

# Bot va Dispatcher
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()
db = Database()

# States
class Registration(StatesGroup):
    name = State()
    age = State()
    city = State()
    interests = State()
    photo = State()

class Search(StatesGroup):
    gender = State()
    age_range = State()

# Keyboards
def main_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="👤 Profil", callback_data="profile")],
        [InlineKeyboardButton(text="🔍 Qidiruv", callback_data="search")],
        [InlineKeyboardButton(text="💬 Xabarlar", callback_data="messages")],
        [InlineKeyboardButton(text="⚙️ Sozlamalar", callback_data="settings")]
    ])

def gender_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="👨 Erkak", callback_data="male")],
        [InlineKeyboardButton(text="👩 Ayol", callback_data="female")]
    ])

def profile_actions():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✏️ Tahrirlash", callback_data="edit_profile")],
        [InlineKeyboardButton(text="🔙 Orqaga", callback_data="back_menu")]
    ])

# Handlers
@dp.message(CommandStart())
async def start_handler(message: Message):
    user_id = message.from_user.id
    user = await db.get_user(user_id)
    
    if user:
        await message.answer(
            f"Xush kelibsiz, {user['name']}! 👋",
            reply_markup=main_menu()
        )
    else:
        await message.answer(
            "Tanishuv botiga xush kelibsiz! 💕\n"
            "Ro'yxatdan o'tish uchun ismingizni kiriting:",
        )
        await Registration.name.set()

@dp.message(Registration.name)
async def process_name(message: Message, state: FSMContext):
    await state.update_data(name=message.text)
    await message.answer("Yoshingizni kiriting:")
    await Registration.age.set()

@dp.message(Registration.age)
async def process_age(message: Message, state: FSMContext):
    try:
        age = int(message.text)
        if age < 16 or age > 80:
            await message.answer("Yosh 16-80 oralig'ida bo'lishi kerak!")
            return
        
        await state.update_data(age=age)
        await message.answer("Shaharingizni kiriting:")
        await Registration.city.set()
    except ValueError:
        await message.answer("Iltimos, raqam kiriting!")

@dp.message(Registration.city)
async def process_city(message: Message, state: FSMContext):
    await state.update_data(city=message.text)
    await message.answer("Qiziqishlaringiz haqida yozing:")
    await Registration.interests.set()

@dp.message(Registration.interests)
async def process_interests(message: Message, state: FSMContext):
    await state.update_data(interests=message.text)
    await message.answer("Rasmingizni yuboring:")
    await Registration.photo.set()

@dp.message(Registration.photo, F.photo)
async def process_photo(message: Message, state: FSMContext):
    data = await state.get_data()
    photo_id = message.photo[-1].file_id
    
    user_data = {
        'user_id': message.from_user.id,
        'username': message.from_user.username,
        'name': data['name'],
        'age': data['age'],
        'city': data['city'],
        'interests': data['interests'],
        'photo_id': photo_id,
        'gender': None
    }
    
    await db.create_user(user_data)
    await state.clear()
    
    await message.answer(
        "Ro'yxatdan o'tish muvaffaqiyatli yakunlandi! ✅",
        reply_markup=main_menu()
    )

# Callback handlers
@dp.callback_query(F.data == "profile")
async def show_profile(callback: CallbackQuery):
    user = await db.get_user(callback.from_user.id)
    if user:
        profile_text = (
            f"👤 **Profil ma'lumotlari**\n\n"
            f"📝 Ism: {user['name']}\n"
            f"🎂 Yosh: {user['age']}\n"
            f"🏙 Shahar: {user['city']}\n"
            f"💭 Qiziqishlar: {user['interests']}"
        )
        
        await callback.message.answer_photo(
            photo=user['photo_id'],
            caption=profile_text,
            reply_markup=profile_actions(),
            parse_mode="Markdown"
        )
    await callback.answer()

@dp.callback_query(F.data == "search")
async def start_search(callback: CallbackQuery, state: FSMContext):
    await callback.message.answer(
        "Kimni qidiryapsiz?",
        reply_markup=gender_keyboard()
    )
    await Search.gender.set()
    await callback.answer()

@dp.callback_query(F.data.in_(["male", "female"]))
async def process_gender_search(callback: CallbackQuery, state: FSMContext):
    gender = callback.data
    users = await db.search_users(callback.from_user.id, gender)
    
    if users:
        user = users[0]  # Birinchi topilgan foydalanuvchi
        profile_text = (
            f"👤 {user['name']}, {user['age']} yosh\n"
            f"🏙 {user['city']}\n"
            f"💭 {user['interests']}"
        )
        
        like_dislike_kb = InlineKeyboardMarkup(inline_keyboard=[
            [
                InlineKeyboardButton(text="❤️ Yoqdi", callback_data=f"like_{user['user_id']}"),
                InlineKeyboardButton(text="👎 Yoqmadi", callback_data=f"dislike_{user['user_id']}")
            ],
            [InlineKeyboardButton(text="🔙 Orqaga", callback_data="back_menu")]
        ])
        
        await callback.message.answer_photo(
            photo=user['photo_id'],
            caption=profile_text,
            reply_markup=like_dislike_kb
        )
    else:
        await callback.message.answer(
            "Hozircha mos foydalanuvchilar topilmadi 😔",
            reply_markup=main_menu()
        )
    
    await state.clear()
    await callback.answer()

@dp.callback_query(F.data.startswith("like_"))
async def process_like(callback: CallbackQuery):
    liked_user_id = int(callback.data.split("_")[1])
    liker_id = callback.from_user.id
    
    # Like qo'shish
    await db.add_like(liker_id, liked_user_id)
    
    # Mutual like tekshirish
    if await db.check_mutual_like(liker_id, liked_user_id):
        # Match!
        liker = await db.get_user(liker_id)
        liked = await db.get_user(liked_user_id)
        
        # Har ikkisiga xabar yuborish
        match_text = f"🎉 Yangi match! {liker['name']} bilan bog'laning: @{liker['username']}"
        await bot.send_message(liked_user_id, match_text)
        
        match_text = f"🎉 Yangi match! {liked['name']} bilan bog'laning: @{liked['username']}"
        await callback.message.answer(match_text)
    else:
        await callback.message.answer("Like yuborildi! ❤️")
    
    await callback.answer()

@dp.callback_query(F.data.startswith("dislike_"))
async def process_dislike(callback: CallbackQuery):
    await callback.message.answer("Keyingisini ko'ramiz! 👀")
    await callback.answer()

@dp.callback_query(F.data == "back_menu")
async def back_to_menu(callback: CallbackQuery):
    await callback.message.answer(
        "Asosiy menyu:",
        reply_markup=main_menu()
    )
    await callback.answer()

async def main():
    await db.init_db()
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())