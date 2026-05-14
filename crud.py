import aiosqlite

DB_NAME = 'sqlite3_base.db'


async def create_db():
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute('''CREATE TABLE IF NOT EXISTS users (
            id integer PRIMARY KEY,
            telegram_id integer NOT NULL,
            balance integer,
            subscribed boolean,
            referer_id integer,
            is_paid_for boolean
        );''')
        await db.commit()


async def user_exists(user_id: int) -> bool:
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute('SELECT 1 FROM users WHERE telegram_id = ?', (user_id,))
        return await cursor.fetchone() is not None


async def get_users_count() -> int:
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute('SELECT COUNT(*) FROM users')
        row = await cursor.fetchone()
        return row[0]


async def insert_user(user_id: int, ref: int):
    async with aiosqlite.connect(DB_NAME) as db:
        count = await get_users_count()
        await db.execute(
            'INSERT INTO users VALUES (?, ?, ?, ?, ?, ?)',
            (count + 1, user_id, 0, False, ref, False)
        )
        await db.commit()


async def get_balance(user_id: int) -> int:
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute('SELECT balance FROM users WHERE telegram_id = ?', (user_id,))
        row = await cursor.fetchone()
        return round(row[0],1)


async def update_balance(user_id: int, amount):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute(
            'UPDATE users SET balance = balance + ? WHERE telegram_id = ?', (amount, user_id)
        )
        await db.commit()


async def get_subscribed(user_id: int) -> bool:
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute('SELECT subscribed FROM users WHERE telegram_id = ?', (user_id,))
        row = await cursor.fetchone()
        return row[0]


async def set_subscribed(user_id: int):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute('UPDATE users SET subscribed = 1 WHERE telegram_id = ?', (user_id,))
        await db.commit()


async def get_referer_and_paid(user_id: int) -> tuple[int, bool]:
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute(
            'SELECT referer_id, is_paid_for FROM users WHERE telegram_id = ?', (user_id,)
        )
        row = await cursor.fetchone()
        return row[0], row[1]


async def set_is_paid_for(user_id: int, value: bool):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute('UPDATE users SET is_paid_for = ? WHERE telegram_id = ?', (value, user_id))
        await db.commit()


async def get_refs_count(user_id: int) -> int:
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute(
            'SELECT COUNT(*) FROM users WHERE referer_id = ? AND is_paid_for = 1', (user_id,)
        )
        row = await cursor.fetchone()
        return row[0]


async def get_last_ref_ids(user_id: int, limit: int = 5) -> list[int]:
    async with aiosqlite.connect(DB_NAME) as db:
        count = await get_refs_count(user_id)
        offset = max(count - limit, 0)
        cursor = await db.execute(
            'SELECT telegram_id FROM users WHERE referer_id = ? LIMIT ? OFFSET ?',
            (user_id, limit, offset)
        )
        rows = await cursor.fetchall()
        return [row[0] for row in rows]


async def withdraw_balance(user_id: int, amount: int):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute(
            'UPDATE users SET balance = balance - ? WHERE telegram_id = ?', (amount, user_id)
        )
        await db.commit()