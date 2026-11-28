#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
migration=../database/migrations/004_lobby.sql
sudo -v
curl -fsS --max-time 5 http://127.0.0.1:18096/health >/dev/null
/usr/bin/python3 -c 'import psycopg2'
if ! id gzh_lobby >/dev/null 2>&1; then
 sudo useradd --system --user-group --no-create-home --shell /usr/sbin/nologin gzh_lobby
fi
if [[ $(id -u gzh_lobby) -eq 0 || $(id -gn gzh_lobby) != gzh_lobby ]]; then
 echo 'Unexpected lobby service user' >&2; exit 1
fi
sha=$(sha256sum "$migration" | cut -d' ' -f1)
sudo -u postgres psql -X --no-password -d gzh_network_dev -v ON_ERROR_STOP=1 -v migration_sha="$sha" < "$migration"
sudo install -d -m 0755 /opt/gzh/lobby
sudo install -m 0644 service.py /opt/gzh/lobby/service.py
sudo install -m 0644 gzh-lobby.service /etc/systemd/system/gzh-lobby.service
sudo systemctl daemon-reload
sudo systemctl enable gzh-lobby.service
sudo systemctl restart gzh-lobby.service
for _ in {1..15}; do
 if curl -fs --max-time 2 http://127.0.0.1:18097/health; then
  printf '\n[PASS] GZH lobby migration and health. Native client not integrated.\n'; exit 0
 fi
 sleep 1
done
sudo systemctl status gzh-lobby.service --no-pager || true
exit 1
