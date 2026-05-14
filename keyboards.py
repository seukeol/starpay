from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, CopyTextButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from config import our_sponsors
get_stars_kbd = InlineKeyboardMarkup(inline_keyboard=[
    [(InlineKeyboardButton(text='Получить звезды⭐', callback_data='main_menu_first'))]
])

async def build_channels_kbd(sponsors):
    c=0
    builder = InlineKeyboardBuilder()
    if our_sponsors:
        for sponsor in our_sponsors:
            c += 1
            builder.add(InlineKeyboardButton(text=f'📢 Спонсор {c}', url=sponsor))

    for sponsor in sponsors:
        c+=1
        builder.add(InlineKeyboardButton(text=f'📢 Спонсор {c}', url=sponsor))
    builder.add(InlineKeyboardButton(text='Подписался ✅', callback_data='check_subs'))
    builder.adjust(1)
    kbd=builder.as_markup()
    return kbd

async def build_subgram_task_kbd(sponsors):
    c=0
    builder = InlineKeyboardBuilder()
    for sponsor in sponsors:
        c+=1
        builder.add(InlineKeyboardButton(text=f'📢 Спонсор {c}', url=sponsor))
    builder.add(InlineKeyboardButton(text='Подписался ✅', callback_data='check_subgram_task'))
    builder.add((InlineKeyboardButton(text='🔙Назад', callback_data='tasks')))
    builder.adjust(1)
    kbd=builder.as_markup()
    return kbd

subbed_kbd = InlineKeyboardMarkup(inline_keyboard=[
[InlineKeyboardButton(text='Подписался ✅', callback_data='check_subs')]
])

main_menu_kbd = InlineKeyboardMarkup(inline_keyboard=[
    [(InlineKeyboardButton(text='📱Профиль', callback_data='profile'))],
    [(InlineKeyboardButton(text='🏗Задания', callback_data='tasks'))],
    [(InlineKeyboardButton(text='💰Подать заявку на вывод', callback_data='withdraw'))],
    [InlineKeyboardButton(text='📝Правила', callback_data='rules'), InlineKeyboardButton(text='🔴 Поддержка', callback_data='support')],
])

back_kbd = InlineKeyboardMarkup(inline_keyboard=[
    [(InlineKeyboardButton(text='↩️ Назад в главное меню', callback_data='main_menu'))],
    ])

profile_kbd = InlineKeyboardMarkup(inline_keyboard=[
    [(InlineKeyboardButton(text='🔗 Получить мою реферальную ссылку', callback_data='get_ref_link'))],
    [(InlineKeyboardButton(text='↩️ Назад в главное меню', callback_data='main_menu'))],
])

tasks_kbd = InlineKeyboardMarkup(inline_keyboard=[
    [(InlineKeyboardButton(text='♦️ Задания с подпиской', callback_data='subgram_tasks'))],
    [(InlineKeyboardButton(text='↩️ Назад в главное меню', callback_data='main_menu'))],
])

tasks_back_kbd = InlineKeyboardMarkup(inline_keyboard=[
    [(InlineKeyboardButton(text='🔙Назад', callback_data='tasks'))]
])

subgram_next_or_back_kbd = InlineKeyboardMarkup(inline_keyboard=[
    [(InlineKeyboardButton(text='Следующее задание', callback_data='subgram_tasks'))],
    [(InlineKeyboardButton(text='↩️ Назад в главное меню', callback_data='main_menu'))],
])

profile_back_kbd = InlineKeyboardMarkup(inline_keyboard=[
    [(InlineKeyboardButton(text='🔙Назад', callback_data='profile'))],
    ])



withdraw_kbd = InlineKeyboardMarkup(inline_keyboard=[
    [(InlineKeyboardButton(text='15⭐ (🧸)', callback_data='withdraw_15'))],
    [(InlineKeyboardButton(text='25⭐ (🎁)', callback_data='withdraw_25'))],
    [(InlineKeyboardButton(text='50⭐ (🚀)', callback_data='withdraw_50'))],
    [(InlineKeyboardButton(text='100⭐ (💎)', callback_data='withdraw_100'))],
    [(InlineKeyboardButton(text='↩️ Назад в главное меню', callback_data='main_menu'))],
    ])

back_withdraw_kbd = InlineKeyboardMarkup(inline_keyboard=[
    [(InlineKeyboardButton(text='🔙 Назад', callback_data='withdraw'))],
    ])

withdraw_confirm_15 = InlineKeyboardMarkup(inline_keyboard=[
    [(InlineKeyboardButton(text='Подтвердить✅', callback_data='withdraw_true_15'))],
    [(InlineKeyboardButton(text='🔙 Назад', callback_data='withdraw'))],
    ])

withdraw_confirm_25 = InlineKeyboardMarkup(inline_keyboard=[
    [(InlineKeyboardButton(text='Подтвердить✅', callback_data='withdraw_true_25'))],
    [(InlineKeyboardButton(text='🔙Назад', callback_data='withdraw'))],
    ])

withdraw_confirm_50 = InlineKeyboardMarkup(inline_keyboard=[
    [(InlineKeyboardButton(text='Подтвердить✅', callback_data='withdraw_true_50'))],
    [(InlineKeyboardButton(text='🔙Назад', callback_data='withdraw'))],
    ])

withdraw_confirm_100 = InlineKeyboardMarkup(inline_keyboard=[
    [(InlineKeyboardButton(text='Подтвердить✅', callback_data='withdraw_true_100'))],
    [(InlineKeyboardButton(text='🔙Назад', callback_data='withdraw'))],
    ])