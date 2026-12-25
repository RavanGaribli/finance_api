import os
from collections.abc import AsyncIterator, Sequence
from typing import Any

import aiosqlite

DB_PATH: str = os.getenv("DB_PATH", "finance.db")

CREATE_TABLE_SQL: str = """
CREATE TABLE IF NOT EXISTS records (
    id       INTEGER PRIMARY KEY AUTOINCREMENT,
    title    TEXT    NOT NULL,
    amount   REAL    NOT NULL CHECK (amount > 0),
    type     TEXT    NOT NULL CHECK (type IN ('income', 'expense')),
    date     TEXT    NOT NULL,
    category TEXT    NOT NULL
)
"""


async def init_db() -> None:
    """Cədvəli (yoxdursa) yaradır. Startup zamanı çağırılır."""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(CREATE_TABLE_SQL)
        await db.commit()


async def get_db() -> AsyncIterator[aiosqlite.Connection]:
    """Hər sorğu üçün ayrı bağlantı verən FastAPI dependency."""
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        yield db


async def fetch_all(
    db: aiosqlite.Connection,
    query: str,
    params: Sequence[Any] = (),
) -> list[dict[str, Any]]:
    async with db.execute(query, params) as cursor:
        rows = await cursor.fetchall()
    return [dict(row) for row in rows]


async def fetch_one(
    db: aiosqlite.Connection,
    query: str,
    params: Sequence[Any] = (),
) -> dict[str, Any] | None:
    async with db.execute(query, params) as cursor:
        row = await cursor.fetchone()
    return dict(row) if row is not None else None


async def execute_insert(
    db: aiosqlite.Connection,
    query: str,
    params: Sequence[Any] = (),
) -> int:
    """INSERT icra edir və yeni sətrin id-sini qaytarır."""
    async with db.execute(query, params) as cursor:
        last_id: int | None = cursor.lastrowid
    await db.commit()
    if last_id is None:
        raise RuntimeError("INSERT zamanı id alınmadı")
    return last_id


async def execute_write(
    db: aiosqlite.Connection,
    query: str,
    params: Sequence[Any] = (),
) -> int:
    """UPDATE/DELETE icra edir və təsirlənən sətir sayını qaytarır."""
    async with db.execute(query, params) as cursor:
        affected: int = cursor.rowcount
    await db.commit()
    return affected