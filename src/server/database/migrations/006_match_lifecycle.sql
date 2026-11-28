-- GZH development: immutable readiness and unverified participant claims.
\set ON_ERROR_STOP on
BEGIN;
SELECT pg_catalog.pg_advisory_xact_lock(20261128, 1);
DO $$ BEGIN
 IF NOT EXISTS (SELECT 1 FROM gzh_meta.schema_migrations WHERE version=5) THEN
  RAISE EXCEPTION 'Migration 005 required';
 END IF;
END $$;
SET LOCAL ROLE gzh_dev_owner;
SET LOCAL search_path = pg_catalog;
SELECT EXISTS (SELECT 1 FROM gzh_meta.schema_migrations WHERE version=6) AS applied,
 NOT EXISTS (SELECT 1 FROM gzh_meta.schema_migrations WHERE version=6 AND sha256 <> :'migration_sha') AS checksum_ok
\gset
\if :checksum_ok
\else
DO $$ BEGIN RAISE EXCEPTION 'Migration 006 checksum mismatch'; END $$;
\endif
\if :applied
\echo Migration 006 already applied.
\else
CREATE TABLE matches.match_acceptances (
 match_id uuid NOT NULL REFERENCES matchmaking.assignments(match_id),
 player_id uuid NOT NULL,
 accepted_at timestamptz NOT NULL DEFAULT now(),
 PRIMARY KEY (match_id,player_id),
 FOREIGN KEY (match_id,player_id) REFERENCES matches.participants(match_id,player_id)
);
CREATE TABLE matches.result_reports (
 match_id uuid NOT NULL,
 player_id uuid NOT NULL,
 claimed_winner_team smallint NOT NULL CHECK (claimed_winner_team IN (0,1,2)),
 received_at timestamptz NOT NULL DEFAULT now(),
 PRIMARY KEY (match_id,player_id),
 FOREIGN KEY (match_id,player_id) REFERENCES matches.match_acceptances(match_id,player_id)
);
CREATE TABLE matches.result_evidence (
 match_id uuid NOT NULL,
 player_id uuid NOT NULL,
 claimed_replay_sha256 text NOT NULL CHECK (claimed_replay_sha256 ~ '^[a-f0-9]{64}$'),
 PRIMARY KEY (match_id,player_id),
 FOREIGN KEY (match_id,player_id) REFERENCES matches.result_reports(match_id,player_id)
);
GRANT SELECT,INSERT ON matches.match_acceptances,matches.result_reports,matches.result_evidence TO gzh_lobby;
INSERT INTO gzh_meta.schema_migrations(version,sha256) VALUES (6, :'migration_sha');
\endif
COMMIT;
