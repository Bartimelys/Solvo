from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class AppSettings:
    base_url: str
    headless: bool
    postgres_host: str
    postgres_port: int
    postgres_db: str
    postgres_user: str
    postgres_password: str
    secret_key: str

    @property
    def db_config(self) -> dict[str, str | int]:
        return {
            "host": self.postgres_host,
            "port": self.postgres_port,
            "dbname": self.postgres_db,
            "user": self.postgres_user,
            "password": self.postgres_password,
        }


def load_settings() -> AppSettings:
    return AppSettings(
        base_url=os.getenv("BASE_URL", "http://127.0.0.1:5001"),
        headless=os.getenv("HEADLESS", "true").lower() == "true",
        postgres_host=os.getenv("POSTGRES_HOST", "127.0.0.1"),
        postgres_port=int(os.getenv("POSTGRES_PORT", "5432")),
        postgres_db=os.getenv("POSTGRES_DB", "orders_db"),
        postgres_user=os.getenv("POSTGRES_USER", "orders_user"),
        postgres_password=os.getenv("POSTGRES_PASSWORD", "orders_password"),
        secret_key=os.getenv("APP_SECRET_KEY", "orders-demo-secret"),
    )
