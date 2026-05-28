from dataclasses import dataclass
import os

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Config:
    pg_dsn: str
    source_url: str = "https://jsonplaceholder.typicode.com/posts/"
    record_source: str = "jsonplaceholder"


def get_config() -> Config:
    pg_dsn = os.getenv("PG_DSN")
    if not pg_dsn:
        raise EnvironmentError("переменная окружения PG_DSN не задана")
    return Config(pg_dsn=pg_dsn)


config = get_config()
