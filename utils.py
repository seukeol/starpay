from itertools import filterfalse

from aiogram import Bot
from aiogram.enums import ParseMode
from config import BOT_TOKEN,  FLYER_KEY, SUBGRAM_KEY
import aiosqlite
from aiohttp import ClientSession
import json


bot = Bot(token=BOT_TOKEN)


DB_NAME = 'sqlite3_base.db'


async def create_db():
     async with aiosqlite.connect(DB_NAME) as database:
          sql_request = '''CREATE TABLE IF NOT EXISTS clients (
             id integer PRIMARY KEY,
             telegram_id integer NOT NULL,
             balance integer,
             subscribed boolean,
             referer_id integer,
             is_paid_for boolean
         );'''
          await database.execute(sql_request)
          await database.commit()

          sql_request = 'SELECT * FROM users WHERE telegram_id = 0'
          cursor = await database.execute(sql_request)
          calls = await cursor.fetchall()
          if not calls:
               sql_request = 'INSERT INTO users VALUES (?, ?, ?, ?, ?, ?)'
               await database.execute(sql_request, (1, 0, 0, False, 0, False))
               await database.commit()

#async def is_subscribed(user_id, zxc=0):
#     user_channel_status_list = []
#     for i in channels_id_list:
#          user_channel_status_list.append(await bot.get_chat_member(chat_id=i, user_id=user_id))
#     for j in user_channel_status_list:
#          if j.status == 'left':
#               return False
     #if zxc:
     #     async with aiosqlite.connect(DB_NAME) as database:
     #          sql_request = f'SELECT referer_id, is_paid_for FROM users WHERE telegram_id = {user_id}'
     #          response = await database.execute(sql_request)
     #          cursor = await response.fetchall()
     #          if not cursor[0][1]:
     #               await db_update_is_paid_for(user_id, 1)
     #               if cursor[0][0]:
     #                    await db_update_balance(cursor[0][0], 3, user_id)


#async with ClientSession() as session:
#    data = {'user_id': user_id,
#            'key': FLYER_KEY,
#            "message": {
#                "text": "✨Наши спонсоры:",
#                "button_bot": "🤖Запустить бота",
#                "button_channel": "📢Подписаться на канал",
#                "button_boost": "🚀Дать каналу буст",
#                "button_url": "🔗Перейти на сайт",
#            }
#            }
#    async with session.post('https://api.flyerservice.io/check', data=json.dumps(data)) as response:
#        resp = await response.json()
#        print(resp)
#        if resp['skip'] == False:
#            return False
#     await db_update_subscribed(user_id)
#     return True

async def get_sponsors(user_id, chat_id):
    async with ClientSession() as session:
        HEADERS = {'Auth': SUBGRAM_KEY}
        data = {
            'chat_id': chat_id,
            'user_id': user_id,
            'get_links':1
                }
        async with session.post('https://api.subgram.org/get-sponsors',headers=HEADERS, json=data) as response:
            resp = await response.json()
            if response.status == 200:
                try:
                    return resp['links']
                except:
                    print(response.status)
                    print(resp)
                    return
            else:
                print(response.status)
                print(resp)
                return
async def check_user_subscriptions(user_id, sponsors):
    async with ClientSession() as session:
        HEADERS = {'Auth': SUBGRAM_KEY}
        data = {
            'user_id': user_id,
            'links':sponsors
                }
        async with session.post('https://api.subgram.org/get-user-subscriptions',headers=HEADERS, json=data) as response:
            resp = await response.json()
            if response.status == 200:
                for sponsor in resp['additional']['sponsors']:
                    if sponsor['status'] == 'unsubscribed':
                        return False
                return True
            else:
                return False



async def is_subscribed(user_id, zxc=0):
    async with aiosqlite.connect(DB_NAME) as database:
        sql_request = f'SELECT subscribed FROM users WHERE telegram_id = {user_id}'
        response = await database.execute(sql_request)
        cursor = await response.fetchall()
        return cursor[0][0]


async def db_add(user_id, ref):
     async with aiosqlite.connect(DB_NAME) as database:
          sql_request = 'SELECT telegram_id FROM users'
          cursor = await database.execute(sql_request)
          calls = await cursor.fetchall()
          existing_ids = [user[0] for user in calls]
          if not ref:
               ref = 0
          else:
               ref = int(ref)
          if user_id not in existing_ids:
               print(1)
               try:
                    print(2)
                    sql_request = 'INSERT INTO users VALUES (?, ?, ?, ?, ?, ?)'
                    await database.execute(sql_request, (len(calls) + 1, user_id, 0, False, ref, False))
                    await database.commit()
                    print(3)
               except Exception as E:
                    print(E)

