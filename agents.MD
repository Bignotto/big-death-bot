Big Death Bot — Agents & Adapters

Purpose
- Define the project’s pluggable “agents” (adapters) used for discovery, extraction, and optional LLM-assisted parsing.
- Show how they are orchestrated by the runner and how to add new implementations.

Overview
- Discovery: finds candidate source URLs per city or funeral home.
- Extractors: parse HTML to detect obituary content and estimate counts.
- LLM Clients: optional helpers to interpret text when heuristics are insufficient.
- Runner: orchestrates discovery → fetch → extract → aggregate, enforcing compliance.

Key Components
- Discovery base: `crawler/discovery/base.py:6`
- YAML seed discovery: `crawler/discovery/yaml_seed.py:1`
- Extractor base/result: `crawler/extractors/base.py:8` and `crawler/extractors/base.py:18`
- Generic extractor: `crawler/extractors/generic.py:28`
- LLM base: `crawler/llm/base.py:9`
- Local stub LLM: `crawler/llm/local_stub.py:9`
- Orchestrator/runner: `crawler/runner.py:110`
- HTTP client + robots: `crawler/http_client.py:1`, `crawler/robots.py:11`

Orchestration Flow
- Start run and migrate DB: `crawler/runner.py:117` and `crawler/runner.py:119`.
- Discover URLs per entity: `crawler/runner.py:127`–`crawler/runner.py:131`.
- Respect robots.txt and rate limiting during fetch: `crawler/http_client.py:23` and `crawler/http_client.py:41`.
- Choose extractor (domain-specific or generic): `crawler/runner.py:103`–`crawler/runner.py:107`.
- Extract counts and persist observation: `crawler/runner.py:151`–`crawler/runner.py:174`.
- Finish run and optionally report aggregates: `crawler/runner.py:176`–`crawler/runner.py:177`, `crawler/runner.py:180`.

Discovery Adapters
- Interface: implement `discover_for_city` and `discover_for_funeraria` in a subclass of `DiscoveryAdapter` (`crawler/discovery/base.py:6`).
- YAML seed example: `YamlSeedDiscovery` loads static URLs from a YAML file (`crawler/discovery/yaml_seed.py:1`).
- To add a Search API-backed discovery, create a new adapter module, subclass `DiscoveryAdapter`, and wire it in the CLI or runner.

Extractor Adapters
- Interface: subclass `SourceAdapter` and implement `extract(url, html, period_start, period_end)` (`crawler/extractors/base.py:18`).
- Output: return `ExtractResult` with obituary signal, count, coverage, confidence, and method (`crawler/extractors/base.py:8`).
- Matching: set `domains = {"example.com", ...}` so the runner can route URLs; otherwise `GenericExtractor` is used (`crawler/extractors/generic.py:28`, `crawler/runner.py:103`).
- Generic heuristics: keyword checks, list/card counting, date parsing (`crawler/extractors/generic.py:31`).

LLM Clients
- Interface: implement `LLMClient.extract_count(text, period_start, period_end)` returning `LLMResult` (`crawler/llm/base.py:9`).
- Stub: `LocalStubLLM` returns a conservative zero-count (`crawler/llm/local_stub.py:9`).
- Validation: `LLMResult` schema is enforced in `crawler/llm/validate.py:6` and defined in `crawler/models.py:41`.
- Integration: LLMs are optional; a real client can be plugged where extraction needs semantic help.

Runner Responsibilities
- Persistence: creates `runs`, upserts `entities`/`sources`, records `observations` and `errors` (`crawler/runner.py:23`, `crawler/runner.py:54`, `crawler/runner.py:83`).
- Compliance: blocks login/captcha/paywall, respects robots, caches `ETag/Last-Modified` (`crawler/http_client.py:47`, `crawler/http_client.py:56`).
- Deduplication: DB-level UNIQUE on observation keys (`crawler/db/schema.sql:24`).

How To Add A New Agent
- New discovery adapter:
  - Create `crawler/discovery/<name>.py`, subclass `DiscoveryAdapter`, implement both discovery methods.
  - Update CLI/wiring to instantiate your adapter instead of `YamlSeedDiscovery`.
- New extractor for a domain:
  - Create `crawler/extractors/<domain>.py`, subclass `SourceAdapter`, set `domains = {"yourdomain.com"}` and implement `extract`.
  - Register it in the runner’s adapter list (add to `adapters` near `crawler/runner.py:121`).
- New LLM client:
  - Create `crawler/llm/<provider>.py`, subclass `LLMClient`, return a validated `LLMResult`.
  - Use config values `LLM_PROVIDER`/`LLM_MODEL` to select it in your wiring.

Configuration
- Source: `.env`, `config.yaml` (optional), CLI flags (`crawler/config.py:14`, `crawler/cli.py:13`).
- Important keys: `PERIOD_START`, `PERIOD_END`, `MAX_SOURCES_PER_ENTITY`, `REQUESTS_PER_MINUTE`, `USER_AGENT`, `LLM_PROVIDER`, `LLM_MODEL`, `DATABASE_URL`, `RUN_MODE`.

Testing
- Run: `pytest -q`.
- Covered: dedup/model constraints, generic extractor, LLM schema (`tests/`).

Compliance Notes
- Robots: checked before every fetch (`crawler/robots.py:16`).
- Rate limit + timeouts: applied on all requests (`crawler/http_client.py:21`).
- Privacy: stores only aggregated counts and technical metadata, not personal data (`README.md:1`).

