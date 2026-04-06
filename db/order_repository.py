from __future__ import annotations

from dataclasses import dataclass

from db.db_client import DBClient


@dataclass(frozen=True)
class OrderRecord:
    order_id: int
    customer_name: str
    status: str


class OrderRepository:
    def __init__(self, db_client: DBClient):
        self._db_client = db_client

    def create_schema(self) -> None:
        self._db_client.execute(
            """
            CREATE TABLE IF NOT EXISTS orders (
                id SERIAL PRIMARY KEY,
                customer_name VARCHAR(255) NOT NULL,
                status VARCHAR(32) NOT NULL,
                created_at TIMESTAMP NOT NULL DEFAULT NOW()
            )
            """
        )

    def truncate(self) -> None:
        self._db_client.execute("TRUNCATE TABLE orders RESTART IDENTITY")

    def create_order(self, customer_name: str, status: str = "New") -> int:
        row = self._db_client.fetch_one(
            """
            INSERT INTO orders (customer_name, status)
            VALUES (%s, %s)
            RETURNING id
            """,
            (customer_name, status),
        )
        if row is None:
            raise RuntimeError("Failed to create order")
        return int(row[0])

    def get_order_status(self, order_id: int) -> str | None:
        row = self._db_client.fetch_one(
            "SELECT status FROM orders WHERE id = %s",
            (order_id,),
        )
        return None if row is None else str(row[0])

    def get_order(self, order_id: int) -> OrderRecord | None:
        row = self._db_client.fetch_one(
            """
            SELECT id, customer_name, status
            FROM orders
            WHERE id = %s
            """,
            (order_id,),
        )
        if row is None:
            return None
        return OrderRecord(order_id=int(row[0]), customer_name=str(row[1]), status=str(row[2]))

    def update_status(self, order_id: int, status: str) -> None:
        self._db_client.execute(
            "UPDATE orders SET status = %s WHERE id = %s",
            (status, order_id),
        )
