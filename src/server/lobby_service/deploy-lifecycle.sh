#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
migration=../database/migrations/006_match_lifecycle.sql
sudo -v
curl -fsS --max-time 5 http://127.0.0.1:18096/health >/dev/null
sudo systemctl is-active --quiet gzh-lobby.service
/usr/bin/python3 -m py_compile service.py matchmaking.py lifecycle.py smoke-lifecycle.py
sha=$(sha256sum "$migration" | cut -d' ' -f1)
sudo -u postgres psql -X --no-password -d gzh_network_dev -v ON_ERROR_STOP=1 -v migration_sha="$sha" < "$migration"
sudo install -m 0644 lifecycle.py /opt/gzh/lobby/lifecycle.py
sudo install -m 0644 service.py /opt/gzh/lobby/service.py
sudo systemctl restart gzh-lobby.service
for _ in {1..15}; do
 if curl -fs --max-time 2 http://127.0.0.1:18097/health; then
  printf '\n[PASS] Migration 006 and lifecycle API health. No real match finalization.\n'; exit 0
 fi
 sleep 1
done
sudo systemctl status gzh-lobby.service --no-pager || true
exit 1
