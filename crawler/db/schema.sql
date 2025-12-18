-- entities: city or funeraria
CREATE TABLE IF NOT EXISTS entities (
  id SERIAL PRIMARY KEY,
  type TEXT NOT NULL CHECK (type IN ('city','funeraria')),
  name TEXT NOT NULL,
  city TEXT,
  state TEXT,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- sources per entity
CREATE TABLE IF NOT EXISTS sources (
  id SERIAL PRIMARY KEY,
  entity_id INTEGER NOT NULL REFERENCES entities(id) ON DELETE CASCADE,
  url TEXT NOT NULL,
  status TEXT NOT NULL DEFAULT 'new',
  last_access TIMESTAMPTZ,
  etag TEXT,
  last_modified TEXT,
  content_hash TEXT,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  UNIQUE(entity_id, url)
);

-- runs
CREATE TABLE IF NOT EXISTS runs (
  id SERIAL PRIMARY KEY,
  started_at TIMESTAMPTZ NOT NULL,
  finished_at TIMESTAMPTZ,
  params JSONB NOT NULL,
  mode TEXT NOT NULL
);

-- observations
CREATE TABLE IF NOT EXISTS observations (
  id SERIAL PRIMARY KEY,
  run_id INTEGER NOT NULL REFERENCES runs(id) ON DELETE CASCADE,
  entity_id INTEGER NOT NULL REFERENCES entities(id) ON DELETE CASCADE,
  source_id INTEGER NOT NULL REFERENCES sources(id) ON DELETE CASCADE,
  source_url TEXT NOT NULL,
  period_start DATE NOT NULL,
  period_end DATE NOT NULL,
  date_event DATE,
  count INTEGER NOT NULL,
  content_hash TEXT NOT NULL,
  confidence DOUBLE PRECISION NOT NULL,
  method TEXT NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  UNIQUE(entity_id, source_id, source_url, content_hash, period_start, period_end)
);

-- errors
CREATE TABLE IF NOT EXISTS errors (
  id SERIAL PRIMARY KEY,
  run_id INTEGER REFERENCES runs(id) ON DELETE SET NULL,
  entity_id INTEGER REFERENCES entities(id) ON DELETE SET NULL,
  source_id INTEGER REFERENCES sources(id) ON DELETE SET NULL,
  url TEXT,
  error_type TEXT NOT NULL,
  message TEXT NOT NULL,
  short_stack TEXT,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

