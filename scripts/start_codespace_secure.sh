#!/usr/bin/env bash
# Restore this development target after a Codespace stop/start. No data reset.
set -euo pipefail
umask 077
recording=false
if [ "${1:-}" = --recording ]; then
  recording=true
  shift
fi
cd "$(dirname "$0")/.."
test "$(id -un)" = codespace
bash scripts/harden_codespace.sh "$@"
docker compose -f docker-compose.yml -f docker-compose.codespace.yml up -d --no-build --pull never redis qdrant
log_dir=/tmp/trackflow-owasp
mkdir -p "$log_dir"
chmod 700 "$log_dir"
for attempt in $(seq 1 30); do
  if docker compose -f docker-compose.yml -f docker-compose.codespace.yml exec -T redis redis-cli ping 2>/dev/null | grep -q PONG && \
     curl --max-time 2 -fsS http://127.0.0.1:6333/readyz >/dev/null 2>&1; then
    break
  fi
  if [ "$attempt" = 30 ]; then
    echo 'Redis or vector storage is not ready. Application startup stopped; existing data is preserved.' >&2
    exit 1
  fi
  sleep 2
done
if ! .venv/bin/python scripts/run_codespace_worker.py --check >/dev/null 2>&1; then
  nohup .venv/bin/python scripts/run_codespace_worker.py \
    > /tmp/trackflow-security-worker.log 2>&1 &
  echo "$!" > "$log_dir/worker.pid"
fi
if ! curl --max-time 3 -fsS http://127.0.0.1:8000/health >/dev/null 2>&1; then
  nohup env REDIS_URL="${REDIS_URL:-redis://127.0.0.1:6379/0}" QDRANT_URL="${QDRANT_URL:-http://localhost:6333}" \
    .venv/bin/uvicorn services.main:app --env-file backend/.env --host 0.0.0.0 --port 8000 \
    > /tmp/trackflow-security-api.log 2>&1 &
  echo "$!" > "$log_dir/api.pid"
fi
if "$recording"; then
  available_kb=$(df -Pk . | awk 'NR==2 {print $4}')
  if [ "$available_kb" -lt 1048576 ]; then
    echo 'Recording build needs at least 1 GB free. Preserve business data and remove obsolete download caches first.' >&2
    exit 1
  fi
  .venv/bin/python scripts/stop_codespace_preview.py
  npm run build
fi
if ! curl --max-time 3 -fsS http://127.0.0.1:3000/login >/dev/null 2>&1; then
  mode=dev
  if "$recording"; then mode=start; fi
  nohup node node_modules/next/dist/bin/next "$mode" --hostname 0.0.0.0 --port 3000 \
    > /tmp/trackflow-security-web.log 2>&1 &
  echo "$!" > "$log_dir/web.pid"
fi
touch /tmp/trackflow-security-{api,web,worker}.log
sudo chgrp trackflow-ops /tmp/trackflow-security-{api,web,worker}.log
chmod 640 /tmp/trackflow-security-{api,web,worker}.log
for attempt in $(seq 1 60); do
  if curl --max-time 2 -fsS http://127.0.0.1:8000/health >/dev/null 2>&1 && \
     curl --max-time 5 -fsS http://127.0.0.1:3000/login >/dev/null 2>&1; then
    if .venv/bin/python scripts/run_codespace_worker.py --check; then
      echo 'TrackFlow web, API, storage and RFP worker are ready with container protections applied.'
      exit 0
    fi
  fi
  sleep 2
done
echo 'Application or RFP worker did not become ready. Inspect the restricted application logs.' >&2
exit 1
