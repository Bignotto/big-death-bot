from __future__ import annotations

import argparse
from datetime import date
from typing import List, Optional

from .config import load_config
from .discovery.yaml_seed import YamlSeedDiscovery
from .logging import get_logger
from .runner import report_aggregate, run_pipeline, seed_from_yaml


logger = get_logger("cli")


def parse_period(s: str) -> tuple[date, date]:
    start_s, end_s = s.split(":", 1)
    return date.fromisoformat(start_s), date.fromisoformat(end_s)


def main(argv: Optional[List[str]] = None):
    parser = argparse.ArgumentParser(prog="python -m crawler")
    parser.add_argument("command", choices=["run", "seed-sources", "report"]) 
    parser.add_argument("--config", dest="config_path", default=None)
    parser.add_argument("--period", dest="period", default=None, help="YYYY-MM-DD:YYYY-MM-DD")
    parser.add_argument("--mode", dest="mode", default=None, choices=["cities", "funerarias", "both"]) 
    parser.add_argument("--from-yaml", dest="from_yaml", default=None)
    parser.add_argument("--cities", dest="cities", nargs="*", default=[])
    parser.add_argument("--funerarias", dest="funerarias", nargs="*", default=[])

    args = parser.parse_args(argv)

    cfg = load_config(args.config_path)

    if args.mode:
        cfg.run_mode = args.mode

    if args.command == "seed-sources":
        if not args.from_yaml:
            raise SystemExit("--from-yaml is required for seed-sources")
        seed_from_yaml(cfg, args.from_yaml)
        logger.info("seed_sources_done", yaml=args.from_yaml)
        return

    if args.command == "run":
        if not args.period and (not cfg.period_start or not cfg.period_end):
            raise SystemExit("--period or PERIOD_START/PERIOD_END required")
        ps, pe = parse_period(args.period) if args.period else (cfg.period_start.date(), cfg.period_end.date())  # type: ignore

        discovery = YamlSeedDiscovery(args.from_yaml or "sources_seed.yaml")

        entities: list[tuple[str, str, Optional[str], Optional[str]]] = []
        if cfg.run_mode in ("cities", "both"):
            for city in args.cities:
                # Expect format: City/UF
                c, st = (city.split("/", 1) + [None])[:2] if "/" in city else (city, None)
                entities.append(("city", city, c, st))
        if cfg.run_mode in ("funerarias", "both"):
            for f in args.funerarias:
                entities.append(("funeraria", f, None, None))

        if not entities:
            logger.info("no_entities_provided")
            return

        run_pipeline(cfg, discovery, entities, ps, pe)
        return

    if args.command == "report":
        if not args.period:
            raise SystemExit("--period is required for report")
        ps, pe = parse_period(args.period)
        rows = report_aggregate(cfg, ps, pe)
        for r in rows:
            print(f"{r['type']}: {r['name']} -> {int(r['total'])}")
