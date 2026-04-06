from __future__ import annotations

from typing import Any

import psycopg2
from psycopg2.extensions import connection


class DBClient:
    def __init__(self, config: dict[str, Any]):
        self._connection: connection = psycopg2.connect(**config)
        self._connection.autocommit = True

    def execute(self, query: str, params: tuple[Any, ...] = ()) -> None:
        with self._connection.cursor() as cursor:
            cursor.execute(query, params)

    def fetch_one(self, query: str, params: tuple[Any, ...] = ()) -> tuple[Any, ...] | None:
        with self._connection.cursor() as cursor:
            cursor.execute(query, params)
            return cursor.fetchone()

    def close(self) -> None:
        self._connection.close()
