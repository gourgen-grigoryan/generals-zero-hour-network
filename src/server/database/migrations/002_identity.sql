\set ON_ERROR_STOP on
BEGIN;
SELECT pg_catalog.pg_advisory_xact_lock(20261128, 1);
DO $$ BEGIN
 IF NOT EXISTS (SELECT 1 FROM gzh_meta.schema_migrations WHERE version=1) THEN
   RAISE EXCEPTION 'Migration 001 required';
 END IF;
 IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname='gzh_identity') THEN
   CREATE ROLE gzh_identity LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS;
 END IF;
 IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname='gzh_identity' AND
   (NOT rolcanlogin OR rolsuper OR rolcreatedb OR rolcreaterole OR rolreplication OR rolbypassrls))
 OR EXISTS (SELECT 1 FROM pg_authid WHERE rolname='gzh_identity' AND rolpassword IS NOT NULL)
 OR EXISTS (SELECT 1 FROM pg_auth_members WHERE member=(SELECT oid FROM pg_roles WHERE rolname='gzh_identity')) THEN
   RAISE EXCEPTION 'Unexpected runtime role privileges';
 END IF;
END $$;
SET LOCAL ROLE gzh_dev_owner;
SET LOCAL search_path = pg_catalog;
SELECT EXISTS (SELECT 1 FROM gzh_meta.schema_migrations WHERE version=2) AS applied,
 NOT EXISTS (SELECT 1 FROM gzh_meta.schema_migrations WHERE version=2 AND sha256 <> :'migration_sha') AS checksum_ok
\gset
\if :checksum_ok
\else
DO $$ BEGIN RAISE EXCEPTION 'Migration 002 checksum mismatch'; END $$;
\endif
\if :applied
\echo Migration 002 already applied.
\else
CREATE TABLE identity.password_credentials (
 account_id uuid PRIMARY KEY REFERENCES identity.accounts(account_id),
 password_hash text NOT NULL CHECK (password_hash LIKE '$argon2id$%'),
 updated_at timestamptz NOT NULL DEFAULT now()
);
CREATE TABLE identity.sessions (
 session_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
 account_id uuid NOT NULL REFERENCES identity.accounts(account_id),
 token_digest bytea NOT NULL UNIQUE CHECK (octet_length(token_digest)=32),
 created_at timestamptz NOT NULL DEFAULT now(),
 expires_at timestamptz NOT NULL,
 revoked_at timestamptz,
 CHECK (expires_at > created_at)
);
CREATE INDEX sessions_account ON identity.sessions(account_id);
CREATE INDEX sessions_expiry ON identity.sessions(expires_at);
GRANT CONNECT ON DATABASE gzh_network_dev TO gzh_identity;
GRANT USAGE ON SCHEMA identity, integration TO gzh_identity;
GRANT SELECT, INSERT ON identity.accounts, identity.players TO gzh_identity;
GRANT INSERT ON identity.nickname_history TO gzh_identity;
GRANT USAGE ON SEQUENCE identity.nickname_history_history_id_seq TO gzh_identity;
GRANT SELECT, INSERT ON identity.password_credentials TO gzh_identity;
GRANT UPDATE (password_hash,updated_at) ON identity.password_credentials TO gzh_identity;
GRANT SELECT, INSERT ON identity.sessions TO gzh_identity;
GRANT UPDATE (revoked_at) ON identity.sessions TO gzh_identity;
GRANT INSERT ON integration.outbox_events TO gzh_identity;
INSERT INTO gzh_meta.schema_migrations(version,sha256) VALUES (2, :'migration_sha');
\endif
COMMIT;
