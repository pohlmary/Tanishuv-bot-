from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from database import Database
from config import config

router = Router()
db = Database()

class AdminState(StatesGroup):
    user_id_for_premium = State()
    user_id_for_unblock = State()
    broadcast_message = State()
    channel_username = State()

def admin_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="👑 Premium berish", callback_data="give_premium")],
        [InlineKeyboardButton(text="🔓 Foydalanuvchini blokdan chiqarish", callback_data="unblock_user")],
        [InlineKeyboardButton(text="📊 Statistika", callback_data="admin_stats")],
        [InlineKeyboardButton(text="📢 Xabar yuborish", callback_data="broadcast")],
        [InlineKeyboardButton(text="📺 Majburiy obuna", callback_data="set_channel")],
        [InlineKeyboardButton(text="👥 Foydalanuvchilar ro'yxati", callback_data="user_list")]
    ])

@router.message(Command("admin"))
async def admin_panel(message: Message):
    if message.from_user.id not in config.ADMIN_IDS:
        await message.answer("❌ Sizda admin huquqi yo'q!")
        return
    
    await message.answer(
        "🔧 **Admin Panel**\n\n"
        "Quyidagi funksiyalardan foydalaning:",
        reply_markup=admin_menu(),
        parse_mode="Markdown"
    )

@router.callback_query(F.data == "give_premium")
async def give_premium(callback: CallbackQuery, state: FSMContext):
    if callback.from_user.id not in config.ADMIN_IDS:
        await callback.answer("❌ Ruxsat yo'q!")
        return
    
    await callback.message.edit_text(
        "👑 **Premium berish**\n\n"
        "Foydalanuvchi ID sini kiriting:",
        parse_mode="Markdown"
    )
    await state.set_state(AdminState.user_id_for_premium)
    await callback.answer()

@router.message(AdminState.user_id_for_premium)
async def process_premium_user_id(message: Message, state: FSMContext):
    try:
        user_id = int(message.text)
        
        # Premium berish (is_premium ustuni qo'shish kerak)
        success = await db.update_user(user_id, 'is_premium', 1)
        
        if success:
            # Foydalanuvchiga xabar yuborish
            try:
                await message.bot.send_message(
                    user_id,
                    "🎉 **Premium obuna!**\n\n"
                    "Sizga premium obuna berildi!\n"
                    "✨ Endi cheksiz qidiruv qilishingiz mumkin!",
                    parse_mode="Markdown"
                )
            except:
                pass
            
            await message.answer(
                f"✅ Foydalanuvchi {user_id} ga premium berildi!",
                reply_markup=admin_menu()
            )
        else:
            await message.answer(
                "❌ Foydalanuvchi topilmadi!",
                reply_markup=admin_menu()
            )
    except ValueError:
        await message.answer(
            "❌ Noto'g'ri ID format!",
            reply_markup=admin_menu()
        )
    
    await state.clear()

@router.callback_query(F.data == "unblock_user")
async def unblock_user(callback: CallbackQuery, state: FSMContext):
    if callback.from_user.id not in config.ADMIN_IDS:
        await callback.answer("❌ Ruxsat yo'q!")
        return
    
    await callback.message.edit_text(
        "🔓 **Blokdan chiqarish**\n\n"
        "Foydalanuvchi ID sini kiriting:",
        parse_mode="Markdown"
    )
    await state.set_state(AdminState.user_id_for_unblock)
    await callback.answer()

@router.message(AdminState.user_id_for_unblock)
async def process_unblock_user_id(message: Message, state: FSMContext):
    try:
        user_id = int(message.text)
        
        # Blokdan chiqarish
        success = await db.update_user(user_id, 'is_active', 1)
        
        if success:
            # Shikoyatlarni tozalash
            await db.clear_complaints(user_id)
            
            # Foydalanuvchiga xabar yuborish
            try:
                await message.bot.send_message(
                    user_id,
                    "🎉 **Blokdan chiqarildingiz!**\n\n"
                    "Endi botdan foydalanishingiz mumkin!",
                    parse_mode="Markdown"
                )
            except:
                pass
            
            await message.answer(
                f"✅ Foydalanuvchi {user_id} blokdan chiqarildi!",
                reply_markup=admin_menu()
            )
        else:
            await message.answer(
                "❌ Foydalanuvchi topilmadi!",
                reply_markup=admin_menu()
            )
    except ValueError:
        await message.answer(
            "❌ Noto'g'ri ID format!",
            reply_markup=admin_menu()
        )
    
    await state.clear()

