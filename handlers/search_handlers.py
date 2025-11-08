from aiogram import Router, F, Bot
from aiogram.types import CallbackQuery, Message, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from database import Database
from keyboards import main_menu, gender_keyboard, settings_menu

router = Router()
db = Database()

class Search(StatesGroup):
    gender = State()

class RejectReason(StatesGroup):
    reason = State()

class ReplyState(StatesGroup):
    replying = State()

class ComplaintState(StatesGroup):
    reason = State()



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
    
    # Haqiqiy foydalanuvchi uchun like xabari yuborish
    bot: Bot = callback.bot
    liker = await db.get_user(liker_id)
    
    # Like xabari yuborish
    like_text = f"❤️ **Yangi like!**\n{liker['name']} sizni yoqtirdi!\n\n👤 Yosh: {liker['age']}\n🏙 Shahar: {liker['city']}\n💭 Qiziqishlar: {liker['interests']}"
    
    # Like qabul qilish tugmalari
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    like_kb = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="❤️ Qabul qilish", callback_data=f"accept_like_{liker_id}"),
            InlineKeyboardButton(text="❌ Rad etish", callback_data=f"reject_like_{liker_id}")
        ]
    ])
    
    # Media bilan yuborish
    try:
        if liker['photo_id'] and liker['photo_id'] != 'NO_PHOTO':
            if liker['photo_id'].startswith('AgACAgIAA'):  # Photo
                await bot.send_photo(
                    liked_user_id, 
                    photo=liker['photo_id'],
                    caption=like_text,
                    reply_markup=like_kb,
                    parse_mode="Markdown"
                )
            elif liker['photo_id'].startswith('AwACAgIAA'):  # Voice
                await bot.send_voice(
                    liked_user_id,
                    voice=liker['photo_id'],
                    caption=like_text,
                    reply_markup=like_kb,
                    parse_mode="Markdown"
                )
            elif liker['photo_id'].startswith('BAACAgIAA'):  # Video
                await bot.send_video(
                    liked_user_id,
                    video=liker['photo_id'],
                    caption=like_text,
                    reply_markup=like_kb,
                    parse_mode="Markdown"
                )
            else:
                await bot.send_message(
                    liked_user_id, 
                    like_text, 
                    reply_markup=like_kb,
                    parse_mode="Markdown"
                )
        else:
            await bot.send_message(
                liked_user_id, 
                like_text, 
                reply_markup=like_kb,
                parse_mode="Markdown"
            )
    except:
        pass
    
    # Mutual like tekshirish - match xabari yubormaslik
    if await db.check_mutual_like(liker_id, liked_user_id):
        # Match yaratiladi lekin xabar yuborilmaydi
        pass
    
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
            [
                InlineKeyboardButton(text="❌ Dostlikni uzish", callback_data=f"remove_friend_{friend_id}"),
                InlineKeyboardButton(text="⚠️ Shikoyat", callback_data=f"report_user_{friend_id}")
            ],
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

@router.callback_query(F.data.startswith("accept_like_"))
async def accept_like(callback: CallbackQuery, state: FSMContext):
    liker_id = int(callback.data.split("_")[2])
    liked_id = callback.from_user.id
    
    # Like qo'shish
    await db.add_like(liked_id, liker_id)
    
    # Match yaratish
    await db.create_match(liked_id, liker_id)
    
    # Liker ga match xabari yubormaslik - faqat like kelganda xabar keladi
    
    # Chat boshlash
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    chat_kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔚 Suhbatni tugatish", callback_data="end_chat")],
        [InlineKeyboardButton(text="🔙 Orqaga", callback_data="back_menu")]
    ])
    
    # Chat state o'rnatish
    from handlers.chat_handlers import ChatState
    liker_user = await db.get_user(liker_id)
    await state.update_data(chat_partner_id=liker_id, chat_partner_name=liker_user['name'])
    await state.set_state(ChatState.chatting)
    
    # Eski xabarni o'chirish va yangi yuborish
    try:
        await callback.message.delete()
    except:
        pass
    
    await callback.message.answer(
        f"❤️ **Like qabul qilindi!**\n"
        f"🎉 Match yaratildi!\n\n"
        f"💬 **{liker_user['name']} bilan suhbat**\n\n"
        f"Birinchi xabaringizni yuboring:",
        reply_markup=chat_kb,
        parse_mode="Markdown"
    )
    
    await callback.answer()

