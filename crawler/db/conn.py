from __future__ import annotations

import contextlib
from typing import Iterator

import psycopg2
from psycopg2.extras import RealDictCursor


def get_conn(database_url: str):
    return psycopg2.connect(database_url)


@contextlib.contextmanager
def cursor(database_url: str) -> Iterator[psycopg2.extensions.cursor]:
    conn = get_conn(database_url)
    try:
        with conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                yield cur
    finally:
        conn.close()

