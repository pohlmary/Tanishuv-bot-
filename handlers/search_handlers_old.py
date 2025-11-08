from aiogram import Router, F, Bot
from aiogram.types import CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from database import Database
from keyboards import main_menu, gender_keyboard, settings_menu

router = Router()
db = Database()

class Search(StatesGroup):
    gender = State()



@router.callback_query(F.data == "male")
async def process_male_search(callback: CallbackQuery, state: FSMContext):
    users = await db.search_users(callback.from_user.id, "male")
    
    if users:
        user = users[0]
        profile_text = (
            f"👤 {user['name']}, {user['age']} yosh\n"
            f"🏙 {user['city']}\n"
            f"💭 {user['interests']}"
        )
        
        like_dislike_kb = InlineKeyboardMarkup(inline_keyboard=[
            [
                InlineKeyboardButton(text="❤️ Yoqdi", callback_data=f"like_{user['user_id']}"),
                InlineKeyboardButton(text="👎 Keyingisi", callback_data="next_male")
            ],
            [InlineKeyboardButton(text="🔙 Orqaga", callback_data="back_menu")]
        ])
        
        await callback.message.edit_text(
            profile_text,
            reply_markup=like_dislike_kb
        )
    else:
        await callback.message.edit_text(
            "🔍 Erkaklar qidirilmoqda...",
            reply_markup=main_menu()
        )
    
    await state.clear()
    await callback.answer()

@router.callback_query(F.data == "female")
async def process_female_search(callback: CallbackQuery, state: FSMContext):
    users = await db.search_users(callback.from_user.id, "female")
    
    if users:
        user = users[0]
        profile_text = (
            f"👤 {user['name']}, {user['age']} yosh\n"
            f"🏙 {user['city']}\n"
            f"💭 {user['interests']}"
        )
        
        like_dislike_kb = InlineKeyboardMarkup(inline_keyboard=[
            [
                InlineKeyboardButton(text="❤️ Yoqdi", callback_data=f"like_{user['user_id']}"),
                InlineKeyboardButton(text="👎 Keyingisi", callback_data="next_female")
            ],
            [InlineKeyboardButton(text="🔙 Orqaga", callback_data="back_menu")]
        ])
        
        await callback.message.edit_text(
            profile_text,
            reply_markup=like_dislike_kb
        )
    else:
        await callback.message.edit_text(
            "🔍 Ayollar qidirilmoqda...",
            reply_markup=main_menu()
        )
    
    await state.clear()
    await callback.answer()

@router.callback_query(F.data.startswith("like_"))
async def process_like(callback: CallbackQuery):
    import asyncio
    
    liked_user_id = int(callback.data.split("_")[1])
    liker_id = callback.from_user.id
    
    await db.add_like(liker_id, liked_user_id)
    
    # Demo foydalanuvchi ekanligini tekshirish
    is_demo_user = (1001 <= liked_user_id <= 1006) or (2001 <= liked_user_id <= 2006)
    
    if is_demo_user:
        # Demo foydalanuvchi uchun avtomatik like qaytarish
        await asyncio.sleep(2)  # 2 soniya kutish
        await db.add_like(liked_user_id, liker_id)
        
        # Match yaratish
        await db.create_match(liker_id, liked_user_id)
        
        # Match bo'ldi
        liker = await db.get_user(liker_id)
        liked = await db.get_user(liked_user_id)
        
        # Match klaviaturasi
        match_kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text=f"💬 {liked['name']} bilan suhbat", callback_data=f"chat_{liked_user_id}")],
            [InlineKeyboardButton(text="🔙 Asosiy menyu", callback_data="back_menu")]
        ])
        
        try:
            await callback.message.edit_text(
                f"🎉 Match! {liked['name']} sizni ham yoqtirdi!\n"
                f"💕 Endi suhbatlashishingiz mumkin!",
                reply_markup=match_kb
            )
        except:
            await callback.message.answer(
                f"🎉 Match! {liked['name']} sizni ham yoqtirdi!\n"
                f"💕 Endi suhbatlashishingiz mumkin!",
                reply_markup=match_kb
            )
    else:
        # Haqiqiy foydalanuvchi uchun
        if await db.check_mutual_like(liker_id, liked_user_id):
            liker = await db.get_user(liker_id)
            liked = await db.get_user(liked_user_id)
            
            # Match xabari
            bot: Bot = callback.bot
            match_text = f"🎉 Yangi match!\n{liker['name']} siz bilan tanishmoqchi!\nBog'lanish: @{liker['username'] or 'Noma\'lum'}"
            
            try:
                await bot.send_message(liked_user_id, match_text)
            except:
                pass
            
            try:
                await callback.message.edit_text(
                    f"🎉 Match! {liked['name']} bilan bog'laning: @{liked['username'] or 'Noma\'lum'}",
                    reply_markup=main_menu()
                )
            except:
                await callback.message.answer(
                    f"🎉 Match! {liked['name']} bilan bog'laning: @{liked['username'] or 'Noma\'lum'}",
                    reply_markup=main_menu()
                )
        else:
            try:
                await callback.message.edit_text(
                    "❤️ Like yuborildi!\nAgar u ham sizni yoqtirsa, match bo'lasiz!",
                    reply_markup=main_menu()
                )
            except:
                await callback.message.answer(
                    "❤️ Like yuborildi!\nAgar u ham sizni yoqtirsa, match bo'lasiz!",
                    reply_markup=main_menu()
                )
    
    await callback.answer()

