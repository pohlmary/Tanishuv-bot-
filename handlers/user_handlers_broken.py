from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import CommandStart, Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from database import Database
from keyboards import main_menu, gender_keyboard, profile_actions, cities_keyboard

router = Router()
db = Database()

class Registration(StatesGroup):
    age = State()
    city = State()
    interests = State()
    photo = State()
    gender = State()

@router.message(CommandStart())
async def start_handler(message: Message, state: FSMContext):
    user_id = message.from_user.id
    user = await db.get_user(user_id)
    
    if user:
        await message.answer(
            f"👋 **Xush kelibsiz, {user['name']}!**\n\n"
            f"🎆 Yangi tanishuvlar uchun quyidagi tugmalardan foydalaning:",
            reply_markup=main_menu(),
            parse_mode="Markdown"
        )
    else:
        # Telegram ismini avtomatik olish
        telegram_name = message.from_user.first_name or "Foydalanuvchi"
        if message.from_user.last_name:
            telegram_name += f" {message.from_user.last_name}"
        
        await state.update_data(name=telegram_name)
        await message.answer(
            f"🌟 Tanishuv botiga xush kelibsiz, {telegram_name}!\n\n"
            "Yoshingizni kiriting (16-80):"
        )
        await state.set_state(Registration.age)

@router.message(Registration.age)
async def process_age(message: Message, state: FSMContext):
    try:
        age = int(message.text)
        if age < 16 or age > 80:
            await message.answer("Yosh 16-80 oralig'ida bo'lishi kerak!")
            return
        
        await state.update_data(age=age)
        await message.answer("Jinsingizni tanlang:", reply_markup=gender_keyboard())
        await state.set_state(Registration.gender)
    except ValueError:
        await message.answer("Iltimos, raqam kiriting!")

@router.callback_query(F.data.in_(["male", "female"]))
async def process_gender(callback: CallbackQuery, state: FSMContext):
    current_state = await state.get_state()
    if current_state == Registration.gender:
        await state.update_data(gender=callback.data)
        try:
            await callback.message.edit_text(
                "Shaharingizni tanlang:", 
                reply_markup=cities_keyboard()
            )
        except:
            await callback.message.answer(
                "Shaharingizni tanlang:", 
                reply_markup=cities_keyboard()
            )
        await state.set_state(Registration.city)
    await callback.answer()

@router.callback_query(F.data.startswith("city_"))
async def process_city_callback(callback: CallbackQuery, state: FSMContext):
    current_state = await state.get_state()
    if current_state == Registration.city:
        city = callback.data.replace("city_", "")
        await state.update_data(city=city)
        try:
            await callback.message.edit_text("Qiziqishlaringiz haqida yozing:")
        except:
            await callback.message.answer("Qiziqishlaringiz haqida yozing:")
        await state.set_state(Registration.interests)
    await callback.answer()

@router.message(Registration.city)
async def process_city(message: Message, state: FSMContext):
    await state.update_data(city=message.text)
    await message.answer("Qiziqishlaringiz haqida yozing:")
    await state.set_state(Registration.interests)

@router.message(Registration.interests)
async def process_interests(message: Message, state: FSMContext):
    await state.update_data(interests=message.text)
    
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    photo_kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📸 Telegramdagi rasmim", callback_data="use_profile_photo")],
        [InlineKeyboardButton(text="📷 Yangi rasm yuklash", callback_data="upload_new_photo")]
    ])
    
    song_lyrics = (
        "🎤 **Ovozingizni yuboring!**\n\n"
        "Quyidagi qo'shiq matnini aytib ovozli xabar yuboring:\n\n"
        "🎵 *Hayotimga yangi sahifa ochib kirib kelding\n"
        "Sevgidan ko'ngli qolgan yigitni ko'nglini olding\n"
        "Sohtalik yo'q senda aslo, so'zlaringni ros sevdim\n"
        "Yolg'on ekan avvalgisi, buni afsus kech bildim\n"
        "Dildagi dardimga davosan, chin muhabbatga arsiysan\n"
        "O'tmishimni unutdim, hasta ko'nglimga malhamsan*\n\n"
        "Yoki rasmingizni yuboring:"
    )
    
    await message.answer(
        song_lyrics,
        reply_markup=photo_kb,
        parse_mode="Markdown"
    )
    await state.set_state(Registration.photo)

