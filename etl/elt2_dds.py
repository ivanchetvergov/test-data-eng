"""ELT 2: STG -> DDS layer (Data Vault 2.0)"""

import logging
from datetime import datetime, timezone

import psycopg2
from psycopg2.extras import execute_values

from etl.config import config
from etl.db import transaction
from etl.hashing import make_hash_key, make_hash_diff

logger = logging.getLogger(__name__)


def _read_stg(cur: psycopg2.extensions.cursor) -> list[dict]:
    cur.execute("SELECT id, user_id, title, body FROM stg.posts")
    columns = [desc[0] for desc in cur.description]
    return [dict(zip(columns, row)) for row in cur.fetchall()]


def _load_hub_post(cur: psycopg2.extensions.cursor, records: list[dict], load_dt: datetime) -> None:
    rows = [
        (psycopg2.Binary(make_hash_key(r["id"])), r["id"], load_dt, config.record_source)
        for r in records
    ]
    execute_values(
        cur,
        """
        INSERT INTO dds.hub_post (post_hk, post_bk, load_dt, record_src)
        VALUES %s
        ON CONFLICT (post_hk) DO NOTHING
        """,
        rows,
    )
    logger.info("hub_post: %d строк", len(rows))


def _load_hub_user(cur: psycopg2.extensions.cursor, records: list[dict], load_dt: datetime) -> None:
    unique_user_ids = {r["user_id"] for r in records}
    rows = [
        (psycopg2.Binary(make_hash_key(uid)), uid, load_dt, config.record_source)
        for uid in unique_user_ids
    ]
    execute_values(
        cur,
        """
        INSERT INTO dds.hub_user (user_hk, user_bk, load_dt, record_src)
        VALUES %s
        ON CONFLICT (user_hk) DO NOTHING
        """,
        rows,
    )
    logger.info("hub_user: %d строк", len(rows))


def _load_link_post_user(cur: psycopg2.extensions.cursor, records: list[dict], load_dt: datetime) -> None:
    rows = [
        (
            psycopg2.Binary(make_hash_key(r["id"], r["user_id"])),
            psycopg2.Binary(make_hash_key(r["id"])),
            psycopg2.Binary(make_hash_key(r["user_id"])),
            load_dt,
            config.record_source,
        )
        for r in records
    ]
    execute_values(
        cur,
        """
        INSERT INTO dds.link_post_user (post_user_hk, post_hk, user_hk, load_dt, record_src)
        VALUES %s
        ON CONFLICT (post_user_hk) DO NOTHING
        """,
        rows,
    )
    logger.info("link_post_user: %d строк", len(rows))


def _sat_row(hk: bytes, hd: bytes, load_dt: datetime, r: dict) -> tuple:
    return (psycopg2.Binary(hk), load_dt, config.record_source, psycopg2.Binary(hd), r["title"], r["body"])


def _load_sat_post(cur: psycopg2.extensions.cursor, records: list[dict], load_dt: datetime) -> None:
    # читаем актуальное состояние сателлита, чтобы понять что изменилось
    cur.execute("SELECT post_hk, hash_diff FROM dds.sat_post WHERE load_end_dt IS NULL")
    current: dict[bytes, bytes] = {bytes(row[0]): bytes(row[1]) for row in cur.fetchall()}

    to_close: list[bytes] = []
    to_insert: list[tuple] = []

    for r in records:
        hk = make_hash_key(r["id"])
        hd = make_hash_diff(r["title"], r["body"])
        existing_hd = current.get(hk)

        if existing_hd is None:
            to_insert.append(_sat_row(hk, hd, load_dt, r))
        elif existing_hd != hd:
            # атрибуты изменились - закрываем старую версию, вставляем новую
            to_close.append(hk)
            to_insert.append(_sat_row(hk, hd, load_dt, r))

    if to_close:
        cur.executemany(
            "UPDATE dds.sat_post SET load_end_dt = %s WHERE post_hk = %s AND load_end_dt IS NULL",
            [(load_dt, psycopg2.Binary(hk)) for hk in to_close],
        )
        logger.info("sat_post: закрыто %d устаревших записей", len(to_close))

    if to_insert:
        execute_values(
            cur,
            """
            INSERT INTO dds.sat_post (post_hk, load_dt, record_src, hash_diff, title, body)
            VALUES %s
            """,
            to_insert,
        )

    logger.info("sat_post: вставлено %d записей", len(to_insert))


def run() -> None:
    logger.info("elt 2 - stg -> dds")
    load_dt = datetime.now(timezone.utc)

    with transaction(config.pg_dsn) as cur:
        records = _read_stg(cur)
        logger.info("прочитано %d записей из stg", len(records))

        _load_hub_post(cur, records, load_dt)
        _load_hub_user(cur, records, load_dt)
        _load_link_post_user(cur, records, load_dt)
        _load_sat_post(cur, records, load_dt)

    logger.info("elt 2 завершён")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    run()
