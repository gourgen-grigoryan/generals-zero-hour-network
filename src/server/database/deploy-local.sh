#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
if [[ ! -r migrations/001_foundation.sql ]]; then echo 'Migration missing' >&2; exit 1; fi
sudo -v
if ! command -v pg_lsclusters >/dev/null || ! pg_lsclusters --no-header | grep -q .; then
    sudo apt-get update
    sudo apt-get install -y postgresql
fi
# Do not change existing PostgreSQL cluster network configuration.
sudo systemctl start postgresql
psql_admin() { sudo -u postgres psql -X --no-password -v ON_ERROR_STOP=1 "$@"; }
psql_admin -d postgres <<'SQL'
DO $$
DECLARE addr text;
BEGIN
    IF current_setting('server_version_num')::integer < 160000 THEN
        RAISE EXCEPTION 'PostgreSQL 16 or newer is required';
    END IF;
    FOREACH addr IN ARRAY string_to_array(current_setting('listen_addresses'), ',') LOOP
        IF btrim(addr) NOT IN ('localhost','127.0.0.1','::1','') THEN
            RAISE EXCEPTION 'Non-local PostgreSQL listener: %; deployment stopped', addr;
        END IF;
    END LOOP;
    IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname='gzh_dev_owner') THEN
        CREATE ROLE gzh_dev_owner NOLOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS;
    ELSIF EXISTS (SELECT FROM pg_roles WHERE rolname='gzh_dev_owner' AND
        (rolcanlogin OR rolsuper OR rolcreatedb OR rolcreaterole OR rolreplication OR rolbypassrls)) THEN
        RAISE EXCEPTION 'Unexpected gzh_dev_owner attributes; deployment stopped';
    END IF;
    IF EXISTS (SELECT FROM pg_database WHERE datname='gzh_network_dev' AND datdba <> (SELECT oid FROM pg_roles WHERE rolname='gzh_dev_owner')) THEN
        RAISE EXCEPTION 'Existing database has different owner; deployment stopped';
    END IF;
END $$;
SELECT 'CREATE DATABASE gzh_network_dev OWNER gzh_dev_owner' WHERE NOT EXISTS
    (SELECT FROM pg_database WHERE datname='gzh_network_dev')
\gexec
REVOKE ALL ON DATABASE gzh_network_dev FROM PUBLIC;
ALTER DATABASE gzh_network_dev SET timezone TO 'UTC';
SQL
sha=$(sha256sum migrations/001_foundation.sql | cut -d' ' -f1)
psql_admin -d gzh_network_dev -v migration_sha="$sha" < migrations/001_foundation.sql
psql_admin -d gzh_network_dev <<'SQL'
SELECT current_database() AS database, current_setting('server_version') AS version,
       current_setting('TimeZone') AS timezone, current_setting('listen_addresses') AS listeners;
SELECT version, applied_at FROM gzh_meta.schema_migrations ORDER BY version;
SELECT count(*) AS army_count FROM game.armies;
DO $$ BEGIN
 IF (SELECT count(*) FROM game.armies) <> 12 THEN RAISE EXCEPTION 'Unexpected army count'; END IF;
END $$;
SQL
printf '\n[PASS] GZH database foundation migration applied. Authentication and event consumers are not deployed.\n'
