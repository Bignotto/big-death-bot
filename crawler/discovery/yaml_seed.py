from __future__ import annotations

from typing import Dict, Iterable, List

import yaml

from .base import DiscoveryAdapter


class YamlSeedDiscovery(DiscoveryAdapter):
    def __init__(self, path: str):
        with open(path, "r", encoding="utf-8") as f:
            self.data: Dict = yaml.safe_load(f) or {}

    def discover_for_city(self, city: str, state: str | None = None) -> Iterable[str]:
        key = f"{city}/{state}" if state else city
        urls: List[str] = self.data.get("cities", {}).get(key, [])
        return urls

    def discover_for_funeraria(self, name: str, city: str | None = None, state: str | None = None) -> Iterable[str]:
        key = name if not city else f"{name}::{city}/{state}" if state else f"{name}::{city}"
        urls: List[str] = self.data.get("funerarias", {}).get(key, [])
        return urls

