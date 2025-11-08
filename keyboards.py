from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

def main_menu():
    """Asosiy menyu klaviaturasi"""
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🎆 Odamlarni qidirish", callback_data="random")],
        [InlineKeyboardButton(text="💕 Mening do'stlarim", callback_data="matches")],
        [InlineKeyboardButton(text="👤 Mening profilim", callback_data="profile")]
    ])

def gender_keyboard():
    """Jins tanlash klaviaturasi"""
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="👨 Erkak", callback_data="male"),
         InlineKeyboardButton(text="👩 Ayol", callback_data="female")]
    ])

def profile_actions():
    """Profil amallar klaviaturasi"""
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✏️ Tahrirlash", callback_data="edit_profile")],
        [InlineKeyboardButton(text="❌ Profilni o'chirish", callback_data="delete_profile_confirm")],
        [InlineKeyboardButton(text="🔙 Orqaga", callback_data="back_menu")]
    ])

def edit_profile_menu():
    """Profil tahrirlash menyu"""
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📝 Ism", callback_data="edit_name")],
        [InlineKeyboardButton(text="🎂 Yosh", callback_data="edit_age")],
        [InlineKeyboardButton(text="🏙 Shahar", callback_data="edit_city")],
        [InlineKeyboardButton(text="💭 Qiziqishlar", callback_data="edit_interests")],
        [InlineKeyboardButton(text="📸 Rasm", callback_data="edit_photo")],
        [InlineKeyboardButton(text="🔙 Orqaga", callback_data="profile")]
    ])

def settings_menu():
    """Sozlamalar menyu"""
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔔 Bildirishnomalar", callback_data="notifications")],
        [InlineKeyboardButton(text="🔒 Maxfiylik", callback_data="privacy")],
        [InlineKeyboardButton(text="❌ Profilni o'chirish", callback_data="delete_profile")],
        [InlineKeyboardButton(text="🔙 Orqaga", callback_data="back_menu")]
    ])

def confirm_delete():
    """O'chirishni tasdiqlash"""
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✅ Ha, o'chirish", callback_data="confirm_delete_profile")],
        [InlineKeyboardButton(text="❌ Yo'q", callback_data="profile")]
    ])

def cities_keyboard():
    """O'zbekiston viloyatlari klaviaturasi"""
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🏛 Toshkent", callback_data="city_Toshkent"),
         InlineKeyboardButton(text="🏔 Samarqand", callback_data="city_Samarqand")],
        [InlineKeyboardButton(text="🌾 Farg'ona", callback_data="city_Fargona"),
         InlineKeyboardButton(text="🏭 Andijon", callback_data="city_Andijon")],
        [InlineKeyboardButton(text="🌸 Namangan", callback_data="city_Namangan"),
         InlineKeyboardButton(text="🏜 Buxoro", callback_data="city_Buxoro")],
        [InlineKeyboardButton(text="🕌 Xiva", callback_data="city_Xiva"),
         InlineKeyboardButton(text="🌊 Nukus", callback_data="city_Nukus")],
        [InlineKeyboardButton(text="⛰ Qarshi", callback_data="city_Qarshi"),
         InlineKeyboardButton(text="🌿 Termiz", callback_data="city_Termiz")],
        [InlineKeyboardButton(text="🏞 Guliston", callback_data="city_Guliston"),
         InlineKeyboardButton(text="🌄 Jizzax", callback_data="city_Jizzax")],
        [InlineKeyboardButton(text="🌺 Navoiy", callback_data="city_Navoiy")],
        [InlineKeyboardButton(text="🔙 Orqaga", callback_data="back_registration")]
    ])

def age_range_keyboard():
    """Yosh oralig'i tanlash"""
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="16-25", callback_data="age_16_25")],
        [InlineKeyboardButton(text="26-35", callback_data="age_26_35")],
        [InlineKeyboardButton(text="36-45", callback_data="age_36_45")],
        [InlineKeyboardButton(text="46+", callback_data="age_46_plus")],
        [InlineKeyboardButton(text="🔙 Orqaga", callback_data="search")]
    ])