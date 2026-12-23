# docker-postgres-infra

A small, local-development infrastructure stack: PostgreSQL, Redis, and a
tiny Python API, wired together with Docker Compose on Linux.

| Service    | Image              | Port (localhost only) | Notes                                   |
|------------|--------------------|-----------------------|-----------------------------------------|
| `postgres` | `postgres:16-alpine` | 5432                | Named volume `pgdata`, `pg_isready` healthcheck, schema+seed from `db/init.sql` |
| `redis`    | `redis:7-alpine`     | 6379                | Named volume `redisdata`, append-only persistence, `redis-cli ping` healthcheck |
| `api`      | built from `api/Dockerfile` (`python:3.12-alpine`, non-root user) | 8000 | Python standard library only (`http.server`), no third-party packages |

The API exposes two endpoints:

- `GET /` — service info
- `GET /health` — `{"status": "ok", ...}` plus a plain TCP reachability
  check for Postgres and Redis (no database driver is used; it only opens a
  socket). Outside Compose, where `POSTGRES_HOST`/`REDIS_HOST` are unset, it
  reports `"not_configured"` for both.

`db/init.sql` creates an example `events` table
(`id`, `chain`, `tx_hash`, `created_at`) with indexes and three dummy seed
rows (all-zero hashes, not real transactions).

## Quick start (requires Docker)

```bash
cp .env.example .env   # then change POSTGRES_PASSWORD
docker compose up -d --build
curl http://127.0.0.1:8000/health
./scripts/healthcheck.sh
```

Check the seeded data:

```bash
docker compose exec postgres psql -U appuser -d appdb -c "SELECT * FROM events;"
docker compose exec redis redis-cli ping
```

Stop the stack (add `-v` to also delete the data volumes):

```bash
docker compose down
```

Notes:

- All published ports are bound to `127.0.0.1`, not exposed to the network.
- `db/init.sql` runs only when the `pgdata` volume is first created (that is
  how the Postgres image's `/docker-entrypoint-initdb.d/` works). To re-run
  it, remove the volume with `docker compose down -v` first.
- The default password (`changeme`) is a placeholder for local development.
  Change it in `.env`; never commit a real `.env` (it is gitignored).
- `api` waits for Postgres and Redis to report healthy before starting
  (`depends_on` with `condition: service_healthy`).

## Verification status

This repo was authored in a VM **without Docker installed**
(`command -v docker` → not found), so the Compose stack itself has not been
run yet. Here is exactly what was and was not verified.

Verified locally (2026-12-23):

- `docker-compose.yml` parses as YAML (Python `yaml.safe_load`):
  services `api`, `postgres` (`postgres:16-alpine`), `redis`
  (`redis:7-alpine`); volumes `pgdata`, `redisdata`.
- `bash -n scripts/healthcheck.sh` passes, and `python3 -m py_compile
  api/main.py` passes.
- The API runs directly with `python3 api/main.py` and answers:
  - `GET /health` → HTTP 200,
    `{"status": "ok", "dependencies": {"postgres": "not_configured", "redis": "not_configured"}}`
    (dependencies are `not_configured` because their host env vars are only
    set inside Compose)
  - `GET /` → HTTP 200,
    `{"service": "docker-postgres-infra-api", "version": "0.1.0", "endpoints": ["/", "/health"]}`
  - `GET /nope` → HTTP 404, `{"error": "not found", "path": "/nope"}`

Not yet verified — needs a machine with Docker:

- `docker compose up --build` (image builds, container startup order,
  healthchecks turning healthy)
- `db/init.sql` actually creating the `events` table and seed rows
- Redis append-only persistence across restarts
- `./scripts/healthcheck.sh` against the running stack (its Postgres/Redis
  checks run through `docker compose exec`)

## Layout

```
docker-compose.yml      postgres + redis + api services
.env.example            placeholder configuration (copy to .env)
api/main.py             stdlib-only HTTP API (/, /health)
api/Dockerfile          python:3.12-alpine, non-root
db/init.sql             example events schema + dummy seed rows
scripts/healthcheck.sh  checks api (curl) + postgres (pg_isready) + redis (ping)
```

## License

MIT — see [LICENSE](LICENSE).
