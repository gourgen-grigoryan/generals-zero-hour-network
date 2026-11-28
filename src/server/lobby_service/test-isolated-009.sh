#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
# Run in a readable, operator-owned transfer directory; only scratch writes.
live=gzh_network_dev
scratch="gzh_009_test_$(date +%s)_$$"
[[ "$scratch" =~ ^gzh_009_test_[0-9]+_[0-9]+$ ]]
migration=009_match_lifecycle.sql
[[ -f "$migration" ]] || migration=../database/migrations/009_match_lifecycle.sql
sudo -v
psql_db() { sudo -u postgres psql -X --no-password -v ON_ERROR_STOP=1 -d "$1" "${@:2}"; }
psql_db "$live" -At -c 'SELECT version FROM gzh_meta.schema_migrations ORDER BY version' | diff - <(printf '1\n2\n3\n4\n5\n6\n7\n8\n')
sha=$(sha256sum "$migration" | cut -d' ' -f1)
sudo -u postgres createdb --owner=gzh_dev_owner "$scratch"
cleanup() { sudo -u postgres dropdb --if-exists "$scratch"; }
trap cleanup EXIT
psql_db "$scratch" -c "REVOKE CONNECT ON DATABASE \"$scratch\" FROM PUBLIC;"
sudo -u postgres pg_dump --schema-only --no-password "$live" | psql_db "$scratch" -q
psql_db "$live" -c 'COPY gzh_meta.schema_migrations(version,sha256,applied_at) TO STDOUT' | psql_db "$scratch" -c 'COPY gzh_meta.schema_migrations(version,sha256,applied_at) FROM STDIN'
psql_db "$scratch" -v migration_sha="$sha" < "$migration"
psql_db "$scratch" -v migration_sha="$sha" < "$migration"
if psql_db "$scratch" -v migration_sha="$(printf '%064d' 0)" < "$migration"; then echo '[FAIL] Wrong checksum accepted'; exit 1; fi
psql_db "$scratch" < verify-009.sql
# Isolate Python source from any deployed service. No actual HTTP listener or identity exchange.
run_dir=$(mktemp -d /tmp/gzh-009-python.XXXXXXXX)
trap 'cleanup; rm -f -- "$run_dir"/{service,matchmaking,lifecycle,unified_lifecycle,test-009}.py; rmdir -- "$run_dir"' EXIT
install -m 0644 service.py matchmaking.py lifecycle.py unified_lifecycle.py test-009.py "$run_dir/"
chmod 0755 "$run_dir"
sudo -u postgres /usr/bin/python3 -B "$run_dir/test-009.py" "$scratch"
psql_db "$scratch" < verify-009.sql
psql_db "$live" -At -c 'SELECT version FROM gzh_meta.schema_migrations ORDER BY version' | diff - <(printf '1\n2\n3\n4\n5\n6\n7\n8\n')
echo '[PASS] Migration 009 scratch execution and dispatch tests; live migration remains 008'
