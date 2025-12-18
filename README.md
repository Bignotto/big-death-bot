Big Death Bot — Obituary Count Crawler (Aggregated Only)

Resumo
- Conta obituários por fonte e período para análise agregada.
- Cumpre compliance: respeita robots.txt, rate limit, e não armazena dados pessoais (apenas contagens e metadados técnicos).

Estrutura
- Package: `crawler/`
- CLI: `python -m crawler`
- Banco: PostgreSQL (via docker-compose)

Configuração
- `.env` e/ou `config.yaml` com chaves:
  - `PERIOD_START`, `PERIOD_END` (ISO)
  - `MAX_SOURCES_PER_ENTITY`, `REQUESTS_PER_MINUTE`, `USER_AGENT`
  - `LLM_PROVIDER`, `LLM_MODEL` (opcional)
  - `DATABASE_URL`
  - `RUN_MODE`: `cities` | `funerarias` | `both`

Execução com Docker
1. `docker-compose up -d db`
2. `docker-compose run --rm app python -m crawler run --mode cities --period 2025-12-01:2025-12-15 --from-yaml sources_seed.yaml --cities "Ribeirão Preto/SP" "Curitiba/PR"`
3. `docker-compose run --rm app python -m crawler report --period 2025-12-01:2025-12-15`

CLI
- `python -m crawler run --mode cities --period 2025-12-01:2025-12-15 --from-yaml sources_seed.yaml --cities "Ribeirão Preto/SP"`
- `python -m crawler run --mode funerarias --period 2025-12-01:2025-12-15 --from-yaml sources_seed.yaml --funerarias "Funerária X"`
- `python -m crawler report --period 2025-12-01:2025-12-15`

Seeds e descoberta
- Nesta versão, a descoberta usa `sources_seed.yaml` (exemplo incluso) por cidade/funerária.
- Interface pronta para plugar uma Search API futura (implemente um novo `DiscoveryAdapter`).

Compliance e segurança
- Respeita `robots.txt` via `urllib.robotparser` antes de baixar.
- Aplica rate limiting (token bucket) e timeout.
- Pula páginas com login/captcha/paywall e registra erro técnico.
- Nunca persiste nomes ou dados pessoais; apenas agregados e metadados.
- Deduplicação por `(entity_id, source_id, source_url, content_hash, period_start, period_end)` via UNIQUE em `observations`.

Banco de dados
- Migrations em `crawler/db/schema.sql` (auto-executadas no início do run).
- Tabelas: `entities`, `sources`, `runs`, `observations`, `errors`.

Extractors
- `GenericExtractor`: heurísticas por keywords ("obituário", "falecimento(s)") e contagem por `<li>`/cards + datas.
- Arquitetura plugável (`SourceAdapter`) por domínio específico quando necessário.

LLM
- Stub local (`LocalStubLLM`) e modelo `LLMResult`. Localmente retorna zero e baixa confiança.
- Para plugar um LLM real, implemente `LLMClient.extract_count` em um novo adapter e valide com `LLMResult`.

Testes
- `pytest -q`
- Testes: deduplicação (modelo), parser genérico, schema do LLM.

Observações
- Caching via ETag/Last-Modified por execução (memória); campos guardados também em `sources` (extensível).
- Se a fonte proibir scraping, a URL é ignorada e um erro técnico é registrado. 

