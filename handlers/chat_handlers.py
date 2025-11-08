from aiogram import Router, F
from aiogram.types import CallbackQuery, Message, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from database import Database
from keyboards import main_menu
import asyncio
import random

router = Router()
db = Database()

class ChatState(StatesGroup):
    chatting = State()

# Demo javoblar
DEMO_RESPONSES = {
    # Ayollar
    'malika': [
        "Salom! Qanday ahvolingiz? 😊",
        "Kitob o'qishni yaxshi ko'raman, siz-chi?",
        "Bugun juda chiroyli kun! 🌞",
        "Qaysi musiqa turini tinglaysiz?",
        "Sayohat qilishni yoqtirasizmi?"
    ],
    'dilnoza': [
        "Assalomu alaykum! 👋",
        "Sport bilan shug'ullanasizmi?",
        "Yangi film ko'rdingizmi?",
        "Ovqat pishirishni o'rganmoqchiman 👩‍🍳",
        "Siz qayerdan ekan?"
    ],
    'sevara': [
        "Salom! Rasm chizishni yaxshi ko'raman 🎨",
        "Tabiatga sayohat qilasizmi?",
        "Yoga bilan shug'ullanaman, tavsiya qilaman!",
        "Qanday dam olishni yoqtirasiz?",
        "Chiroyli kun, shunday emasmi? 🌸"
    ],
    'nodira': [
        "Salom! Musiqa tinglayapsizmi? 🎵",
        "Raqs tushunasizmi?",
        "Qaysi tillarni bilasiz?",
        "Bugun nima qildingiz?",
        "Suhbatlashganimdan xursandman! 😊"
    ],
    'gulnora': [
        "Salom! Biznes bilan shug'ullanaman 💼",
        "Kitob o'qishni yaxshi ko'raman",
        "Fitness zalga borasizmi?",
        "Muvaffaqiyat haqida nima o'ylaysiz?",
        "Reja-rejalaringiz bormi?"
    ],
    'aziza': [
        "Salom! Fotografiya bilan shug'ullanaman 📸",
        "Sayohat qilishni juda yaxshi ko'raman",
        "Qaysi kafeni tavsiya qilasiz?",
        "Chiroyli joylarni bilasizmi?",
        "Siz bilan tanishganimdan xursandman! ✨"
    ],
    # Erkaklar
    'bobur': [
        "Salom! Dasturlash bilan shug'ullanaman 💻",
        "Futbol o'ynaysizmi?",
        "Qaysi kitoblarni o'qiysiz?",
        "Texnologiya haqida gaplashishni yaxshi ko'raman",
        "Siz bilan tanishganimdan xursandman!"
    ],
    'jasur': [
        "Assalomu alaykum! Biznes bilan shug'ullanaman 💼",
        "Sport qilasizmi?",
        "Qaysi mamlakatga sayohat qilgansiz?",
        "Muvaffaqiyat uchun nima qilish kerak deb o'ylaysiz?",
        "Reja-rejalaringiz haqida gaplashing!"
    ],
    'otabek': [
        "Salom! Musiqa bilan shug'ullanaman 🎸",
        "Gitara chalasizmi?",
        "Qaysi filmlarni yaxshi ko'rasiz?",
        "Konsertga borasizmi?",
        "Qanday musiqa tinglaysiz?"
    ],
    'sardor': [
        "Salom! Mashina va texnika menga qiziq 🚗",
        "Sport bilan shug'ullanasizmi?",
        "Qaysi mashina markasini yaxshi ko'rasiz?",
        "Texnik ishlar bilan shug'ullanamanmi?",
        "Yangi texnologiyalar haqida nima deb o'ylaysiz?"
    ],
    'farrux': [
        "Salom! Fotografiya va tabiat - mening sevimli mashg'ulotim 📷",
        "Tog'larga chiqasizmi?",
        "Tabiat rasmlarini olishni yaxshi ko'raman",
        "Qaysi joylarni sayohat qilgansiz?",
        "Chiroyli manzaralarni ko'rishni yoqtirasizmi?"
    ],
    'aziz': [
        "Salom! Kitob o'qish va shaxmat - mening sevimli mashg'ulotlarim 📚",
        "Shaxmat o'ynaysizmi?",
        "Qaysi kitoblarni tavsiya qilasiz?",
        "Falsafa haqida nima deb o'ylaysiz?",
        "Intellektual o'yinlarni yaxshi ko'rasizmi?"
    ]
}

