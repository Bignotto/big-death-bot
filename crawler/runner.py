from __future__ import annotations

from datetime import datetime, date
from typing import Iterable, Optional

from bs4 import BeautifulSoup

from .config import Config
from .db.conn import cursor
from .db.migrate import migrate
from .discovery.base import DiscoveryAdapter
from .extractors.base import ExtractResult, SourceAdapter
from .extractors.generic import GenericExtractor
from .http_client import HttpClient
from .logging import get_logger
from .models import Observation
from .utils import sha256_hex


logger = get_logger("runner")


def start_run(cfg: Config, params: dict, mode: str) -> int:
    with cursor(cfg.database_url) as cur:
        cur.execute(
            "INSERT INTO runs (started_at, params, mode) VALUES (NOW(), %s, %s) RETURNING id",
            (params, mode),
        )
        run_id = cur.fetchone()["id"]
        return run_id


def finish_run(cfg: Config, run_id: int):
    with cursor(cfg.database_url) as cur:
        cur.execute("UPDATE runs SET finished_at = NOW() WHERE id = %s", (run_id,))


def upsert_entity(cfg: Config, type_: str, name: str, city: Optional[str] = None, state: Optional[str] = None) -> int:
    with cursor(cfg.database_url) as cur:
        cur.execute(
            "SELECT id FROM entities WHERE type=%s AND name=%s AND COALESCE(city,'')=COALESCE(%s,'') AND COALESCE(state,'')=COALESCE(%s,'')",
            (type_, name, city, state),
        )
        row = cur.fetchone()
        if row:
            return row["id"]
        cur.execute(
            "INSERT INTO entities (type,name,city,state) VALUES (%s,%s,%s,%s) RETURNING id",
            (type_, name, city, state),
        )
        return cur.fetchone()["id"]


def upsert_source(cfg: Config, entity_id: int, url: str) -> int:
    with cursor(cfg.database_url) as cur:
        cur.execute("SELECT id FROM sources WHERE entity_id=%s AND url=%s", (entity_id, url))
        row = cur.fetchone()
        if row:
            return row["id"]
        cur.execute(
            "INSERT INTO sources (entity_id, url) VALUES (%s, %s) RETURNING id",
            (entity_id, url),
        )
        return cur.fetchone()["id"]


def update_source_meta(cfg: Config, source_id: int, status: str, etag: str | None, last_modified: str | None, content_hash: str | None):
    with cursor(cfg.database_url) as cur:
        cur.execute(
            "UPDATE sources SET status=%s, last_access=NOW(), etag=%s, last_modified=%s, content_hash=%s WHERE id=%s",
            (status, etag, last_modified, content_hash, source_id),
        )


def record_error(cfg: Config, run_id: int, entity_id: Optional[int], source_id: Optional[int], url: Optional[str], error_type: str, message: str):
    with cursor(cfg.database_url) as cur:
        cur.execute(
            "INSERT INTO errors (run_id, entity_id, source_id, url, error_type, message) VALUES (%s,%s,%s,%s,%s,%s)",
            (run_id, entity_id, source_id, url, error_type, message),
        )


def record_observation(cfg: Config, obs: Observation) -> Optional[int]:
    with cursor(cfg.database_url) as cur:
        try:
            cur.execute(
                """
                INSERT INTO observations
                (run_id, entity_id, source_id, source_url, period_start, period_end, date_event, count, content_hash, confidence, method)
                VALUES (%(run_id)s,%(entity_id)s,%(source_id)s,%(source_url)s,%(period_start)s,%(period_end)s,%(date_event)s,%(count)s,%(content_hash)s,%(confidence)s,%(method)s)
                ON CONFLICT DO NOTHING
                RETURNING id
                """,
                obs.model_dump(),
            )
            row = cur.fetchone()
            return row["id"] if row else None
        except Exception as e:
            record_error(cfg, obs.run_id, obs.entity_id, obs.source_id, obs.source_url, "db_error", str(e))
            return None


