-- Example schema, loaded by the postgres image on first startup
-- (mounted at /docker-entrypoint-initdb.d/01-init.sql).
-- It only runs when the data volume is empty.

CREATE TABLE IF NOT EXISTS events (
    id         BIGSERIAL PRIMARY KEY,
    chain      TEXT NOT NULL,
    tx_hash    TEXT NOT NULL UNIQUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS events_chain_idx ON events (chain);
CREATE INDEX IF NOT EXISTS events_created_at_idx ON events (created_at);

-- Dummy seed rows (all-zero hashes, not real transactions).
INSERT INTO events (chain, tx_hash) VALUES
    ('example-chain', '0x0000000000000000000000000000000000000000000000000000000000000001'),
    ('example-chain', '0x0000000000000000000000000000000000000000000000000000000000000002'),
    ('example-chain', '0x0000000000000000000000000000000000000000000000000000000000000003')
ON CONFLICT (tx_hash) DO NOTHING;
