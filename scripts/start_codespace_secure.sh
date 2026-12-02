#!/usr/bin/env bash
# Restore this development target after a Codespace stop/start. No data reset.
set -euo pipefail
umask 077
cd "$(dirname "$0")/.."
test "$(id -un)" = codespace
bash scripts/harden_codespace.sh "$@"
docker compose -f docker-compose.yml -f docker-compose.codespace.yml start redis qdrant
log_dir=/tmp/trackflow-owasp
mkdir -p "$log_dir"
chmod 700 "$log_dir"
if ! curl --max-time 3 -fsS http://127.0.0.1:8000/health >/dev/null 2>&1; then
  nohup env REDIS_URL="${REDIS_URL:-redis://127.0.0.1:6379/0}" QDRANT_URL="${QDRANT_URL:-http://localhost:6333}" \
    .venv/bin/uvicorn services.main:app --env-file backend/.env --host 0.0.0.0 --port 8000 \
    > /tmp/trackflow-security-api.log 2>&1 &
  echo "$!" > "$log_dir/api.pid"
fi
if ! curl --max-time 3 -fsS http://127.0.0.1:3000/login >/dev/null 2>&1; then
  nohup npm run dev -- --hostname 0.0.0.0 --port 3000 \
    > /tmp/trackflow-security-web.log 2>&1 &
  echo "$!" > "$log_dir/web.pid"
fi
sudo chgrp trackflow-ops /tmp/trackflow-security-{api,web}.log
chmod 640 /tmp/trackflow-security-{api,web}.log
for attempt in $(seq 1 60); do
  if curl --max-time 2 -fsS http://127.0.0.1:8000/health >/dev/null 2>&1; then
    curl --max-time 45 -fsS http://127.0.0.1:3000/login >/dev/null
    echo 'TrackFlow is ready with container protections applied.'
    exit 0
  fi
  sleep 2
done
echo 'Backend did not become ready. Inspect the restricted application logs.' >&2
exit 1