def choose_adapter(url: str, adapters: list[SourceAdapter]) -> SourceAdapter:
    for a in adapters:
        if a.matches(url):
            return a
    return GenericExtractor()


def run_pipeline(
    cfg: Config,
    discovery: DiscoveryAdapter,
    entities: list[tuple[str, str, Optional[str], Optional[str]]],  # (type,name,city,state)
    period_start: date,
    period_end: date,
):
    migrate(cfg.database_url)

    run_id = start_run(cfg, params={"period_start": str(period_start), "period_end": str(period_end)}, mode=cfg.run_mode)
    http = HttpClient(cfg.user_agent, cfg.requests_per_minute)
    adapters: list[SourceAdapter] = [GenericExtractor()]

    try:
        for type_, name, city, state in entities:
            entity_id = upsert_entity(cfg, type_, name, city, state)

            urls: Iterable[str] = []
            if type_ == "city":
                urls = discovery.discover_for_city(name.split("/")[0] if "/" in name else name, state)
            else:
                urls = discovery.discover_for_funeraria(name, city, state)

            for i, url in enumerate(urls):
                if i >= cfg.max_sources_per_entity:
                    break
                source_id = upsert_source(cfg, entity_id, url)

                res = http.fetch(url)
                if res.status_code in (0, 451, 999):
                    record_error(cfg, run_id, entity_id, source_id, url, "fetch_skipped", f"status={res.status_code}")
                    update_source_meta(cfg, source_id, "skipped", res.etag, res.last_modified, None)
                    continue
                if res.status_code >= 400 or not res.content:
                    record_error(cfg, run_id, entity_id, source_id, url, "fetch_failed", f"status={res.status_code}")
                    update_source_meta(cfg, source_id, "error", res.etag, res.last_modified, None)
                    continue

                content_hash = sha256_hex(res.content)
                update_source_meta(cfg, source_id, "ok", res.etag, res.last_modified, content_hash)

                adapter = choose_adapter(url, adapters)
                try:
                    ext: ExtractResult = adapter.extract(url, res.content, period_start, period_end)
                except Exception as e:
                    record_error(cfg, run_id, entity_id, source_id, url, "extract_error", str(e))
                    continue

                if not ext.is_obituary:
                    continue

                obs = Observation(
                    run_id=run_id,
                    entity_id=entity_id,
                    source_id=source_id,
                    source_url=url,
                    period_start=period_start,
                    period_end=period_end,
                    date_event=None,
                    count=ext.count_in_period,
                    content_hash=content_hash,
                    confidence=ext.confidence,
                    method=ext.method,
                )
                record_observation(cfg, obs)
    finally:
        http.close()
        finish_run(cfg, run_id)


def report_aggregate(cfg: Config, period_start: date, period_end: date) -> list[dict]:
    with cursor(cfg.database_url) as cur:
        cur.execute(
            """
            SELECT e.type, e.name, COALESCE(SUM(o.count),0) as total
            FROM entities e
            LEFT JOIN observations o ON o.entity_id = e.id AND o.period_start = %s AND o.period_end = %s
            GROUP BY e.id
            ORDER BY total DESC, e.name
            """,
            (period_start, period_end),
        )
        return list(cur.fetchall())


def seed_from_yaml(cfg: Config, yaml_path: str):
    from .discovery.yaml_seed import YamlSeedDiscovery

    migrate(cfg.database_url)
    disc = YamlSeedDiscovery(yaml_path)
    # Cities
    cities = disc.data.get("cities", {})
    for city_key, urls in cities.items():
        city, state = (city_key.split("/", 1) + [None])[:2] if "/" in city_key else (city_key, None)
        entity_id = upsert_entity(cfg, "city", city_key, city, state)
        for url in urls:
            upsert_source(cfg, entity_id, url)
    # Funerarias
    funs = disc.data.get("funerarias", {})
    for fun_key, urls in funs.items():
        # key form: Name or Name::City/UF
        name = fun_key.split("::", 1)[0]
        entity_id = upsert_entity(cfg, "funeraria", name, None, None)
        for url in urls:
            upsert_source(cfg, entity_id, url)

