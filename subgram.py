from aiohttp import ClientSession
from config import SUBGRAM_KEY


async def get_sponsors(user_id, chat_id):
    async with ClientSession() as session:
        headers = {'Auth': SUBGRAM_KEY}
        data = {'chat_id': chat_id, 'user_id': user_id, 'get_links': 1}
        async with session.post('https://api.subgram.org/get-sponsors', headers=headers, json=data) as response:
            resp = await response.json()
            if response.status == 200:
                print(f'{user_id} получил спонсоров')
                return resp.get('links')
            print(f'{user_id} НЕ получил спонсоров')
            return None


async def check_user_subscriptions(user_id, sponsors):
    async with ClientSession() as session:
        headers = {'Auth': SUBGRAM_KEY}
        data = {'user_id': user_id, 'links': sponsors}
        async with session.post('https://api.subgram.org/get-user-subscriptions', headers=headers, json=data) as response:
            resp = await response.json()
            if response.status == 200:
                for sponsor in resp['additional']['sponsors']:
                    if sponsor['status'] == 'unsubscribed':
                        return False
                return True
            return False


async def get_task(user_id, chat_id):
    async with ClientSession() as session:
        headers = {'Auth': SUBGRAM_KEY}
        data = {'chat_id': chat_id, 'user_id': user_id, 'get_links': 1, 'action': 'newtask', 'max_sponsors': 1, 'exclude_ads_ids':[173562, 171694]}
        async with session.post('https://api.subgram.org/get-sponsors', headers=headers, json=data) as response:
            resp = await response.json()
            if response.status == 200:
                print(f'{user_id} получил задание')
                return resp.get('links')
            print(f'{user_id} НЕ получил задание')
            return None