@router.callback_query(F.data == "admin_stats")
async def admin_stats(callback: CallbackQuery):
    if callback.from_user.id not in config.ADMIN_IDS:
        await callback.answer("❌ Ruxsat yo'q!")
        return
    
    stats = await db.get_admin_stats()
    
    stats_text = (
        f"📊 **Bot Statistikasi**\n\n"
        f"👥 Jami foydalanuvchilar: {stats['total_users']}\n"
        f"✅ Faol foydalanuvchilar: {stats['active_users']}\n"
        f"🚫 Bloklangan: {stats['blocked_users']}\n"
        f"👑 Premium foydalanuvchilar: {stats['premium_users']}\n"
        f"💕 Jami matchlar: {stats['total_matches']}\n"
        f"❤️ Jami likelar: {stats['total_likes']}\n"
        f"⚠️ Jami shikoyatlar: {stats['total_complaints']}"
    )
    
    await callback.message.edit_text(
        stats_text,
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🔙 Orqaga", callback_data="admin_back")]
        ]),
        parse_mode="Markdown"
    )
    await callback.answer()

@router.callback_query(F.data == "broadcast")
async def broadcast(callback: CallbackQuery, state: FSMContext):
    if callback.from_user.id not in config.ADMIN_IDS:
        await callback.answer("❌ Ruxsat yo'q!")
        return
    
    await callback.message.edit_text(
        "📢 **Xabar yuborish**\n\n"
        "Barcha foydalanuvchilarga yuborish uchun xabar yozing:",
        parse_mode="Markdown"
    )
    await state.set_state(AdminState.broadcast_message)
    await callback.answer()

@router.message(AdminState.broadcast_message)
async def process_broadcast(message: Message, state: FSMContext):
    broadcast_text = message.text
    users = await db.get_all_active_users()
    
    sent_count = 0
    for user in users:
        try:
            await message.bot.send_message(user['user_id'], broadcast_text)
            sent_count += 1
        except:
            pass
    
    await message.answer(
        f"📢 Xabar {sent_count} ta foydalanuvchiga yuborildi!",
        reply_markup=admin_menu()
    )
    await state.clear()

@router.callback_query(F.data == "set_channel")
async def set_channel(callback: CallbackQuery):
    if callback.from_user.id not in config.ADMIN_IDS:
        await callback.answer("❌ Ruxsat yo'q!")
        return
    
    channels = await db.get_required_channels()
    
    channel_text = "📺 **Majburiy obuna kanallar**\n\n"
    
    if channels:
        channel_text += "**Mavjud kanallar:**\n"
        for i, channel in enumerate(channels, 1):
            channel_text += f"{i}. {channel['username']}\n"
        channel_text += "\n"
    else:
        channel_text += "Hozircha majburiy kanallar yo'q.\n\n"
    
    channel_text += "📝 **Eslatma:** Botni kanallarga admin qiling!"
    
    channel_kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="➕ Kanal qo'shish", callback_data="add_channel")],
        [InlineKeyboardButton(text="❌ Kanal o'chirish", callback_data="remove_channel")],
        [InlineKeyboardButton(text="🔙 Orqaga", callback_data="admin_back")]
    ])
    
    await callback.message.edit_text(
        channel_text,
        reply_markup=channel_kb,
        parse_mode="Markdown"
    )
    await callback.answer()

@router.callback_query(F.data == "add_channel")
async def add_channel(callback: CallbackQuery, state: FSMContext):
    if callback.from_user.id not in config.ADMIN_IDS:
        await callback.answer("❌ Ruxsat yo'q!")
        return
    
    await callback.message.edit_text(
        "➕ **Kanal qo'shish**\n\n"
        "📝 **Muhim:** Avval botni kanalga admin qiling!\n\n"
        "Kanal username ini kiriting (@channel_name):"
    )
    await state.set_state(AdminState.channel_username)
    await callback.answer()