@router.callback_query(F.data.startswith("next_"))
async def process_next(callback: CallbackQuery):
    gender = callback.data.split("_")[1]
    users = await db.search_users(callback.from_user.id, gender)
    
    if users:
        user = users[0]
        profile_text = (
            f"👤 {user['name']}, {user['age']} yosh\n"
            f"🏙 {user['city']}\n"
            f"💭 {user['interests']}"
        )
        
        like_dislike_kb = InlineKeyboardMarkup(inline_keyboard=[
            [
                InlineKeyboardButton(text="❤️ Yoqdi", callback_data=f"like_{user['user_id']}"),
                InlineKeyboardButton(text="👎 Keyingisi", callback_data=f"next_{gender}")
            ],
            [InlineKeyboardButton(text="🔙 Orqaga", callback_data="back_menu")]
        ])
        
        try:
            await callback.message.edit_text(
                profile_text,
                reply_markup=like_dislike_kb
            )
        except:
            await callback.message.answer(
                profile_text,
                reply_markup=like_dislike_kb
            )
    else:
        try:
            await callback.message.edit_text(
                "🔍 Yangi foydalanuvchilar qidirilmoqda...\n"
                "Biroz kuting yoki boshqa jinsni tanlang!",
                reply_markup=main_menu()
            )
        except:
            await callback.message.answer(
                "🔍 Yangi foydalanuvchilar qidirilmoqda...\n"
                "Biroz kuting yoki boshqa jinsni tanlang!",
                reply_markup=main_menu()
            )
    
    await callback.answer()

@router.callback_query(F.data == "matches")
async def show_matches(callback: CallbackQuery, state: FSMContext):
    matches = await db.get_user_matches(callback.from_user.id)
    
    if matches:
        # State ni tozalash va yangi ma'lumotlar saqlash
        await state.update_data(matches=matches, current_match_page=0)
        
        match_text = f"💕 **Sizning do'stlaringiz ({len(matches)}):**\n\n"
        
        # Do'stlar ismlarini inline tugma qilish
        match_buttons = []
        for match in matches:
            match_buttons.append([
                InlineKeyboardButton(
                    text=f"👤 {match['match_name']}", 
                    callback_data=f"view_friend_{match['match_user_id']}"
                )
            ])
        
        # Qo'shimcha tugmalar
        extra_buttons = [
            [InlineKeyboardButton(text="🔄 Yangilash", callback_data="matches")],
            [InlineKeyboardButton(text="🔙 Orqaga", callback_data="back_menu")]
        ]
        
        match_buttons.extend(extra_buttons)
        match_kb = InlineKeyboardMarkup(inline_keyboard=match_buttons)
        
        try:
            await callback.message.edit_text(
                match_text,
                reply_markup=match_kb,
                parse_mode="Markdown"
            )
        except:
            await callback.message.answer(
                match_text,
                reply_markup=match_kb,
                parse_mode="Markdown"
            )
    else:
        no_match_kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🔍 Qidiruv boshlash", callback_data="search")],
            [InlineKeyboardButton(text="🎆 Tasodifiy tanishuv", callback_data="random")],
            [InlineKeyboardButton(text="🔙 Orqaga", callback_data="back_menu")]
        ])
        
        try:
            await callback.message.edit_text(
                "😔 **Hozircha do'stlaringiz yo'q**\n\n"
                "🎆 Qidiruv qiling va yangi odamlar bilan tanishing!",
                reply_markup=no_match_kb,
                parse_mode="Markdown"
            )
        except:
            await callback.message.answer(
                "😔 **Hozircha do'stlaringiz yo'q**\n\n"
                "🎆 Qidiruv qiling va yangi odamlar bilan tanishing!",
                reply_markup=no_match_kb,
                parse_mode="Markdown"
            )
    
    await callback.answer()

