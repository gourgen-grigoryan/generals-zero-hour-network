#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
migration=../database/migrations/003_native_profiles.sql
sudo -v
sudo -u postgres psql -X --no-password -d gzh_network_dev -v ON_ERROR_STOP=1 -v migration_sha="$(sha256sum "$migration" | cut -d' ' -f1)" < "$migration"
backup=$(sudo mktemp /opt/gzh/identity/service.py.backup.XXXXXXXX)
sudo cp -p /opt/gzh/identity/service.py "$backup"
if sudo install -m 0644 service.py /opt/gzh/identity/service.py && sudo systemctl restart gzh-identity.service; then
for _ in {1..15}; do
 if curl -fsS --max-time 2 http://127.0.0.1:18096/health; then
  printf '\n[PASS] GZH native profile mapping API deployed. Retail client unchanged.\n'; exit 0
 fi
 sleep 1
done
fi
sudo cp -p "$backup" /opt/gzh/identity/service.py
sudo systemctl restart gzh-identity.service
printf 'Health failed; previous service restored. Additive migration retained.\n' >&2
exit 1
