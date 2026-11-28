\set ON_ERROR_STOP on
BEGIN;
SELECT pg_catalog.pg_advisory_xact_lock(20261128, 1);
DO $$ BEGIN
 IF NOT EXISTS (SELECT 1 FROM gzh_meta.schema_migrations WHERE version=4) THEN
  RAISE EXCEPTION 'Migration 004 required';
 END IF;
END $$;
SET LOCAL ROLE gzh_dev_owner;
SET LOCAL search_path = pg_catalog;
SELECT EXISTS (SELECT 1 FROM gzh_meta.schema_migrations WHERE version=5) AS applied,
 NOT EXISTS (SELECT 1 FROM gzh_meta.schema_migrations WHERE version=5 AND sha256 <> :'migration_sha') AS checksum_ok
\gset
\if :checksum_ok
\else
DO $$ BEGIN RAISE EXCEPTION 'Migration 005 checksum mismatch'; END $$;
\endif
\if :applied
\echo Migration 005 already applied.
\else
CREATE SCHEMA matchmaking;
CREATE TABLE matchmaking.queue (
 player_id uuid PRIMARY KEY REFERENCES identity.players(player_id),
 mode text NOT NULL CHECK (mode IN ('normal','ranked')),
 team_size smallint NOT NULL CHECK (team_size BETWEEN 1 AND 4),
 map_id uuid NOT NULL REFERENCES game.maps(map_id),
 version_id uuid NOT NULL REFERENCES game.versions(version_id),
 selected_army_code text REFERENCES game.armies(army_code),
 random_selected boolean NOT NULL,
 queued_at timestamptz NOT NULL DEFAULT now(),
 expires_at timestamptz NOT NULL,
 CHECK (random_selected = (selected_army_code IS NULL))
);
CREATE INDEX queue_pool ON matchmaking.queue(mode,team_size,map_id,version_id,queued_at,player_id);
CREATE TABLE matchmaking.assignments (
 match_id uuid PRIMARY KEY REFERENCES matches.matches(match_id),
 team_size smallint NOT NULL CHECK (team_size BETWEEN 1 AND 4),
 expires_at timestamptz NOT NULL,
 policy_version text NOT NULL CHECK (policy_version = 'dev-fifo-v1'),
 cancelled_at timestamptz
);
CREATE TABLE matchmaking.reservations (
 player_id uuid PRIMARY KEY REFERENCES identity.players(player_id),
 match_id uuid NOT NULL REFERENCES matchmaking.assignments(match_id)
);
CREATE INDEX reservations_match ON matchmaking.reservations(match_id);
GRANT USAGE ON SCHEMA matchmaking,game,matches TO gzh_lobby;
GRANT SELECT ON game.armies,game.maps,game.versions TO gzh_lobby;
GRANT SELECT,INSERT,DELETE ON matchmaking.queue,matchmaking.reservations TO gzh_lobby;
GRANT UPDATE (expires_at) ON matchmaking.queue TO gzh_lobby;
GRANT SELECT,INSERT ON matchmaking.assignments TO gzh_lobby;
GRANT UPDATE (cancelled_at) ON matchmaking.assignments TO gzh_lobby;
GRANT SELECT,INSERT ON matches.matches,matches.participants TO gzh_lobby;
GRANT UPDATE (status) ON matches.matches TO gzh_lobby;
INSERT INTO gzh_meta.schema_migrations(version,sha256) VALUES (5, :'migration_sha');
\endif
COMMIT;