@router.message(AdminState.channel_username)
async def process_add_channel(message: Message, state: FSMContext):
    channel = message.text.strip()
    
    if not channel.startswith('@'):
        channel = '@' + channel
    
    # Kanalga obuna tekshirish
    try:
        chat_member = await message.bot.get_chat_member(channel, message.bot.id)
        if chat_member.status not in ['administrator', 'creator']:
            await message.answer(
                "❌ **Xatolik!**\n\n"
                "Bot bu kanalda admin emas!\n"
                "Iltimos, avval botni kanalga admin qiling.",
                reply_markup=admin_menu(),
                parse_mode="Markdown"
            )
            await state.clear()
            return
    except Exception as e:
        await message.answer(
            f"❌ **Xatolik!**\n\n"
            f"Kanal topilmadi yoki bot admin emas.\n"
            f"Xatolik: {str(e)}",
            reply_markup=admin_menu(),
            parse_mode="Markdown"
        )
        await state.clear()
        return
    
    # Kanalni bazaga qo'shish
    success = await db.add_required_channel(channel)
    
    if success:
        await message.answer(
            f"✅ **Kanal qo'shildi!**\n\n"
            f"Kanal: {channel}\n"
            f"Endi foydalanuvchilar bu kanalga obuna bo'lishi shart!",
            reply_markup=admin_menu(),
            parse_mode="Markdown"
        )
    else:
        await message.answer(
            "❌ Bu kanal allaqachon ro'yxatda!",
            reply_markup=admin_menu()
        )
    
    await state.clear()

@router.callback_query(F.data == "remove_channel")
async def remove_channel_list(callback: CallbackQuery):
    if callback.from_user.id not in config.ADMIN_IDS:
        await callback.answer("❌ Ruxsat yo'q!")
        return
    
    channels = await db.get_required_channels()
    
    if not channels:
        await callback.message.edit_text(
            "❌ **Kanallar yo'q**\n\n"
            "O'chirish uchun kanallar mavjud emas.",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="🔙 Orqaga", callback_data="set_channel")]
            ]),
            parse_mode="Markdown"
        )
        await callback.answer()
        return
    
    buttons = []
    for channel in channels:
        buttons.append([
            InlineKeyboardButton(
                text=f"❌ {channel['username']}", 
                callback_data=f"del_ch_{channel['id']}"
            )
        ])
    
    buttons.append([InlineKeyboardButton(text="🔙 Orqaga", callback_data="set_channel")])
    
    await callback.message.edit_text(
        "❌ **Kanal o'chirish**\n\n"
        "O'chirish uchun kanalni tanlang:",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=buttons),
        parse_mode="Markdown"
    )
    await callback.answer()

@router.callback_query(F.data.startswith("del_ch_"))
async def delete_channel(callback: CallbackQuery):
    if callback.from_user.id not in config.ADMIN_IDS:
        await callback.answer("❌ Ruxsat yo'q!")
        return
    
    channel_id = int(callback.data.split("_")[2])
    success = await db.remove_required_channel(channel_id)
    
    if success:
        await callback.answer("✅ Kanal o'chirildi!")
        # Yangilangan ro'yxatni ko'rsatish
        await set_channel(callback)
    else:
        await callback.answer("❌ Xatolik yuz berdi!")

@router.callback_query(F.data == "user_list")
async def user_list(callback: CallbackQuery):
    if callback.from_user.id not in config.ADMIN_IDS:
        await callback.answer("❌ Ruxsat yo'q!")
        return
    
    users = await db.get_recent_users(10)
    
    user_text = "👥 **So'nggi foydalanuvchilar:**\n\n"
    for user in users:
        status = "✅" if user['is_active'] else "🚫"
        premium = "👑" if user.get('is_premium') else ""
        user_text += f"{status} {premium} {user['name']} (ID: {user['user_id']})\n"
    
    await callback.message.edit_text(
        user_text,
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🔙 Orqaga", callback_data="admin_back")]
        ]),
        parse_mode="Markdown"
    )
    await callback.answer()

@router.callback_query(F.data == "admin_back")
async def admin_back(callback: CallbackQuery):
    if callback.from_user.id not in config.ADMIN_IDS:
        await callback.answer("❌ Ruxsat yo'q!")
        return
    
    await callback.message.edit_text(
        "🔧 **Admin Panel**\n\n"
        "Quyidagi funksiyalardan foydalaning:",
        reply_markup=admin_menu(),
        parse_mode="Markdown"
    )
    await callback.answer()