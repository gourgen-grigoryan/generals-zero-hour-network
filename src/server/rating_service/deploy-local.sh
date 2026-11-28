#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
migration=../database/migrations/007_competitive_rating.sql
/usr/bin/python3 -B -m unittest -q test_preview.py
sha=$(sha256sum "$migration" | cut -d' ' -f1)
sudo -v
sudo -u postgres psql -X --no-password -d gzh_network_dev -v ON_ERROR_STOP=1 -v migration_sha="$sha" < "$migration"
sudo -u postgres psql -X --no-password -d gzh_network_dev -v ON_ERROR_STOP=1 < verify-foundation.sql
printf '[PASS] Migration 007 competitive foundation. No live MMR writer; Ranked unchanged.\n'