@router.callback_query(F.data == "use_profile_photo")
async def use_profile_photo(callback: CallbackQuery, state: FSMContext):
    try:
        user_photos = await callback.bot.get_user_profile_photos(callback.from_user.id, limit=1)
        if user_photos.photos:
            photo_id = user_photos.photos[0][-1].file_id
            await complete_registration(callback, state, photo_id)
        else:
            try:
                await callback.message.edit_text(
                    "❌ Telegram profilingizda rasm yo'q.\n"
                    "Iltimos, yangi rasm yuboring:"
                )
            except:
                await callback.message.answer(
                    "❌ Telegram profilingizda rasm yo'q.\n"
                    "Iltimos, yangi rasm yuboring:"
                )
    except Exception as e:
        try:
            await callback.message.edit_text(
                "❌ Profil rasmini olishda xatolik.\n"
                "Iltimos, yangi rasm yuboring:"
            )
        except:
            await callback.message.answer(
                "❌ Profil rasmini olishda xatolik.\n"
                "Iltimos, yangi rasm yuboring:"
            )
    await callback.answer()

@router.callback_query(F.data == "upload_new_photo")
async def upload_new_photo(callback: CallbackQuery):
    try:
        await callback.message.edit_text("📷 Yangi rasmingizni yuboring:")
    except:
        await callback.message.answer("📷 Yangi rasmingizni yuboring:")
    await callback.answer()

@router.message(Registration.photo, F.photo)
async def process_photo(message: Message, state: FSMContext):
    photo_id = message.photo[-1].file_id
    await complete_registration(message, state, photo_id)

@router.message(Registration.photo, F.voice)
async def process_voice(message: Message, state: FSMContext):
    voice_id = message.voice.file_id
    await complete_registration(message, state, voice_id)

@router.message(Registration.photo, F.video)
async def process_video(message: Message, state: FSMContext):
    video_id = message.video.file_id
    await complete_registration(message, state, video_id)

@router.message(Registration.photo, F.video_note)
async def process_video_note(message: Message, state: FSMContext):
    video_note_id = message.video_note.file_id
    await complete_registration(message, state, video_note_id)

async def complete_registration(message_or_callback, state: FSMContext, photo_id: str):
    data = await state.get_data()
    
    user_data = {
        'user_id': message_or_callback.from_user.id,
        'username': message_or_callback.from_user.username,
        'name': data['name'],
        'age': data['age'],
        'city': data['city'],
        'interests': data['interests'],
        'photo_id': photo_id,
        'gender': data['gender']
    }
    
    await db.create_user(user_data)
    await state.clear()
    
    if hasattr(message_or_callback, 'message'):
        # Callback
        await message_or_callback.message.answer(
            "✅ Ro'yxatdan o'tish muvaffaqiyatli yakunlandi!\n"
            "Endi tanishishni boshlashingiz mumkin!",
            reply_markup=main_menu()
        )
    else:
        # Message
        await message_or_callback.answer(
            "✅ Ro'yxatdan o'tish muvaffaqiyatli yakunlandi!\n"
            "Endi tanishishni boshlashingiz mumkin!",
            reply_markup=main_menu()
        )

@router.callback_query(F.data == "profile")
async def show_profile(callback: CallbackQuery):
    user = await db.get_user(callback.from_user.id)
    if user:
        stats = await db.get_user_stats(callback.from_user.id)
        
        profile_text = (
            f"👤 **Profil ma'lumotlari**\n\n"
            f"📝 Ism: {user['name']}\n"
            f"🎂 Yosh: {user['age']}\n"
            f"👫 Jins: {'Erkak' if user['gender'] == 'male' else 'Ayol'}\n"
            f"🏙 Shahar: {user['city']}\n"
            f"💭 Qiziqishlar: {user['interests']}\n\n"
            f"📊 **Statistika:**\n"
            f"❤️ Berilgan likelar: {stats['given_likes']}\n"
            f"💕 Olingan likelar: {stats['received_likes']}\n"
            f"🎯 Matchlar: {stats['matches']}"
        )
        
        # Agar haqiqiy rasm bo'lsa
        if user['photo_id'] and user['photo_id'] != 'NO_PHOTO':
            try:
                await callback.message.delete()
            except:
                pass
            
            await callback.message.answer_photo(
                photo=user['photo_id'],
                caption=profile_text,
                reply_markup=profile_actions(),
                parse_mode="Markdown"
            )
        else:
            # Rasm yo'q bo'lsa matn
            try:
                await callback.message.edit_text(
                    profile_text,
                    reply_markup=profile_actions(),
                    parse_mode="Markdown"
                )
            except:
                await callback.message.answer(
                    profile_text,
                    reply_markup=profile_actions(),
                    parse_mode="Markdown"
                )
    await callback.answer()

