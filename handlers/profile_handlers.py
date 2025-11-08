from aiogram import Router, F
from aiogram.types import CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from database import Database

router = Router()
db = Database()

@router.callback_query(F.data.startswith("view_profile_"))
async def view_match_profile(callback: CallbackQuery):
    user_id = int(callback.data.split("_")[2])
    user = await db.get_user(user_id)
    
    if user:
        stats = await db.get_user_stats(user_id)
        
        profile_text = (
            f"👤 **{user['name']}ning profili**\n\n"
            f"🎂 Yosh: {user['age']}\n"
            f"👫 Jins: {'Erkak' if user['gender'] == 'male' else 'Ayol'}\n"
            f"🏙 Shahar: {user['city']}\n"
            f"💭 Qiziqishlar: {user['interests']}\n\n"
            f"📊 **Statistika:**\n"
            f"❤️ Berilgan likelar: {stats['given_likes']}\n"
            f"💕 Olingan likelar: {stats['received_likes']}\n"
            f"🎯 Matchlar: {stats['matches']}"
        )
        
        profile_kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text=f"💬 {user['name']} bilan suhbat", callback_data=f"chat_{user_id}")],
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
    else:
        try:
            await callback.message.edit_text(
                "❌ Foydalanuvchi topilmadi",
                reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                    [InlineKeyboardButton(text="🔙 Orqaga", callback_data="matches")]
                ])
            )
        except:
            await callback.message.answer(
                "❌ Foydalanuvchi topilmadi",
                reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                    [InlineKeyboardButton(text="🔙 Orqaga", callback_data="matches")]
                ])
            )
    
    await callback.answer()