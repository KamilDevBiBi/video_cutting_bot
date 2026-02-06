import asyncio
from dotenv import load_dotenv
from os import getenv

from aiogram import Bot, Dispatcher

from bot.handelrs import router

load_dotenv(".env")
TOKEN = getenv("BOT_TOKEN")

dp = Dispatcher()


async def main():
    bot = Bot(TOKEN)
    dp.include_router(router)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())