@router.callback_query(F.data == "back_menu")
async def back_to_menu(callback: CallbackQuery):
    # Agar profil rasmli xabar bo'lsa, uni o'chirish
    if callback.message.photo:
        try:
            await callback.message.delete()
            await callback.message.answer(
                "🏠 **Asosiy menyu**\n\n"
                "🎆 **Odamlarni qidirish** - Jins tanlang va tanishing\n"
                "💕 **Mening do'stlarim** - Sizning matchlaringiz\n"
                "👤 **Mening profilim** - O'z ma'lumotlaringiz",
                reply_markup=main_menu(),
                parse_mode="Markdown"
            )
        except:
            await callback.message.answer(
                "🏠 **Asosiy menyu**\n\n"
                "🎆 **Odamlarni qidirish** - Jins tanlang va tanishing\n"
                "💕 **Mening do'stlarim** - Sizning matchlaringiz\n"
                "👤 **Mening profilim** - O'z ma'lumotlaringiz",
                reply_markup=main_menu(),
                parse_mode="Markdown"
            )
    else:
        # Oddiy matn xabar bo'lsa, edit qilish
        try:
            await callback.message.edit_text(
                "🏠 **Asosiy menyu**\n\n"
                "🎆 **Odamlarni qidirish** - Jins tanlang va tanishing\n"
                "💕 **Mening do'stlarim** - Sizning matchlaringiz\n"
                "👤 **Mening profilim** - O'z ma'lumotlaringiz",
                reply_markup=main_menu(),
                parse_mode="Markdown"
            )
        except:
            await callback.message.answer(
                "🏠 **Asosiy menyu**\n\n"
                "🎆 **Odamlarni qidirish** - Jins tanlang va tanishing\n"
                "💕 **Mening do'stlarim** - Sizning matchlaringiz\n"
                "👤 **Mening profilim** - O'z ma'lumotlaringiz",
                reply_markup=main_menu(),
                parse_mode="Markdown"
            )
    await callback.answer()allback.message.answer_photo(
                photo=user['photo_id'],
                caption=profile_text,
                reply_markup=profile_actions(),
                parse_mode="Markdown"
            )
        else:
            # Rasm yo'q bo'lsa matn
            try:
                await callback.message.edit_text(
                    profile_text,
                    reply_markup=profile_actions(),
                    parse_mode="Markdown"
                )
            except:
                await callback.message.answer(
                    profile_text,
                    reply_markup=profile_actions(),
                    parse_mode="Markdown"
                )
    await callback.answer()

@router.callback_query(F.data == "back_menu")
async def back_to_menu(callback: CallbackQuery):
    # Agar profil rasmli xabar bo'lsa, uni o'chirish
    if callback.message.photo:
        try:
            await callback.message.delete()
            await callback.message.answer(
                "🏠 **Asosiy menyu**\n\n"
                "🎆 **Odamlarni qidirish** - Jins tanlang va tanishing\n"
                "💕 **Mening do'stlarim** - Sizning matchlaringiz\n"
                "👤 **Mening profilim** - O'z ma'lumotlaringiz",
                reply_markup=main_menu(),
                parse_mode="Markdown"
            )
        except:
            await callback.message.answer(
                "🏠 **Asosiy menyu**\n\n"
                "🎆 **Odamlarni qidirish** - Jins tanlang va tanishing\n"
                "💕 **Mening do'stlarim** - Sizning matchlaringiz\n"
                "👤 **Mening profilim** - O'z ma'lumotlaringiz",
                reply_markup=main_menu(),
                parse_mode="Markdown"
            )
    else:
        # Oddiy matn xabar bo'lsa, edit qilish
        try:
            await callback.message.edit_text(
                "🏠 **Asosiy menyu**\n\n"
                "🎆 **Odamlarni qidirish** - Jins tanlang va tanishing\n"
                "💕 **Mening do'stlarim** - Sizning matchlaringiz\n"
                "👤 **Mening profilim** - O'z ma'lumotlaringiz",
                reply_markup=main_menu(),
                parse_mode="Markdown"
            )
        except:
            await callback.message.answer(
                "🏠 **Asosiy menyu**\n\n"
                "🎆 **Odamlarni qidirish** - Jins tanlang va tanishing\n"
                "💕 **Mening do'stlarim** - Sizning matchlaringiz\n"
                "👤 **Mening profilim** - O'z ma'lumotlaringiz",
                reply_markup=main_menu(),
                parse_mode="Markdown"
            )
    await callback.answer()