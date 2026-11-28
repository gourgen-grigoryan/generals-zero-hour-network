#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
# Separate scratch DB; never apply 008 to gzh_network_dev here.
live=gzh_network_dev
scratch="gzh_008_test_$(date +%s)_$$"
[[ "$scratch" =~ ^gzh_008_test_[0-9]+_[0-9]+$ ]]
sudo -v
psql_db() { sudo -u postgres psql -X --no-password -v ON_ERROR_STOP=1 -d "$1" "${@:2}"; }
psql_db "$live" -At -c 'SELECT version FROM gzh_meta.schema_migrations ORDER BY version' | diff - <(printf '1\n2\n3\n4\n5\n6\n7\n')
migration=008_trusted_match_results.sql
if [[ ! -f "$migration" ]]; then migration=../database/migrations/008_trusted_match_results.sql; fi
sha=$(sha256sum "$migration" | cut -d' ' -f1)
sudo -u postgres createdb --owner=gzh_dev_owner "$scratch"
cleanup() { sudo -u postgres dropdb --if-exists "$scratch"; }
trap cleanup EXIT
psql_db "$scratch" -c "REVOKE CONNECT ON DATABASE \"$scratch\" FROM PUBLIC;"
sudo -u postgres pg_dump --schema-only --no-password "$live" | psql_db "$scratch" -q
# Copy only migration ledger, no player or gameplay data.
sudo -u postgres psql -X --no-password -d "$live" -v ON_ERROR_STOP=1 -c 'COPY gzh_meta.schema_migrations(version,sha256,applied_at) TO STDOUT' | psql_db "$scratch" -c 'COPY gzh_meta.schema_migrations(version,sha256,applied_at) FROM STDIN'
psql_db "$scratch" -v migration_sha="$sha" < "$migration"
psql_db "$scratch" -v migration_sha="$sha" < "$migration"
bad=$(printf '%064d' 0); [[ "$sha" != "$bad" ]]
if psql_db "$scratch" -v migration_sha="$bad" < "$migration"; then
  echo '[FAIL] Wrong checksum accepted'; exit 1
fi
# Confirm the expected migration still succeeds after rejection.
psql_db "$scratch" -v migration_sha="$sha" < "$migration"
psql_db "$scratch" < verify-foundation.sql
psql_db "$scratch" < test-constraints.sql
psql_db "$scratch" < verify-foundation.sql
echo '[PASS] Isolated Migration 008 execution and constraint checks; development database unchanged'
