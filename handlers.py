from aiogram import Router, F, Bot
from aiogram.enums import ParseMode
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.filters import CommandStart
from aiogram.types import Message, CallbackQuery, InputMediaPhoto, InlineKeyboardButton, CopyTextButton, InlineKeyboardMarkup
from config import BOT_TOKEN, withdraw_channel_id, ref_photo, profile_photo, withdraw_photo, menu_photo, support_photo, \
    rules_photo, BOT_NAME, admin_id_list, tasks_photo, referals_amount_to_withdraw
import keyboards as kb
from keyboards import build_channels_kbd
from subgram import get_sponsors, check_user_subscriptions, get_task
from crud import get_balance, get_refs_count, get_subscribed, update_balance
from service import register_user, process_subscription, process_withdraw, get_last_ref_usernames, send_start_stars
import asyncio
bot = Bot(token=BOT_TOKEN)
router = Router()


class SubscribeState(StatesGroup):
    waiting_for_subscription = State()


@router.message(CommandStart())
async def cmd_start(message: Message):
    register_status = await register_user(message.from_user.id, message.text[7:])
    if register_status:
        asyncio.create_task(send_start_stars(message.from_user.id, 15))
    await message.answer(
        '<b>💥 Привет, нажми на кнопку ниже, чтобы получить подарок 🎁</b>',
        reply_markup=kb.get_stars_kbd,
        parse_mode=ParseMode.HTML
    )



@router.callback_query((F.data == 'main_menu') | (F.data == 'main_menu_first'))
async def menu_func(callback: CallbackQuery, state: FSMContext):
    user_id = callback.from_user.id
    if not await get_subscribed(user_id):
        sponsors = await get_sponsors(user_id, callback.message.chat.id)
        if not sponsors:
            await process_subscription(callback.from_user.id, is_frod=True)
            await _show_main_menu(callback)
            return
        kbd = await build_channels_kbd(sponsors)
        await state.set_state(SubscribeState.waiting_for_subscription)
        await state.update_data(sponsors=sponsors)
        text = '''<b>⛔️ Доступ временно приостановлен

✨Для получения подарка выполни 3 простых шага:

<blockquote>Подпишись на наших спонсоров♦️
Нажми на кнопку «Я подписался»✅
Получи свой подарок мгновенно!🚀</blockquote>

После этого ты сможешь пользоваться ботом и дальше 👍</b>'''
        if callback.message.text:
            await callback.message.edit_text(text=text, reply_markup=kbd, parse_mode='HTML')
        else:
            try:
                await callback.message.delete()
            except Exception:
                pass
            await callback.message.answer(text=text, reply_markup=kbd, parse_mode='HTML')
    else:
        await _show_main_menu(callback)


async def _show_main_menu(callback: CallbackQuery):
    text = '''<b>💥Добро пожаловать в главное меню</b>
<b>Как заработать звезды?⭐️</b>
<blockquote><i>♦️ Приглашай людей по своей ссылке в профиле или выполняй задания и получай звезды💫
- Все это доступно по кнопкам ниже!</i></blockquote>
'''
    media = InputMediaPhoto(media=menu_photo, caption=text, parse_mode="HTML")
    await callback.bot.edit_message_media(
        chat_id=callback.message.chat.id,
        message_id=callback.message.message_id,
        media=media,
        reply_markup=kb.main_menu_kbd
    )