@router.callback_query(F.data.startswith("view_friend_"))
async def view_friend_profile(callback: CallbackQuery, state: FSMContext):
    friend_id = int(callback.data.split("_")[2])
    friend = await db.get_user(friend_id)
    
    if friend:
        profile_text = (
            f"👤 **{friend['name']}**, {friend['age']} yosh\n"
            f"🏙 **Shahar:** {friend['city']}\n"
            f"💭 **Qiziqishlar:** {friend['interests']}\n\n"
            f"💕 Siz bilan do'st bo'lgan!"
        )
        
        profile_kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text=f"💬 {friend['name']} bilan suhbat", callback_data=f"chat_{friend_id}")],
            [InlineKeyboardButton(text="🔙 Do'stlar ro'yxati", callback_data="matches")]
        ])
        
        try:
            await callback.message.edit_text(
                profile_text,
                reply_markup=profile_kb,
                parse_mode="Markdown"
            )
        except:
            await callback.message.answer(
                profile_text,
                reply_markup=profile_kb,
                parse_mode="Markdown"
            )
    
    await callback.answer()

@router.callback_query(F.data == "messages")
async def show_messages(callback: CallbackQuery):
    try:
        await callback.message.edit_text(
            "💬 **Xabarlar bo'limi**\n\n"
            "Bu funksiya hozirda ishlab chiqilmoqda...\n"
            "Matchlaringiz bilan bog'lanish uchun ularning username ini ko'ring.",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="🔙 Orqaga", callback_data="back_menu")]
            ]),
            parse_mode="Markdown"
        )
    except:
        await callback.message.answer(
            "💬 **Xabarlar bo'limi**\n\n"
            "Bu funksiya hozirda ishlab chiqilmoqda...\n"
            "Matchlaringiz bilan bog'lanish uchun ularning username ini ko'ring.",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="🔙 Orqaga", callback_data="back_menu")]
            ]),
            parse_mode="Markdown"
        )
    await callback.answer()



@router.callback_query(F.data == "random")
async def random_search(callback: CallbackQuery, state: FSMContext):
    # Foydalanuvchi ma'lumotlarini olish
    data = await state.get_data()
    viewed_users = data.get('viewed_users', [])
    current_index = data.get('current_index', -1)
    daily_searches = data.get('daily_searches', 0)
    
    # Bugungi sanani tekshirish va yangilash
    import datetime
    today = datetime.date.today().isoformat()
    last_search_date = data.get('last_search_date', '')
    
    if last_search_date != today:
        daily_searches = 0
        await state.update_data(daily_searches=0, last_search_date=today)
    
    # Yangi qidiruv
    if current_index == -1 or current_index >= len(viewed_users) - 1:
        # Premium limit tekshirish (3 qidiruv tugagandan keyin)
        if daily_searches >= 3:
            premium_kb = InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="💳 Premium obuna (5 ming som)", url="https://t.me/pohlmary")],
                [InlineKeyboardButton(text="🔙 Orqaga", callback_data="back_menu")]
            ])
            
            try:
                await callback.message.edit_text(
                    "🚫 **Kunlik limit tugadi!**\n\n"
                    "💳 Premium obuna uchun adminga yozing:\n"
                    "@pohlmary\n\n"
                    "💰 Narxi: 5 ming som\n"
                    "✨ Premium bilan cheksiz qidiruv!",
                    reply_markup=premium_kb,
                    parse_mode="Markdown"
                )
            except:
                await callback.message.answer(
                    "🚫 **Kunlik limit tugadi!**\n\n"
                    "💳 Premium obuna uchun adminga yozing:\n"
                    "@pohlmary\n\n"
                    "💰 Narxi: 5 ming som\n"
                    "✨ Premium bilan cheksiz qidiruv!",
                    reply_markup=premium_kb,
                    parse_mode="Markdown"
                )
            await callback.answer()
            return
        
        # Yangi foydalanuvchi qidirish
        users = await db.get_random_users(callback.from_user.id, 1)
        if users:
            viewed_users.append(users[0])
            current_index = len(viewed_users) - 1
            daily_searches += 1
            await state.update_data(
                viewed_users=viewed_users, 
                current_index=current_index,
                daily_searches=daily_searches
            )
    
    if viewed_users and current_index < len(viewed_users):
        user = viewed_users[current_index]
        profile_text = (
            f"🎆 **Tasodifiy tanishuv**\n\n"
            f"👤 {user['name']}, {user['age']} yosh\n"
            f"🏙 {user['city']}\n"
            f"💭 {user['interests']}\n\n"
            f"📊 Bugun: {daily_searches}/3 qidiruv"
        )
        
        # Tugmalar
        buttons = []
        
        # Birinchi qator - Like va Keyingisi
        first_row = [InlineKeyboardButton(text="❤️ Yoqdi", callback_data=f"like_{user['user_id']}")]
        if current_index < len(viewed_users) - 1 or daily_searches < 3:
            first_row.append(InlineKeyboardButton(text="➡️ Keyingisi", callback_data="next_user"))
        buttons.append(first_row)
        
        # Ikkinchi qator - Orqaga
        if current_index > 0:
            buttons.append([InlineKeyboardButton(text="⬅️ Orqaga", callback_data="prev_user")])
        
        # Uchinchi qator - Asosiy menyu
        buttons.append([InlineKeyboardButton(text="🔙 Asosiy menyu", callback_data="back_menu")])
        
        random_kb = InlineKeyboardMarkup(inline_keyboard=buttons)
        
        try:
            await callback.message.edit_text(
                profile_text,
                reply_markup=random_kb,
                parse_mode="Markdown"
            )
        except:
            await callback.message.answer(
                profile_text,
                reply_markup=random_kb,
                parse_mode="Markdown"
            )
    else:
        try:
            await callback.message.edit_text(
                "🎆 Yangi do'stlar qidirilmoqda...\n"
                "Biroz sabr qiling!",
                reply_markup=main_menu()
            )
        except:
            await callback.message.answer(
                "🎆 Yangi do'stlar qidirilmoqda...\n"
                "Biroz sabr qiling!",
                reply_markup=main_menu()
            )
    
    await callback.answer()

