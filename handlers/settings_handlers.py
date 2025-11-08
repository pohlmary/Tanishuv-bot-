from aiogram import Router, F
from aiogram.types import CallbackQuery, Message
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from database import Database
from keyboards import main_menu, settings_menu, confirm_delete, edit_profile_menu, cities_keyboard, gender_keyboard

router = Router()
db = Database()

class EditProfile(StatesGroup):
    edit_name = State()
    edit_age = State()
    edit_city = State()
    edit_interests = State()
    edit_photo = State()

@router.callback_query(F.data == "edit_profile")
async def show_edit_menu(callback: CallbackQuery):
    try:
        await callback.message.edit_text(
            "✏️ **Profilni tahrirlash**\n\n"
            "Qaysi ma'lumotni o'zgartirmoqchisiz?",
            reply_markup=edit_profile_menu(),
            parse_mode="Markdown"
        )
    except:
        await callback.message.answer(
            "✏️ **Profilni tahrirlash**\n\n"
            "Qaysi ma'lumotni o'zgartirmoqchisiz?",
            reply_markup=edit_profile_menu(),
            parse_mode="Markdown"
        )
    await callback.answer()

@router.callback_query(F.data == "edit_name")
async def edit_name(callback: CallbackQuery, state: FSMContext):
    await callback.message.answer("Yangi ismingizni kiriting:")
    await state.set_state(EditProfile.edit_name)
    await callback.answer()

@router.message(EditProfile.edit_name)
async def process_edit_name(message: Message, state: FSMContext):
    await db.update_user(message.from_user.id, "name", message.text)
    await message.answer(
        f"✅ Ism '{message.text}' ga o'zgartirildi!",
        reply_markup=main_menu()
    )
    await state.clear()

@router.callback_query(F.data == "edit_age")
async def edit_age(callback: CallbackQuery, state: FSMContext):
    await callback.message.answer("Yangi yoshingizni kiriting (16-80):")
    await state.set_state(EditProfile.edit_age)
    await callback.answer()

@router.message(EditProfile.edit_age)
async def process_edit_age(message: Message, state: FSMContext):
    try:
        age = int(message.text)
        if age < 16 or age > 80:
            await message.answer("Yosh 16-80 oralig'ida bo'lishi kerak!")
            return
        
        await db.update_user(message.from_user.id, "age", age)
        await message.answer(
            f"✅ Yosh {age} ga o'zgartirildi!",
            reply_markup=main_menu()
        )
        await state.clear()
    except ValueError:
        await message.answer("Iltimos, raqam kiriting!")

@router.callback_query(F.data == "edit_city")
async def edit_city(callback: CallbackQuery, state: FSMContext):
    await callback.message.answer(
        "Yangi shaharingizni tanlang:",
        reply_markup=cities_keyboard()
    )
    await state.set_state(EditProfile.edit_city)
    await callback.answer()

@router.callback_query(F.data.startswith("city_"))
async def process_edit_city(callback: CallbackQuery, state: FSMContext):
    current_state = await state.get_state()
    if current_state == EditProfile.edit_city:
        city = callback.data.replace("city_", "")
        await db.update_user(callback.from_user.id, "city", city)
        await callback.message.answer(
            f"✅ Shahar '{city}' ga o'zgartirildi!",
            reply_markup=main_menu()
        )
        await state.clear()
    await callback.answer()

@router.callback_query(F.data == "edit_interests")
async def edit_interests(callback: CallbackQuery, state: FSMContext):
    await callback.message.answer("Yangi qiziqishlaringizni yozing:")
    await state.set_state(EditProfile.edit_interests)
    await callback.answer()

@router.message(EditProfile.edit_interests)
async def process_edit_interests(message: Message, state: FSMContext):
    await db.update_user(message.from_user.id, "interests", message.text)
    await message.answer(
        "✅ Qiziqishlar o'zgartirildi!",
        reply_markup=main_menu()
    )
    await state.clear()

@router.callback_query(F.data == "edit_photo")
async def edit_photo(callback: CallbackQuery, state: FSMContext):
    await callback.message.answer("Yangi rasmingizni yuboring:")
    await state.set_state(EditProfile.edit_photo)
    await callback.answer()

@router.message(EditProfile.edit_photo, F.photo)
async def process_edit_photo(message: Message, state: FSMContext):
    photo_id = message.photo[-1].file_id
    await db.update_user(message.from_user.id, "photo_id", photo_id)
    await message.answer(
        "✅ Rasm o'zgartirildi!",
        reply_markup=main_menu()
    )
    await state.clear()

@router.callback_query(F.data == "notifications")
async def notifications_settings(callback: CallbackQuery):
    try:
        await callback.message.edit_text(
            "🔔 **Bildirishnomalar**\n\n"
            "Hozircha barcha bildirishnomalar yoqilgan.\n"
            "Kelajakda sozlash imkoniyati qo'shiladi.",
            reply_markup=settings_menu(),
            parse_mode="Markdown"
        )
    except:
        await callback.message.answer(
            "🔔 **Bildirishnomalar**\n\n"
            "Hozircha barcha bildirishnomalar yoqilgan.\n"
            "Kelajakda sozlash imkoniyati qo'shiladi.",
            reply_markup=settings_menu(),
            parse_mode="Markdown"
        )
    await callback.answer()

@router.callback_query(F.data == "privacy")
async def privacy_settings(callback: CallbackQuery):
    try:
        await callback.message.edit_text(
            "🔒 **Maxfiylik sozlamalari**\n\n"
            "• Profilingiz faqat ro'yxatdan o'tgan foydalanuvchilarga ko'rinadi\n"
            "• Ma'lumotlaringiz xavfsiz saqlanadi\n"
            "• Istalgan vaqt profilni o'chirishingiz mumkin",
            reply_markup=settings_menu(),
            parse_mode="Markdown"
        )
    except:
        await callback.message.answer(
            "🔒 **Maxfiylik sozlamalari**\n\n"
            "• Profilingiz faqat ro'yxatdan o'tgan foydalanuvchilarga ko'rinadi\n"
            "• Ma'lumotlaringiz xavfsiz saqlanadi\n"
            "• Istalgan vaqt profilni o'chirishingiz mumkin",
            reply_markup=settings_menu(),
            parse_mode="Markdown"
        )
    await callback.answer()

@router.callback_query(F.data == "delete_profile")
async def delete_profile_confirm(callback: CallbackQuery):
    try:
        await callback.message.edit_text(
            "⚠️ **Profilni o'chirish**\n\n"
            "Haqiqatan ham profilingizni o'chirmoqchimisiz?\n"
            "Bu amal qaytarib bo'lmaydi!",
            reply_markup=confirm_delete(),
            parse_mode="Markdown"
        )
    except:
        await callback.message.answer(
            "⚠️ **Profilni o'chirish**\n\n"
            "Haqiqatan ham profilingizni o'chirmoqchimisiz?\n"
            "Bu amal qaytarib bo'lmaydi!",
            reply_markup=confirm_delete(),
            parse_mode="Markdown"
        )
    await callback.answer()

@router.callback_query(F.data == "confirm_delete")
async def confirm_delete_profile(callback: CallbackQuery):
    # Foydalanuvchini faolsiz qilish
    await db.update_user(callback.from_user.id, "is_active", 0)
    
    await callback.message.answer(
        "✅ Profilingiz o'chirildi!\n\n"
        "Agar qaytib kelmoqchi bo'lsangiz, /start buyrug'ini yuboring.",
        reply_markup=None
    )
    await callback.answer()