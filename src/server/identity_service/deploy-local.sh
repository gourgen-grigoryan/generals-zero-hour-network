#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
migration=../database/migrations/002_identity.sql
sudo -v
sudo apt-get install -y python3-psycopg2 python3-argon2 curl
if ! id gzh_identity >/dev/null 2>&1; then
 sudo useradd --system --user-group --no-create-home --shell /usr/sbin/nologin gzh_identity
fi
if [[ $(id -u gzh_identity) -eq 0 || $(id -gn gzh_identity) != gzh_identity ]]; then
 echo 'Unexpected identity service user' >&2; exit 1
fi
sha=$(sha256sum "$migration" | cut -d' ' -f1)
sudo -u postgres psql -X --no-password -d gzh_network_dev -v ON_ERROR_STOP=1 -v migration_sha="$sha" < "$migration"
sudo install -d -m 0755 /opt/gzh/identity
sudo install -m 0644 service.py /opt/gzh/identity/service.py
sudo install -m 0644 gzh-identity.service /etc/systemd/system/gzh-identity.service
sudo systemctl daemon-reload
sudo systemctl enable gzh-identity.service
sudo systemctl restart gzh-identity.service
for _ in {1..15}; do
 if curl -fsS --max-time 2 http://127.0.0.1:18096/health; then
  printf '\n[PASS] Identity service health; native GameSpy integration not deployed.\n'; exit 0
 fi
 sleep 1
done
sudo systemctl status gzh-identity.service --no-pager || true
exit 1
