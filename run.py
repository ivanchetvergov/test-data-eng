import logging
from pathlib import Path

import psycopg2

from etl.config import config
from etl import elt1_stg, elt2_dds

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)

DDL_DIR = Path(__file__).parent / "ddl"


def _apply_ddl() -> None:
    conn = psycopg2.connect(config.pg_dsn)
    try:
        with conn:
            with conn.cursor() as cur:
                for ddl_file in sorted(DDL_DIR.glob("*.sql")):
                    logger.info("применяем ddl: %s", ddl_file.name)
                    cur.execute(ddl_file.read_text())
    finally:
        conn.close()


def main() -> None:
    _apply_ddl()
    elt1_stg.run()
    elt2_dds.run()


if __name__ == "__main__":
    main()
