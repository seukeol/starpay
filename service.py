import asyncio
from random import randint
from time import sleep

from aiogram import Bot
from aiogram.enums import ParseMode
from config import BOT_TOKEN
import crud

bot = Bot(token=BOT_TOKEN)

MAX_VALID_ID = 7_700_000_000


async def register_user(user_id: int, ref_raw: str):
    if await crud.user_exists(user_id):
        return
    ref = int(ref_raw) if ref_raw else 0
    try:
        await crud.insert_user(user_id, ref)
    except Exception as e:
        print(e)
    return True


async def process_subscription(user_id: int, is_frod: bool):
    already_subscribed = await crud.get_subscribed(user_id)
    if already_subscribed:
        return

    if not is_frod:
        await crud.set_subscribed(user_id)

    referer_id, already_paid = await crud.get_referer_and_paid(user_id)
    if already_paid:
        return


    await crud.set_is_paid_for(user_id, True)

    if is_frod:
        await _notify_referer_frod(referer_id, user_id)
    else:
        await _reward_referer(referer_id, user_id)



async def update_balance(user_id, amount):
    await crud.update_balance(user_id, amount)


async def _reward_referer(referer_id: int, referral_id: int):
    if referer_id == 0:
        return
    referral_user = await bot.get_chat(referral_id)
    if referral_id >= MAX_VALID_ID:
        try:
            await bot.send_message(
                chat_id=referer_id,
                text=f'По вашей ссылке перешел реферал <b>{referral_user.first_name}</b>, но к сожалению он не подходит для условий оплаты😢 <blockquote>Подробнее с условиями можете ознакомиться в разделе "Правила"</blockquote>',
                parse_mode=ParseMode.HTML
            )
            return
        except:
            return
    await crud.update_balance(referer_id, 3)
    try:
        await bot.send_message(
            chat_id=referer_id,
            text=f'🎉 Поздравляем, По вашей ссылке зашел <b>{referral_user.first_name}</b>. <blockquote>На ваш баланс зачислено 3 звезды ⭐️</blockquote>',
            parse_mode=ParseMode.HTML
        )
    except:
        return

async def _notify_referer_frod(referer_id: int, referral_id: int):
    if referer_id == 0:
        return
    await crud.set_is_paid_for(referral_id, True)
    try:
        referral_user = await bot.get_chat(referral_id)
        await bot.send_message(
            chat_id=referer_id,
            text=f'По вашей ссылке перешел реферал <b>{referral_user.first_name}</b>, но к сожалению он не подходит для условий оплаты😢 <blockquote>Подробнее с условиями можете ознакомиться в разделе "Правила"</blockquote>',
            parse_mode=ParseMode.HTML
        )
    except:
        pass


async def process_withdraw(user_id: int, amount: int) -> bool:
    balance = await crud.get_balance(user_id)
    if balance < amount:
        return False
    await crud.withdraw_balance(user_id, amount)
    return True


async def get_last_ref_usernames(user_id: int) -> list[str]:
    ref_ids = await crud.get_last_ref_ids(user_id)
    usernames = []
    for ref_id in ref_ids:
        user = await bot.get_chat(ref_id)
        usernames.append(user.username)
    return usernames


async def send_start_stars(user_id, amount):
    sleep_time = randint(5, 25)
    await asyncio.sleep(sleep_time)
    await update_balance(user_id, amount)
    await bot.send_message(chat_id=user_id, text=f'🎉 Поздравляем, вам начислен бонус {amount} звезд! Вы можете вывести его уже сейчас!')