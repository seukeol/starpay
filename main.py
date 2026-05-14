from aiogram import Dispatcher
from aiogram import Bot
from config import BOT_TOKEN
import asyncio
from handlers import router, register_withdraw_handlers
from crud import create_db

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


async def main():
    await create_db()
    dp.include_router(router)
    register_withdraw_handlers()
    print(1)
    await dp.start_polling(bot)



if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print('exit')
