import hashlib
import base64
from aiogram import Bot, Dispatcher, types, executor
from aiogram.types import (
    ParseMode,
    ReplyKeyboardMarkup,
    KeyboardButton,
    InlineKeyboardMarkup,
    InlineKeyboardButton
)
from aiogram.contrib.fsm_storage.memory import MemoryStorage
from aiogram.dispatcher import FSMContext
from aiogram.dispatcher.filters.state import State, StatesGroup

API_TOKEN = 'BOT_TOKEN'

bot = Bot(token=API_TOKEN)
storage = MemoryStorage()
dp = Dispatcher(bot, storage=storage)


class Form(StatesGroup):
    waiting_for_text = State()


main_menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="🔐 Hashlash"), KeyboardButton(text="🔓 Shifrlash/Dekodlash")],
        [KeyboardButton(text="ℹ️ Yordam")]
    ],
    resize_keyboard=True
)


hash_menu = InlineKeyboardMarkup(row_width=2).add(
    InlineKeyboardButton("MD5", callback_data="hash_md5"),
    InlineKeyboardButton("SHA256", callback_data="hash_sha256"),
    InlineKeyboardButton("🔙 Orqaga", callback_data="back_main")
)


encode_menu = InlineKeyboardMarkup(row_width=2).add(
    InlineKeyboardButton("Base64 Shifrlash", callback_data="encode_base64"),
    InlineKeyboardButton("Base64 Dekodlash", callback_data="decode_base64"),
    InlineKeyboardButton("ROT13 Shifrlash", callback_data="encode_rot13"),
    InlineKeyboardButton("ROT13 Dekodlash", callback_data="decode_rot13"),
    InlineKeyboardButton("🔙 Orqaga", callback_data="back_main")
)

@dp.message_handler(commands=['start'])
async def send_welcome(message: types.Message):
    await message.answer(
        "*@V1RU5_team tomonidan yasalgan Shifrlash, Dekodlash va Hash Generator Botiga xush kelibsiz!*\n"
        "Quyidagi menyulardan birini tanlang:",
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=main_menu
    )

@dp.message_handler(text="ℹ️ Yordam")
async def help_command(message: types.Message):
    help_text = (
        "📚 *Foydalanish qo'llanmasi:*\n\n"
        "1. 🔐 *Hashlash* - Matn uchun hash yaratish\n"
        "   - MD5: 32 belgili hash\n"
        "   - SHA256: 64 belgili hash\n\n"
        "2. 🔓 *Shifrlash/Dekodlash* - Matnni kodlash/ochish\n"
        "   - Base64: Matnni base64 formatiga o'tkazish yoki ochish\n"
        "   - ROT13: Oddiy shifrlash algoritmi (shifrlash va dekodlash bir xil)\n\n"
        "Botdan foydalanish uchun menyulardan birini tanlang!"
    )
    await message.answer(help_text, parse_mode=ParseMode.MARKDOWN)

@dp.message_handler(text="🔐 Hashlash")
async def hash_command(message: types.Message):
    await message.answer("Hash turini tanlang:", reply_markup=hash_menu)

@dp.message_handler(text="🔓 Shifrlash/Dekodlash")
async def encode_command(message: types.Message):
    await message.answer("Amalni tanlang:", reply_markup=encode_menu)

# Inline buttonlar uchun handler
@dp.callback_query_handler(lambda c: c.data.startswith('hash_'))
async def process_hash(callback_query: types.CallbackQuery, state: FSMContext):
    method = callback_query.data.split('_')[1]
    await bot.answer_callback_query(callback_query.id)
    
    await Form.waiting_for_text.set()
    async with state.proxy() as data:
        data['method'] = method
    
    await bot.send_message(
        callback_query.from_user.id,
        f"📝 *{method.upper()} hash uchun matn kiriting:*",
        parse_mode=ParseMode.MARKDOWN
    )

@dp.callback_query_handler(lambda c: c.data.startswith('encode_') or c.data.startswith('decode_'))
async def process_encode_decode(callback_query: types.CallbackQuery, state: FSMContext):
    action, method = callback_query.data.split('_')
    await bot.answer_callback_query(callback_query.id)
    
    await Form.waiting_for_text.set()
    async with state.proxy() as data:
        data['method'] = method
        data['action'] = action 
    
    await bot.send_message(
        callback_query.from_user.id,
        f"📝 *{method.upper()} {action} uchun matn kiriting:*",
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=types.ReplyKeyboardRemove()
    )

@dp.callback_query_handler(text="back_main")
async def back_main(callback_query: types.CallbackQuery):
    await bot.answer_callback_query(callback_query.id)
    await bot.send_message(
        callback_query.from_user.id,
        "Asosiy menyu:",
        reply_markup=main_menu
    )


@dp.message_handler(state=Form.waiting_for_text)
async def process_text(message: types.Message, state: FSMContext):
    async with state.proxy() as data:
        method = data['method']
        action = data.get('action', 'encode')  
    
    try:
        text = message.text
        result = ""
        
        if method == 'md5':
            result = hashlib.md5(text.encode()).hexdigest()
        elif method == 'sha256':
            result = hashlib.sha256(text.encode()).hexdigest()
        elif method == 'base64':
            if action == 'encode':
                result = base64.b64encode(text.encode()).decode()
            else:  # decode
                try:
                    result = base64.b64decode(text.encode()).decode()
                except:
                    result = "⚠️ Noto'g'ri Base64 matn! Dekodlash amalga oshmadi."
        elif method == 'rot13':
            # ROT13 uchun shifrlash va dekodlash bir xil
            result = text.translate(str.maketrans(
                'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz',
                'NOPQRSTUVWXYZABCDEFGHIJKLMnopqrstuvwxyzabcdefghijklm'))
        
        action_text = "Shifrlash" if action == "encode" else "Dekodlash"
        if method in ['md5', 'sha256']:
            await message.answer(
                f"🔮 *Natija* ({method.upper()}):\n```\n{result}\n```",
                parse_mode=ParseMode.MARKDOWN,
                reply_markup=main_menu
            )
        else:
            await message.answer(
                f"🔮 *Natija* ({method.upper()} {action_text}):\n```\n{result}\n```",
                parse_mode=ParseMode.MARKDOWN,
                reply_markup=main_menu
            )
    except Exception as e:
        await message.answer(
            f"❌ Xato yuz berdi: {str(e)}",
            reply_markup=main_menu
        )
    finally:
        await state.finish()

if __name__ == '__main__':
    print("Bot ishga tushdi...")
    executor.start_polling(dp, skip_updates=True)