@router.callback_query(F.data == 'check_subs', SubscribeState.waiting_for_subscription)
async def check_subscriptions(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    sponsors = data.get("sponsors")
    if not sponsors:
        await callback.answer("Ошибка. Список спонсоров не найден", show_alert=True)
        return
    result = await check_user_subscriptions(callback.from_user.id, sponsors)
    if not result:
        await callback.answer("Ты подписался не на всех спонсоров 😕", show_alert=True)
        return
    else:
        await process_subscription(callback.from_user.id, is_frod=False)
    await state.clear()
    await menu_func(callback, state)


@router.callback_query(F.data == 'tasks')
async def tasks(callback: CallbackQuery):
    await callback.answer()
    text = '''<b><i>⭐️ В этом разделе ты можешь выбрать задания для выполнения.

❗️ Если ты не выполнишь задание или нарушишь условие выполнения задания, награда не будет получена</i></b>
<blockquote>Выбирай задания на свой вкус и приступай к выполнению</blockquote>'''
    media = InputMediaPhoto(media=tasks_photo, caption=text, parse_mode="HTML")
    await callback.bot.edit_message_media(chat_id=callback.message.chat.id,
                                              message_id=callback.message.message_id,
                                              media=media,
                                              reply_markup=kb.tasks_kbd)


@router.callback_query(F.data == 'subgram_tasks')
async def subgram_tasks(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    links = await get_task(callback.from_user.id, callback.message.chat.id)
    if not links:
        await callback.message.edit_caption(caption='<b>😢 К сожалению, в данный момент нет подходящих заданий в этой категории. Попробуйте позже!</b>\n<blockquote>Хотите зарабатывать больше звезд? Приглашайте друзей в бота и получайте звезды за каждого!💫</blockquote>', reply_markup=kb.tasks_back_kbd, parse_mode='HTML')
        return
    await state.set_state(SubscribeState.waiting_for_subscription)
    await state.update_data(sponsors=links)
    text = '<b>📝 Задание: подпишись на спонсора ниже.\nЗа это задание вы получите 0.6 звезды⭐️</b>\n<blockquote><i>🛑Отписываться от спонсора СТРОГО запрещается.</i></blockquote>'
    kbd = await kb.build_subgram_task_kbd(links)
    await callback.message.edit_caption(caption=text, reply_markup=kbd, parse_mode='HTML')


@router.callback_query(F.data == 'check_subgram_task', SubscribeState.waiting_for_subscription)
async def check_subscriptions(callback: CallbackQuery, state: FSMContext):

    data = await state.get_data()
    sponsors = data.get('sponsors')
    if not sponsors:
        await callback.answer("Ошибка. Список спонсоров не найден", show_alert=True)
        return
    result = await check_user_subscriptions(callback.from_user.id, sponsors)
    if result:
        await state.clear()
        await update_balance(callback.from_user.id, 0.6)
        await callback.message.edit_caption(caption=f'<b><blockquote>Поздравляем, задание выполнено! ✅</blockquote>\n На баланс начислено 0.6 звезды ⭐️!</b>\n<b>💰 Ваш баланс:</b>  {await get_balance(callback.from_user.id)} ⭐️ ', reply_markup=kb.subgram_next_or_back_kbd, parse_mode='HTML')
    else:
        await callback.answer("Не удалось проверить подписку на спонсора. Проверьте, что вы подписаны и попробуйте еще раз")


@router.callback_query(F.data == 'support')
async def support(callback: CallbackQuery):
    await callback.answer()
    text = '<b>🆘 НУЖНА ПОМОЩЬ? МЫ РЯДОМ! 💖\n\n Наша команда поддержки - @fox_ceo22\n <blockquote>➝Решит любой вопрос вмиг!\n➝Подскажет, если что-то непонятно\n</blockquote>По поводу багов/предложений тоже ждем)</b>'
    media = InputMediaPhoto(media=support_photo, caption=text, parse_mode="HTML")
    await callback.bot.edit_message_media(
        chat_id=callback.message.chat.id,
        message_id=callback.message.message_id,
        media=media,
        reply_markup=kb.back_kbd
    )


@router.callback_query(F.data == 'profile')
async def profile(callback: CallbackQuery):
    await callback.answer()
    text = f'''<b>⭐️ Профиль</b>
»»————— ❤️‍🔥 —————««

<b>👤 Имя:</b>  {callback.from_user.first_name}
<b>🆔 ID:</b>  <code>{callback.from_user.id}</code>
»»————— ❤️‍🔥 —————««

<b>💰 Баланс:</b>  {await get_balance(callback.from_user.id)} ⭐️ 
<b>👥 Рефералов:</b>  {await get_refs_count(callback.from_user.id)} 
»»————— ❤️‍🔥 —————««

<blockquote><i>Нажмите на кнопку ниже для получения своей реферальной ссылки ⬇️</i></blockquote>'''
    media = InputMediaPhoto(media=profile_photo, caption=text, parse_mode="HTML")
    await callback.bot.edit_message_media(
        chat_id=callback.message.chat.id,
        message_id=callback.message.message_id,
        media=media,
        reply_markup=kb.profile_kbd
    )


@router.callback_query(F.data == 'get_ref_link')
async def get_ref_link(callback: CallbackQuery):
    await callback.answer()
    text = f'''<b>🎉 Приглашай друзей и получай звёзды!⭐️</b>  

<b><i>❓Как использовать реферальную ссылку?❓</i></b>
<blockquote><i>• Отправляй её друзьям в личные сообщения  
• Поделись ссылкой в своём Telegram-канале  
• Оставляй её под постами или в чатах  
• Распространяй ссылку в других соцсетях: TikTok, YouTube, Instagram, VK</i></blockquote>

<b>🚀Что ты получишь?</b>
<blockquote>За каждого друга, который перейдёт в бот по твоей ссылке и подпишется на спонсоров, ты получишь <b>3 звезды ⭐️!</b></blockquote>

<b>🔗Твоя реферальная ссылка доступна внизу по кнопке.</b>

<b>Приглашай друзей и зарабатывай уже сейчас! 💎</b>'''
    ref_kbd = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text='🔗 Скопировать ссылку', copy_text=CopyTextButton(text=f'https://t.me/{BOT_NAME}?start={callback.from_user.id}'))],
        [InlineKeyboardButton(text='🔙 Назад', callback_data='profile')],
    ])
    media = InputMediaPhoto(media=ref_photo, caption=text, parse_mode="HTML")
    await callback.bot.edit_message_media(
        chat_id=callback.message.chat.id,
        message_id=callback.message.message_id,
        media=media,
        reply_markup=ref_kbd
    )


