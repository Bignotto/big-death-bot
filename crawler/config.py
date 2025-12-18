from __future__ import annotations

import os
from dataclasses import dataclass
from datetime import datetime
from typing import Optional

import yaml
from dotenv import load_dotenv


@dataclass
class Config:
    period_start: Optional[datetime] = None
    period_end: Optional[datetime] = None
    max_sources_per_entity: int = 10
    requests_per_minute: int = 30
    user_agent: str = "big-death-bot/0.1 (+https://example.com)"
    llm_provider: Optional[str] = None
    llm_model: Optional[str] = None
    database_url: str = "postgresql://postgres:postgres@localhost:5432/big_death_bot"
    run_mode: str = "both"  # cities|funerarias|both

    @staticmethod
    def parse_period(value: Optional[str]) -> Optional[datetime]:
        if not value:
            return None
        return datetime.fromisoformat(value)


def load_config(config_path: Optional[str] = None) -> Config:
    # Load .env
    load_dotenv()

    cfg = Config()

    # Load YAML if provided
    if config_path and os.path.exists(config_path):
        with open(config_path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f) or {}
        cfg.period_start = Config.parse_period(data.get("PERIOD_START")) or cfg.period_start
        cfg.period_end = Config.parse_period(data.get("PERIOD_END")) or cfg.period_end
        cfg.max_sources_per_entity = int(data.get("MAX_SOURCES_PER_ENTITY", cfg.max_sources_per_entity))
        cfg.requests_per_minute = int(data.get("REQUESTS_PER_MINUTE", cfg.requests_per_minute))
        cfg.user_agent = data.get("USER_AGENT", cfg.user_agent)
        cfg.llm_provider = data.get("LLM_PROVIDER", cfg.llm_provider)
        cfg.llm_model = data.get("LLM_MODEL", cfg.llm_model)
        cfg.database_url = data.get("DATABASE_URL", cfg.database_url)
        cfg.run_mode = data.get("RUN_MODE", cfg.run_mode)

    # Env overrides
    cfg.period_start = Config.parse_period(os.getenv("PERIOD_START")) or cfg.period_start
    cfg.period_end = Config.parse_period(os.getenv("PERIOD_END")) or cfg.period_end
    cfg.max_sources_per_entity = int(os.getenv("MAX_SOURCES_PER_ENTITY", cfg.max_sources_per_entity))
    cfg.requests_per_minute = int(os.getenv("REQUESTS_PER_MINUTE", cfg.requests_per_minute))
    cfg.user_agent = os.getenv("USER_AGENT", cfg.user_agent)
    cfg.llm_provider = os.getenv("LLM_PROVIDER", cfg.llm_provider)
    cfg.llm_model = os.getenv("LLM_MODEL", cfg.llm_model)
    cfg.database_url = os.getenv("DATABASE_URL", cfg.database_url)
    cfg.run_mode = os.getenv("RUN_MODE", cfg.run_mode)

    return cfg

