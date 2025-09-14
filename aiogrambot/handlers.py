from aiogram import types, F, Router
from aiogram.filters import Command, CommandStart
from aiogram.enums import ParseMode
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.utils.keyboard import InlineKeyboardBuilder
import asyncio
import json
import logging

router = Router()

import keyboards as kb

# Getting file with last news
with open("Parsing_website/lastnews.json", "r", encoding = "utf-8") as lnfile:
    lndata= json.load(lnfile)

# Getting file with all news
with open("Parsing_website/allnews.json", "r", encoding = "utf-8") as anfile:
    andata = json.load(anfile)

# The constant
ITEMS_PER_PAGE = 5  # count of elements on the page

# Condition FSM
class NavigationState(StatesGroup):
    current_index = State()

# Function which getting data for current page
def get_page_data(page: int, items_per_page: int = ITEMS_PER_PAGE):
    """Возвращает данные для указанной страницы"""
    start_idx = page * items_per_page
    end_idx = start_idx + items_per_page
    
    # Checking the borders of array
    if start_idx >= len(andata):
        return []  # Страница пуста
    
    return andata[start_idx:end_idx] # return file with current index of array which user will see 

# Function for the forming text of message
def format_message_text(page: int, page_data: list):
    """Formating text of message with data of page"""
    total_pages = (len(andata) + ITEMS_PER_PAGE - 1) // ITEMS_PER_PAGE
    text = f"📜 ☠️Page {page + 1}/{total_pages}☠️\n\n"
    
    for i, item in enumerate(page_data):
        link = f"<a href='{item['href']}'>{item["h3"]}</a>"
        text += f'{link}\n{item["p"]}\n\n\n'
    
    return text

# Handlers

# /start
@router.message(CommandStart())
async def cmd_start(message: types.Message):
    await message.answer("Always ready to help you!", reply_markup = await kb.buttons_with_news())

# /last_news
@router.message(Command("last_news"))
async def command_react(message: types.Message):
    # Output page
    result = "Last news for you:\n\n"
    for info in lndata:
        link = f"<a href='{info['href']}'>{info["h3"]}</a>"
        result += f'{link}\n{info["p"]}\n\n\n'
    await message.answer(result, parse_mode = ParseMode.HTML, disable_web_page_preview=True)

# /all_news
@router.message(Command("all_news"))
async def command_react(message: types.Message):
    # Getting data for new page
    page_data = get_page_data(0)

    # Output start page
    await message.answer(text = format_message_text(0, page_data), 
    parse_mode = ParseMode.HTML, 
    disable_web_page_preview = True, 
    reply_markup = await kb.navigations_buttons())

# Button which return last news from file lndata
@router.callback_query(F.data == "btn_1")
async def process_button_1(callback: types.CallbackQuery):

    # Forming new keyboard
    builder = InlineKeyboardBuilder()
    builder.row(types.InlineKeyboardButton(text = "🚪🔙", callback_data = "exit"))
    
    # Output page
    result = "Last news for you:\n\n"
    for info in lndata:
        link = f"<a href='{info['href']}'>{info["h3"]}</a>"
        result += f'{link}\n{info["p"]}\n\n\n'
    await callback.answer("Done")
    await callback.message.edit_text(result, parse_mode = ParseMode.HTML, disable_web_page_preview=True, reply_markup = builder.as_markup())

# button which return all news from file andata
@router.callback_query(F.data == "btn_2")    
async def process_button_2(callback: types.CallbackQuery, state: FSMContext):
    
    # Seting the start index
    await state.set_state(NavigationState.current_index)
    await state.update_data(current_index=0)

    # Getting data for the first page
    page_data = get_page_data(0)

    # Output start page
    await callback.answer("Done")
    await callback.message.edit_text(
        text=format_message_text(0, page_data), 
        parse_mode=ParseMode.HTML, 
        disable_web_page_preview=True, 
        reply_markup = await kb.navigations_buttons())
    
# button which comeback on the start page
@router.callback_query(F.data == "exit")
async def process_button_exit(callback: types.CallbackQuery):
    await callback.answer("Done")
    await callback.message.edit_text("Always ready to help you!", reply_markup = await kb.buttons_with_news())

# Handler inlne-buttons for navigation
@router.callback_query(lambda c: c.data in ["prev", "next"])
async def process_navigation(callback: types.CallbackQuery, state: FSMContext):
    """Processing navigation buttons"""

    # Getting current index of FSM
    data = await state.get_data()
    current_index = data.get("current_index", 0)
    total_pages = (len(andata) + ITEMS_PER_PAGE - 1) // ITEMS_PER_PAGE
    
    # Изменяем индекс в зависимости от нажатой кнопки Transforming index in dependence on pressed button
    if callback.data == "next":
        new_index = (current_index + 1) % total_pages
    else:  # "prev"
        new_index = (current_index - 1) % total_pages
    
    # Updating the condition
    await state.update_data(current_index=new_index)

    # Getting data for the new page
    page_data = get_page_data(new_index)

    # Edit message
    await callback.answer("Done")
    try:        
        await callback.message.edit_text(text=format_message_text(new_index, page_data), parse_mode = ParseMode.HTML, disable_web_page_preview=True, reply_markup = await kb.navigations_buttons())

    except Exception as e:
        # Error handing, if message has not been changed
        logging.error(f"Error editing message: {e}")