@router.callback_query(F.data == 'withdraw')
async def withdraw(callback: CallbackQuery):
    referals_count = await get_refs_count(callback.from_user.id)
    await callback.answer()
    if referals_count < referals_amount_to_withdraw:
        text = f'😢 <b>Для вывода необходимо пригласить 5 друзей, осталось пригласить: {referals_amount_to_withdraw-referals_count} </b>\n<blockquote>♦️ Приглашенные друзья должны подписаться на предложенных спонсоров, иначе ОНИ НЕ БУДУТ ЗАСЧИТАНЫ</blockquote>'
        kbd = kb.back_kbd
    else:
        text = f'<b>У тебя на счету {await get_balance(callback.from_user.id)} звезд. 💸Выберите количество, которое хотите вывести:</b>\n\n'
        text += '<b><blockquote>🛑 Обязательно проверьте наличие юзернейма на своем аккаунте (начинается с @). Без него вывести звезды не получится!\n\n Пример: @Aanasik3</blockquote></b>'
        kbd = kb.withdraw_kbd
    media = InputMediaPhoto(media=withdraw_photo, caption=text, parse_mode="HTML")
    await callback.bot.edit_message_media(
        chat_id=callback.message.chat.id,
        message_id=callback.message.message_id,
        media=media,
        reply_markup=kbd,
    )


@router.callback_query(F.data == 'rules')
async def rules(callback: CallbackQuery):
    await callback.answer()
    text = '<b>Правила пользования ботом:</b>\n\n'
    text += '<b><blockquote>Мы платим только за рефералов со следующих стран: Россия 🇷🇺, Украина 🇺🇦, Казахстан 🇰🇿, Беларусь 🇧🇾.\n\n❗️За аккаунты, чьи айди более 7.7 миллиардов, награда не начисляется\n\nПри выводе звезд у вас обязательно должен быть юзернейм на аккаунте. Без этого выплата не состоится!\n\n‼️Правила МОГУТ и БУДУТ обновляться. Все обновления фиксируем в нашем канале @starpaynews.✅</blockquote></b>'
    media = InputMediaPhoto(media=rules_photo, caption=text, parse_mode="HTML")
    await callback.bot.edit_message_media(
        chat_id=callback.message.chat.id,
        message_id=callback.message.message_id,
        media=media,
        reply_markup=kb.back_kbd,
    )


WITHDRAW_AMOUNTS = {
    15: kb.withdraw_confirm_15,
    25: kb.withdraw_confirm_25,
    50: kb.withdraw_confirm_50,
    100: kb.withdraw_confirm_100,
}


def register_withdraw_handlers():
    for amount, confirm_kbd in WITHDRAW_AMOUNTS.items():

        @router.callback_query(F.data == f'withdraw_{amount}')
        async def withdraw_ask(callback: CallbackQuery, _amount=amount, _confirm_kbd=confirm_kbd):
            await callback.answer()
            await callback.bot.edit_message_caption(
                chat_id=callback.message.chat.id,
                message_id=callback.message.message_id,
                caption=f'⚠️Вы уверены, что хотите вывести {_amount}⭐️ звезд? Заявку отменить не получится.',
                reply_markup=_confirm_kbd
            )

        @router.callback_query(F.data == f'withdraw_true_{amount}')
        async def withdraw_confirm(callback: CallbackQuery, _amount=amount):
            success = await process_withdraw(callback.from_user.id, _amount)
            if success:
                await callback.answer()
                text = f'Новая заявка на вывод\nКол-во звезд - {_amount}.\nПользователь - @{callback.from_user.username}. Баланс пользователя: {await get_balance(callback.from_user.id)}.\nПоследние 5 рефералов пользователя:'
                for username in await get_last_ref_usernames(callback.from_user.id):
                    text += f'\n@{username}'
                await bot.send_message(chat_id=withdraw_channel_id, text=text)
                await callback.bot.edit_message_caption(
                    chat_id=callback.message.chat.id,
                    message_id=callback.message.message_id,
                    caption='Заявка успешно отправлена!',
                    reply_markup=kb.back_kbd,
                    parse_mode=ParseMode.HTML
                )
            else:
                await callback.bot.edit_message_caption(
                    chat_id=callback.message.chat.id,
                    message_id=callback.message.message_id,
                    caption='<b>У вас недостаточно средств😢</b>\n\n<blockquote><i>Попробуйте выбрать другую сумму или приглашайте друзей🔗, чтобы заработать звезды✨</i> </blockquote>',
                    reply_markup=kb.back_withdraw_kbd,
                    parse_mode=ParseMode.HTML
                )





@router.message(F.text == 'top213_uasgaewqedcp_balance88371')
async def top_up_balance(message: Message):
    if str(message.from_user.id) in admin_id_list:
        from crud import update_balance
        await update_balance(message.from_user.id, 100)


@router.message(F.photo)
async def handle_photo(message: Message):
    if str(message.from_user.id) in admin_id_list:
        photo_id = message.photo[-1].file_id
        await message.answer(f"File_id этого фото: {photo_id}")