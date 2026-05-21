"""协议相关的数据服务层函数。

本模块负责数据库读取等后端逻辑，供前端状态层调用。
"""

import sqlite3
from typing import Any

from protocolManager.db import DB_PATH


def list_tables() -> list[str]:
    """返回当前 SQLite 数据库中的业务表名列表。"""
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.execute(
            """
            SELECT name
            FROM sqlite_master
            WHERE type = 'table' AND name NOT LIKE 'sqlite_%'
            ORDER BY name
            """
        )
        return [row[0] for row in cursor.fetchall()]


def fetch_table_rows(table_name: str, limit: int = 100) -> list[dict[str, Any]]:
    """按表名读取数据，返回字典列表。"""
    all_tables = list_tables()
    if table_name not in all_tables:
        raise ValueError(f"表不存在: {table_name}")

    safe_limit = max(1, min(limit, 500))

    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            f'SELECT * FROM "{table_name}" LIMIT ?',
            (safe_limit,),
        ).fetchall()

    return [dict(row) for row in rows]