@router.callback_query(F.data == "next_user")
async def next_user(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    viewed_users = data.get('viewed_users', [])
    current_index = data.get('current_index', 0)
    daily_searches = data.get('daily_searches', 0)
    
    # Keyingisi
    if current_index < len(viewed_users) - 1:
        current_index += 1
        await state.update_data(current_index=current_index)
    else:
        # Yangi qidiruv limit tekshirish
        if daily_searches >= 3:
            premium_kb = InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="💳 Premium obuna (5 ming som)", url="https://t.me/pohlmary")],
                [InlineKeyboardButton(text="🔙 Orqaga", callback_data="back_menu")]
            ])
            
            await callback.message.edit_text(
                "🚫 **Kunlik limit tugadi!**\n\n"
                "💳 Premium obuna uchun adminga yozing:\n"
                "@pohlmary\n\n"
                "💰 Narxi: 5 ming som\n"
                "✨ Premium bilan cheksiz qidiruv!",
                reply_markup=premium_kb,
                parse_mode="Markdown"
            )
            await callback.answer()
            return
        
        users = await db.get_random_users(callback.from_user.id, 1)
        if users:
            viewed_users.append(users[0])
            current_index = len(viewed_users) - 1
            daily_searches += 1
            await state.update_data(
                viewed_users=viewed_users,
                current_index=current_index,
                daily_searches=daily_searches
            )
    
    # Foydalanuvchini ko'rsatish
    await show_current_user(callback, state)

@router.callback_query(F.data == "prev_user")
async def prev_user(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    current_index = data.get('current_index', 0)
    
    if current_index > 0:
        current_index -= 1
        await state.update_data(current_index=current_index)
        await show_current_user(callback, state)
    
    await callback.answer()

async def show_current_user(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    viewed_users = data.get('viewed_users', [])
    current_index = data.get('current_index', 0)
    daily_searches = data.get('daily_searches', 0)
    
    if viewed_users and current_index < len(viewed_users):
        user = viewed_users[current_index]
        profile_text = (
            f"🎆 **Tasodifiy tanishuv**\n\n"
            f"👤 {user['name']}, {user['age']} yosh\n"
            f"🏙 {user['city']}\n"
            f"💭 {user['interests']}\n\n"
            f"📊 Bugun: {daily_searches}/3 qidiruv"
        )
        
        # Tugmalar
        buttons = []
        
        # Birinchi qator - Like va Keyingisi
        first_row = [InlineKeyboardButton(text="❤️ Yoqdi", callback_data=f"like_{user['user_id']}")]
        if current_index < len(viewed_users) - 1 or daily_searches < 3:
            first_row.append(InlineKeyboardButton(text="➡️ Keyingisi", callback_data="next_user"))
        buttons.append(first_row)
        
        # Ikkinchi qator - Orqaga
        if current_index > 0:
            buttons.append([InlineKeyboardButton(text="⬅️ Orqaga", callback_data="prev_user")])
        
        # Uchinchi qator - Asosiy menyu
        buttons.append([InlineKeyboardButton(text="🔙 Asosiy menyu", callback_data="back_menu")])
        
        random_kb = InlineKeyboardMarkup(inline_keyboard=buttons)
        
        await callback.message.edit_text(
            profile_text,
            reply_markup=random_kb,
            parse_mode="Markdown"
        )