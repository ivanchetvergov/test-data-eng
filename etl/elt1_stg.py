"""ELT 1: REST API -> STG layer"""

import logging
from datetime import datetime, timezone

import requests
from psycopg2.extras import execute_values

from etl.config import config
from etl.db import transaction

logger = logging.getLogger(__name__)


def _fetch_posts() -> list[dict]:
    response = requests.get(config.source_url, timeout=10)
    response.raise_for_status()
    return response.json()


def _load_to_stg(posts: list[dict]) -> None:
    load_dt = datetime.now(timezone.utc)
    rows = [
        (p["id"], p["userId"], p["title"], p["body"], load_dt, config.record_source)
        for p in posts
    ]
    with transaction(config.pg_dsn) as cur:
        # полная перезагрузка - stg это сырой снимок источника
        cur.execute("TRUNCATE stg.posts")
        execute_values(
            cur,
            "INSERT INTO stg.posts (id, user_id, title, body, _load_dt, _source) VALUES %s",
            rows,
        )
    logger.info("stg.posts: загружено %d строк", len(rows))


def run() -> None:
    logger.info("elt 1 - источник: %s", config.source_url)
    posts = _fetch_posts()
    logger.info("получено %d записей", len(posts))
    _load_to_stg(posts)
    logger.info("elt 1 завершён")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    run()