@router.callback_query(F.data.startswith("reject_like_"))
async def reject_like(callback: CallbackQuery, state: FSMContext):
    liker_id = int(callback.data.split("_")[2])
    await state.update_data(rejected_user_id=liker_id)
    
    # Eski xabarni o'chirish va yangi yuborish
    try:
        await callback.message.delete()
    except:
        pass
    
    await callback.message.answer(
        "❌ **Like rad etish**\n\n"
        "Rad etish sababini yozing:"
    )
    
    await state.set_state(RejectReason.reason)
    await callback.answer()

@router.message(RejectReason.reason)
async def process_reject_reason(message: Message, state: FSMContext):
    data = await state.get_data()
    rejected_user_id = data.get('rejected_user_id')
    reason = message.text
    
    # Rad etilgan foydalanuvchiga xabar yuborish
    bot = message.bot
    rejector = await db.get_user(message.from_user.id)
    
    reject_text = f"❌ **Like rad etildi**\n\n"
    reject_text += f"{rejector['name']} sizning like'ingizni rad etdi.\n\n"
    reject_text += f"💬 **Sabab:** {reason}"
    
    try:
        await bot.send_message(rejected_user_id, reject_text, parse_mode="Markdown")
    except:
        pass
    
    # Rad etuvchiga tasdiqlash
    await message.answer(
        "✅ **Like rad etildi!**\n"
        "Sabab bilan birga yuborildi."
    )
    
    await state.clear()

@router.callback_query(F.data == "end_chat")
async def end_chat(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    
    try:
        await callback.message.edit_text(
            "🔚 Suhbat tugatildi.\n"
            "Yangi tanishuvlar uchun qidiruv qiling!",
            reply_markup=main_menu()
        )
    except:
        await callback.message.answer(
            "🔚 Suhbat tugatildi.\n"
            "Yangi tanishuvlar uchun qidiruv qiling!",
            reply_markup=main_menu()
        )
    
    await callback.answer()

# Chat handlers
from handlers.chat_handlers import ChatState

@router.message(ChatState.chatting, F.text)
async def process_chat_text_in_search(message: Message, state: FSMContext):
    data = await state.get_data()
    partner_id = data.get('chat_partner_id')
    partner_name = data.get('chat_partner_name')
    
    # Foydalanuvchi xabarini ko'rsatish
    await message.answer(
        f"✅ **Sizning xabaringiz:**\n{message.text}\n\n"
        f"📤 {partner_name}ga yuborildi...",
        parse_mode="Markdown"
    )
    
    # Haqiqiy foydalanuvchiga xabar yuborish
    bot = message.bot
    sender = await db.get_user(message.from_user.id)
    
    chat_text = f"💬 **{sender['name']}dan xabar:**\n{message.text}"
    
    # Javob berish tugmasi
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    reply_kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="💬 Javob berish", callback_data=f"reply_to_{message.from_user.id}")]
    ])
    
    try:
        await bot.send_message(partner_id, chat_text, reply_markup=reply_kb, parse_mode="Markdown")
    except:
        await message.answer(
            f"📨 Xabar {partner_name}ga yuborildi!\n"
            f"Javobini kutib turing..."
        )

@router.message(ChatState.chatting, F.photo)
async def process_chat_photo_in_search(message: Message, state: FSMContext):
    data = await state.get_data()
    partner_id = data.get('chat_partner_id')
    partner_name = data.get('chat_partner_name')
    
    await message.answer(
        f"✅ **Rasm yuborildi** 📷\n"
        f"📤 {partner_name}ga yuborildi..."
    )
    
    # Haqiqiy foydalanuvchiga rasm yuborish
    bot = message.bot
    sender = await db.get_user(message.from_user.id)
    
    try:
        await bot.send_photo(
            partner_id,
            photo=message.photo[-1].file_id,
            caption=f"📷 **{sender['name']}dan rasm**"
        )
    except:
        pass

@router.callback_query(F.data.startswith("remove_friend_"))
async def remove_friend(callback: CallbackQuery):
    friend_id = int(callback.data.split("_")[2])
    user_id = callback.from_user.id
    
    # Matchni o'chirish
    success = await db.remove_match(user_id, friend_id)
    
    if success:
        try:
            await callback.message.edit_text(
                "❌ **Dostlik uzildi**\n\n"
                "Do'stlik muvaffaqiyatli uzildi.",
                reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                    [InlineKeyboardButton(text="🔙 Do'stlar ro'yxati", callback_data="matches")]
                ])
            )
        except:
            await callback.message.answer(
                "❌ **Dostlik uzildi**\n\n"
                "Do'stlik muvaffaqiyatli uzildi."
            )
    
    await callback.answer()

