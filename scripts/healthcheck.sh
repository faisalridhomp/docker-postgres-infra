#!/usr/bin/env bash
# Check the API over HTTP, and Postgres/Redis inside their containers.
# Requires the stack to be running: docker compose up -d
# Exit code 0 only if all three checks pass.
set -u

cd "$(dirname "$0")/.." || exit 1

API_URL="${API_URL:-http://127.0.0.1:8000/health}"
fail=0

echo "== api: GET $API_URL"
if curl -fsS "$API_URL"; then
    echo
    echo "api: ok"
else
    echo "api: FAILED"
    fail=1
fi

if ! command -v docker >/dev/null 2>&1; then
    echo "docker: not found in PATH, cannot check postgres/redis containers"
    exit 1
fi

echo "== postgres: pg_isready"
if docker compose exec -T postgres pg_isready -U "${POSTGRES_USER:-appuser}" -d "${POSTGRES_DB:-appdb}"; then
    echo "postgres: ok"
else
    echo "postgres: FAILED"
    fail=1
fi

echo "== redis: redis-cli ping"
if docker compose exec -T redis redis-cli ping; then
    echo "redis: ok"
else
    echo "redis: FAILED"
    fail=1
fi

exit "$fail"
