from contextlib import contextmanager
from typing import Generator

import psycopg2
import psycopg2.extensions


@contextmanager
def transaction(dsn: str) -> Generator[psycopg2.extensions.cursor, None, None]:
    # при ошибке внутри блока psycopg2 сам откатит транзакцию
    conn = psycopg2.connect(dsn)
    try:
        with conn:
            with conn.cursor() as cur:
                yield cur
    finally:
        conn.close()
