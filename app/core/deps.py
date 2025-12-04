from clickhouse_connect import get_client
from app.core.config import settings


def get_ch_client():
    client = get_client(
        host=settings.CLICKHOUSE_HOST,
        port=settings.CLICKHOUSE_PORT,
        username=settings.CLICKHOUSE_USER,
        password=settings.CLICKHOUSE_PASSWORD,
        database=settings.CLICKHOUSE_DATABASE,
    )
    try:
        yield client
    finally:
        client.close()
