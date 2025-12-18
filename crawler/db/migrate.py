from __future__ import annotations

import pathlib
from .conn import cursor


def migrate(database_url: str):
    schema_path = pathlib.Path(__file__).with_name("schema.sql")
    sql = schema_path.read_text(encoding="utf-8")
    with cursor(database_url) as cur:
        cur.execute(sql)

