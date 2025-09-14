import asyncio
import logging

from aiogram import Bot, Dispatcher

import keyboards as kb

from config import TOKEN
from handlers import router

# Bot's object and dispatcher    
bot = Bot(token = TOKEN)
dp = Dispatcher()

# Run polling 
async def main():
    dp.include_router(router)
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)

if __name__ == "__main__":
    # Enable logging to avoid missing important messages
    logging.basicConfig(level=logging.INFO)
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Exit")