@router.callback_query(F.data.startswith("chat_"))
async def start_chat(callback: CallbackQuery, state: FSMContext):
    user_id = int(callback.data.split("_")[1])
    user = await db.get_user(user_id)
    
    if user:
        await state.update_data(chat_partner_id=user_id, chat_partner_name=user['name'])
        await state.set_state(ChatState.chatting)
        
        chat_kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🔚 Suhbatni tugatish", callback_data="end_chat")],
            [InlineKeyboardButton(text="🔙 Orqaga", callback_data="back_menu")]
        ])
        
        try:
            await callback.message.edit_text(
                f"💬 **{user['name']} bilan suhbat**\n\n"
                f"Xabar yozing va yuborib qo'ying:",
                reply_markup=chat_kb,
                parse_mode="Markdown"
            )
        except:
            await callback.message.answer(
                f"💬 **{user['name']} bilan suhbat**\n\n"
                f"Xabar yozing va yuborib qo'ying:",
                reply_markup=chat_kb,
                parse_mode="Markdown"
            )
    
    await callback.answer()

@router.message(ChatState.chatting, F.text)
async def process_chat_text(message: Message, state: FSMContext):
    data = await state.get_data()
    partner_id = data.get('chat_partner_id')
    partner_name = data.get('chat_partner_name')
    
    # Foydalanuvchi xabarini ko'rsatish
    await message.answer(
        f"✅ **Sizning xabaringiz:**\n{message.text}\n\n"
        f"📤 {partner_name}ga yuborildi...",
        parse_mode="Markdown"
    )
    
    await send_demo_response(message, partner_id, partner_name)

@router.message(ChatState.chatting, F.photo)
async def process_chat_photo(message: Message, state: FSMContext):
    data = await state.get_data()
    partner_id = data.get('chat_partner_id')
    partner_name = data.get('chat_partner_name')
    
    await message.answer(
        f"✅ **Rasm yuborildi** 📷\n"
        f"📤 {partner_name}ga yuborildi..."
    )
    
    await send_demo_response(message, partner_id, partner_name)

@router.message(ChatState.chatting, F.voice)
async def process_chat_voice(message: Message, state: FSMContext):
    data = await state.get_data()
    partner_id = data.get('chat_partner_id')
    partner_name = data.get('chat_partner_name')
    
    await message.answer(
        f"✅ **Ovozli xabar yuborildi** 🎤\n"
        f"📤 {partner_name}ga yuborildi..."
    )
    
    await send_demo_response(message, partner_id, partner_name)

@router.message(ChatState.chatting, F.video)
async def process_chat_video(message: Message, state: FSMContext):
    data = await state.get_data()
    partner_id = data.get('chat_partner_id')
    partner_name = data.get('chat_partner_name')
    
    await message.answer(
        f"✅ **Video yuborildi** 🎥\n"
        f"📤 {partner_name}ga yuborildi..."
    )
    
    await send_demo_response(message, partner_id, partner_name)

@router.message(ChatState.chatting, F.video_note)
async def process_chat_video_note(message: Message, state: FSMContext):
    data = await state.get_data()
    partner_id = data.get('chat_partner_id')
    partner_name = data.get('chat_partner_name')
    
    await message.answer(
        f"✅ **Video xabar yuborildi** 📹\n"
        f"📤 {partner_name}ga yuborildi..."
    )
    
    await send_demo_response(message, partner_id, partner_name)

async def send_demo_response(message: Message, partner_id: int, partner_name: str):
    """Demo foydalanuvchi javobini yuborish"""
    
    # Demo foydalanuvchi ekanligini tekshirish
    if 1001 <= partner_id <= 2006:
        # Demo javob berish
        await asyncio.sleep(2)  # 2 soniya kutish
        
        # Demo foydalanuvchi nomini aniqlash
        demo_names = {
            # Ayollar
            1001: 'malika', 1002: 'dilnoza', 1003: 'sevara',
            1004: 'nodira', 1005: 'gulnora', 1006: 'aziza',
            # Erkaklar
            2001: 'bobur', 2002: 'jasur', 2003: 'otabek',
            2004: 'sardor', 2005: 'farrux', 2006: 'aziz'
        }
        
        demo_name = demo_names.get(partner_id, 'malika')
        responses = DEMO_RESPONSES.get(demo_name, DEMO_RESPONSES['malika'])
        
        # Tasodifiy javob tanlash
        response = random.choice(responses)
        
        await message.answer(
            f"💬 **{partner_name}dan javob:**\n{response}",
            parse_mode="Markdown"
        )
    else:
        # Haqiqiy foydalanuvchiga xabar yuborish (kelajakda)
        await message.answer(
            f"📨 Xabar {partner_name}ga yuborildi!\n"
            f"Javobini kutib turing..."
        )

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