@router.callback_query(F.data.startswith("report_user_"))
async def report_user(callback: CallbackQuery, state: FSMContext):
    reported_id = int(callback.data.split("_")[2])
    reported_user = await db.get_user(reported_id)
    
    await state.update_data(reported_id=reported_id, reported_name=reported_user['name'])
    await state.set_state(ComplaintState.reason)
    
    try:
        await callback.message.edit_text(
            f"⚠️ **{reported_user['name']} ga shikoyat**\n\n"
            f"Shikoyat sababini yozing:"
        )
    except:
        await callback.message.answer(
            f"⚠️ **{reported_user['name']} ga shikoyat**\n\n"
            f"Shikoyat sababini yozing:"
        )
    
    await callback.answer()

@router.message(ComplaintState.reason)
async def process_complaint(message: Message, state: FSMContext):
    data = await state.get_data()
    reported_id = data.get('reported_id')
    reported_name = data.get('reported_name')
    reason = message.text
    
    # Shikoyat qo'shish
    await db.add_complaint(message.from_user.id, reported_id, reason)
    
    # Dostlikni avtomatik uzish
    await db.remove_match(message.from_user.id, reported_id)
    
    # Shikoyatlar sonini tekshirish
    complaint_count = await db.get_complaint_count(reported_id)
    
    # Foydalanuvchiga xabar yuborish
    bot = message.bot
    reporter = await db.get_user(message.from_user.id)
    
    complaint_text = f"⚠️ **Sizga shikoyat keldi**\n\n"
    complaint_text += f"{reporter['name']} sizga shikoyat yubordi.\n\n"
    complaint_text += f"💬 **Sabab:** {reason}\n\n"
    complaint_text += f"📊 **Jami shikoyatlar:** {complaint_count}/3"
    
    if complaint_count >= 3:
        # 3 ta shikoyat bo'lsa bloklash
        await db.block_user(reported_id)
        complaint_text += f"\n\n🚫 **Siz botdan bloklangansiz!**\n"
        complaint_text += f"Chiqish uchun adminga yozing: @pohlmary"
    
    try:
        await bot.send_message(reported_id, complaint_text, parse_mode="Markdown")
    except:
        pass
    
    # Shikoyat yuboruvchiga tasdiqlash
    if complaint_count >= 3:
        await message.answer(
            f"✅ **Shikoyat yuborildi!**\n"
            f"{reported_name} 3 ta shikoyat olgani uchun botdan bloklandi."
        )
    else:
        await message.answer(
            f"✅ **Shikoyat yuborildi!**\n"
            f"{reported_name} ga shikoyatingiz yetkazildi."
        )
    
    await state.clear()

@router.callback_query(F.data.startswith("reply_to_"))
async def start_reply(callback: CallbackQuery, state: FSMContext):
    reply_to_id = int(callback.data.split("_")[2])
    reply_to_user = await db.get_user(reply_to_id)
    
    await state.update_data(reply_to_id=reply_to_id, reply_to_name=reply_to_user['name'])
    await state.set_state(ReplyState.replying)
    
    try:
        await callback.message.edit_text(
            f"💬 **{reply_to_user['name']} ga javob berish**\n\n"
            f"Xabaringizni yozing:"
        )
    except:
        await callback.message.answer(
            f"💬 **{reply_to_user['name']} ga javob berish**\n\n"
            f"Xabaringizni yozing:"
        )
    
    await callback.answer()

@router.message(ReplyState.replying)
async def process_reply(message: Message, state: FSMContext):
    data = await state.get_data()
    reply_to_id = data.get('reply_to_id')
    reply_to_name = data.get('reply_to_name')
    
    # Javob yuborish
    bot = message.bot
    sender = await db.get_user(message.from_user.id)
    
    reply_text = f"💬 **{sender['name']}dan javob:**\n{message.text}"
    
    # Javob berish tugmasi
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    reply_kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="💬 Javob berish", callback_data=f"reply_to_{message.from_user.id}")]
    ])
    
    try:
        await bot.send_message(reply_to_id, reply_text, reply_markup=reply_kb, parse_mode="Markdown")
        await message.answer(
            f"✅ **Javob yuborildi!**\n"
            f"{reply_to_name} ga javobingiz yetkazildi."
        )
    except:
        await message.answer(
            f"❌ Javob yuborishda xatolik yuz berdi."
        )
    
    await state.clear()