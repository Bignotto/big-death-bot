from __future__ import annotations

from typing import Iterable


class DiscoveryAdapter:
    def discover_for_city(self, city: str, state: str | None = None) -> Iterable[str]:
        raise NotImplementedError

    def discover_for_funeraria(self, name: str, city: str | None = None, state: str | None = None) -> Iterable[str]:
        raise NotImplementedError

