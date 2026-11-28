-- Additive development lifecycle; no authoritative gameplay transitions.
\set ON_ERROR_STOP on
BEGIN;
SELECT pg_catalog.pg_advisory_xact_lock(20261128,1);
SET LOCAL ROLE gzh_dev_owner;
SET LOCAL search_path=pg_catalog;
DO $$ BEGIN
 IF (SELECT count(*) FROM gzh_meta.schema_migrations WHERE version BETWEEN 1 AND 8)<>8 OR EXISTS(SELECT 1 FROM gzh_meta.schema_migrations WHERE version>9) THEN RAISE EXCEPTION 'Unexpected migration baseline'; END IF;
END $$;
SELECT EXISTS(SELECT 1 FROM gzh_meta.schema_migrations WHERE version=9) AS applied,
 NOT EXISTS(SELECT 1 FROM gzh_meta.schema_migrations WHERE version=9 AND sha256<>:'migration_sha') AS checksum_ok
\gset
\if :checksum_ok
\else
DO $$ BEGIN RAISE EXCEPTION 'Migration 009 checksum mismatch'; END $$;
\endif
\if :applied
\echo Migration 009 already applied.
\else
CREATE SCHEMA match_lifecycle;
REVOKE ALL ON SCHEMA match_lifecycle FROM PUBLIC;
CREATE TABLE match_lifecycle.registrations (
 match_id uuid PRIMARY KEY REFERENCES match_evidence.contexts(match_id),
 registered_by uuid NOT NULL,
 request_id uuid NOT NULL,
 request_sha256 text NOT NULL CHECK(request_sha256 ~ '^[a-f0-9]{64}$'),
 roster jsonb NOT NULL CHECK(jsonb_typeof(roster)='array' AND jsonb_array_length(roster) BETWEEN 2 AND 8),
 ruleset jsonb NOT NULL CHECK(jsonb_typeof(ruleset)='object'),
 created_at timestamptz NOT NULL DEFAULT now(),
 expires_at timestamptz NOT NULL,
 closed_at timestamptz,
 CHECK(expires_at>created_at),
 UNIQUE(registered_by,request_id),
 FOREIGN KEY(match_id,registered_by) REFERENCES matches.participants(match_id,player_id)
);
CREATE TABLE match_lifecycle.active_players (
 player_id uuid PRIMARY KEY,
 match_id uuid NOT NULL REFERENCES match_lifecycle.registrations(match_id),
 FOREIGN KEY(match_id,player_id) REFERENCES matches.participants(match_id,player_id)
);
CREATE INDEX active_players_match ON match_lifecycle.active_players(match_id);
CREATE INDEX registrations_expiry ON match_lifecycle.registrations(expires_at) WHERE closed_at IS NULL;
CREATE TABLE match_lifecycle.readiness (
 match_id uuid NOT NULL REFERENCES match_lifecycle.registrations(match_id),
 player_id uuid NOT NULL,
 accepted_at timestamptz NOT NULL DEFAULT now(),
 PRIMARY KEY(match_id,player_id),
 FOREIGN KEY(match_id,player_id) REFERENCES matches.participants(match_id,player_id)
);
CREATE TABLE match_lifecycle.evidence_payloads (
 match_id uuid NOT NULL,
 observation_id uuid NOT NULL,
 payload jsonb NOT NULL CHECK(jsonb_typeof(payload)='object' AND octet_length(payload::text)<=2048),
 PRIMARY KEY(match_id,observation_id),
 FOREIGN KEY(match_id,observation_id) REFERENCES match_evidence.observations(match_id,observation_id)
);
REVOKE ALL ON ALL TABLES IN SCHEMA match_lifecycle FROM PUBLIC;
GRANT USAGE ON SCHEMA match_lifecycle,match_evidence TO gzh_lobby;
GRANT SELECT,INSERT ON match_lifecycle.registrations,match_lifecycle.readiness,match_lifecycle.evidence_payloads TO gzh_lobby;
GRANT UPDATE(closed_at) ON match_lifecycle.registrations TO gzh_lobby;
GRANT SELECT,INSERT,DELETE ON match_lifecycle.active_players TO gzh_lobby;
GRANT SELECT,INSERT ON match_evidence.contexts,match_evidence.observations TO gzh_lobby;
INSERT INTO gzh_meta.schema_migrations(version,sha256) VALUES(9,:'migration_sha');
\endif
COMMIT;
