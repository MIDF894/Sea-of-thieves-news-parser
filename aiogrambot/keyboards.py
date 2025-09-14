from aiogram.types import InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder

async def buttons_with_news():
    keyboard = InlineKeyboardBuilder()
    keyboard.add(InlineKeyboardButton(text = "Last news", callback_data = "btn_1"))
    keyboard.add(InlineKeyboardButton(text = "All news", callback_data = "btn_2"))
    return keyboard.adjust(2).as_markup()

async def navigations_buttons():
    keyboard = InlineKeyboardBuilder()
    keyboard.add(InlineKeyboardButton(text = "⬅️", callback_data = "prev"))
    keyboard.add(InlineKeyboardButton(text = "➡", callback_data = "next"))
    keyboard.add(InlineKeyboardButton(text = "🚪🔙", callback_data = "exit"))
    return keyboard.adjust(2).as_markup()

async def exit_button():
    keyboard = InlineKeyboardBuilder()
    keyboard.add(InlineKeyboardButton(text = "🚪🔙", callback_data = "exit"))
    return keyboard.adjust(2).as_markup()