async def get_refs(user_id):
     async with aiosqlite.connect(DB_NAME) as database:
          sql_request = f'SELECT COUNT(*) FROM users WHERE referer_id = {user_id} AND is_paid_for = 1'
          response = await database.execute(sql_request)
          cursor = await response.fetchall()
          resp_text = cursor[0][0]
          return resp_text

async def get_balance(user_id):
     async with aiosqlite.connect(DB_NAME) as database:
          sql_request = f'SELECT balance FROM users WHERE telegram_id = {user_id}'
          response = await database.execute(sql_request)
          cursor = await response.fetchall()
          resp_text = cursor[0][0]
          return resp_text

async def db_update_subscribed(user_id):
     async with aiosqlite.connect(DB_NAME) as database:
              sub_request = f'SELECT subscribed FROM users WHERE telegram_id = {user_id}'
              response = await database.execute(sub_request)
              cursor = await response.fetchall()
              resp_text = cursor[0][0]
              if not resp_text:
                   sub_status = True
                   sql_request = f'UPDATE users SET subscribed = {sub_status} WHERE telegram_id = {user_id}'
                   await database.execute(sql_request)
                   await database.commit()
                   sub_request = f'SELECT referer_id, is_paid_for FROM users WHERE telegram_id = {user_id}'
                   response = await database.execute(sub_request)
                   cursor = await response.fetchall()
                   if not cursor[0][1]:
                        await db_update_balance(cursor[0][0], 3, user_id)
                   return sub_status
              else:
                   return True


#async def db_update_subscribed(user_id):
#     async with aiosqlite.connect(DB_NAME) as database:
#          sub_request = f'SELECT subscribed FROM users WHERE telegram_id = {user_id}'
#          response = await database.execute(sub_request)
#          cursor = await response.fetchall()
#          resp_text = cursor[0][0]
#          if not resp_text:
#               sub_status = await is_subscribed(user_id)
#               sql_request = f'UPDATE users SET subscribed = {sub_status} WHERE telegram_id = {user_id}'
#               await database.execute(sql_request)
#               await database.commit()
#               return sub_status
#          else:
#               return True

async def db_update_is_paid_for(user_id, value):
     async with aiosqlite.connect(DB_NAME) as database:
          sql_request = f'UPDATE users SET is_paid_for = {value} WHERE telegram_id = {user_id}'
          await database.execute(sql_request)
          await database.commit()


async def db_update_balance(user_id, amount, referal):
     async with aiosqlite.connect(DB_NAME) as database:
          if referal < 7_700_000_000:
               sql_request = f'UPDATE users SET balance = balance + {amount} WHERE telegram_id = {user_id}'
               await database.execute(sql_request)
               await database.commit()
               if user_id != 0:
                    await db_update_is_paid_for(referal, True)
                    referal_user = await bot.get_chat(referal)
                    await bot.send_message(chat_id=user_id, text = f'🎉Поздравляем, По вашей ссылке зашел <b>{referal_user.first_name}</b>. <blockquote>На ваш баланс зачислено 3 звезды ⭐️</blockquote>', parse_mode=ParseMode.HTML)
          else:
               await db_update_is_paid_for(referal, True)
               if referal:
                referal_user = await bot.get_chat(referal)
                await bot.send_message(chat_id=user_id,
                                       text=f'По вашей ссылке перешел реферал <b>{referal_user.first_name}</b>, но к сожалению он не подходит для условий оплаты😢 <blockquote>Подробнее с условиями можете ознакомиться в разделе "Правила"</blockquote>',
                                       parse_mode=ParseMode.HTML)


async def withdraw_balance(user_id, amount):
     async with aiosqlite.connect(DB_NAME) as database:
          sql_request = f'UPDATE users SET balance = balance - {amount} WHERE telegram_id = {user_id}'
          await database.execute(sql_request)
          await database.commit()

async def get_last_refs(user_id):
    async with aiosqlite.connect(DB_NAME) as database:
        ref_amount = await get_refs(user_id)
        offset = ref_amount - 5 if ref_amount >= 5 else 0
        request = f'''
            SELECT telegram_id 
            FROM users 
            WHERE referer_id = {user_id} 
            LIMIT 5 OFFSET {offset}
        '''
        response = await database.execute(request)
        rows = await response.fetchall()
        usernames = []
        for row in rows:
            referal_id = row[0]
            referal_user = await bot.get_chat(referal_id)
            usernames.append(referal_user.username)
        return usernames