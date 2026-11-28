-- GZH Unified Database Foundation. PostgreSQL 16+; psql migration.
\set ON_ERROR_STOP on
BEGIN;
SELECT pg_catalog.pg_advisory_xact_lock(20261128, 1);
SET LOCAL ROLE gzh_dev_owner;
SET LOCAL search_path = pg_catalog;
CREATE SCHEMA IF NOT EXISTS gzh_meta;
CREATE TABLE IF NOT EXISTS gzh_meta.schema_migrations (
    version integer PRIMARY KEY,
    sha256 text NOT NULL CHECK (sha256 ~ '^[a-f0-9]{64}$'),
    applied_at timestamptz NOT NULL DEFAULT now()
);
SELECT EXISTS (SELECT 1 FROM gzh_meta.schema_migrations WHERE version=1) AS applied,
       NOT EXISTS (SELECT 1 FROM gzh_meta.schema_migrations WHERE version=1 AND sha256 <> :'migration_sha') AS checksum_ok
\gset
\if :checksum_ok
\else
DO $$ BEGIN RAISE EXCEPTION 'Migration 001 checksum mismatch; do not edit applied migrations'; END $$;
\endif
\if :applied
\echo Migration 001 already applied.
\else
CREATE SCHEMA identity;
CREATE SCHEMA game;
CREATE SCHEMA matches;
CREATE SCHEMA integration;

CREATE TABLE identity.accounts (
    account_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    email text NOT NULL CHECK (length(email) BETWEEN 3 AND 254),
    email_verified_at timestamptz,
    status text NOT NULL DEFAULT 'active' CHECK (status IN ('active','disabled','closed')),
    created_at timestamptz NOT NULL DEFAULT now()
);
CREATE UNIQUE INDEX accounts_email_ci ON identity.accounts (lower(email));
CREATE TABLE identity.players (
    player_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    account_id uuid NOT NULL UNIQUE REFERENCES identity.accounts(account_id),
    nickname text NOT NULL CHECK (length(nickname) BETWEEN 1 AND 64),
    created_at timestamptz NOT NULL DEFAULT now()
);
CREATE UNIQUE INDEX players_nickname_ci ON identity.players (lower(nickname));
CREATE TABLE identity.nickname_history (
    history_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    player_id uuid NOT NULL REFERENCES identity.players(player_id),
    nickname text NOT NULL,
    changed_at timestamptz NOT NULL DEFAULT now()
);
CREATE TABLE identity.external_identifiers (
    provider text NOT NULL CHECK (length(provider) BETWEEN 1 AND 64),
    external_id text NOT NULL CHECK (length(external_id) BETWEEN 1 AND 255),
    player_id uuid NOT NULL REFERENCES identity.players(player_id),
    linked_at timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (provider, external_id),
    UNIQUE (provider, player_id)
);
-- External identifiers are non-secret references. No tokens or credentials here.
CREATE TABLE game.armies (
    army_code text PRIMARY KEY,
    faction text NOT NULL CHECK (faction IN ('USA','China','GLA')),
    display_name text NOT NULL
);
INSERT INTO game.armies VALUES
 ('usa','USA','USA'), ('usa_airforce','USA','USA Air Force'),
 ('usa_laser','USA','USA Laser'), ('usa_superweapon','USA','USA Super Weapon'),
 ('china','China','China'), ('china_infantry','China','China Infantry'),
 ('china_nuclear','China','China Nuclear'), ('china_tank','China','China Tank'),
 ('gla','GLA','GLA'), ('gla_demolition','GLA','GLA Demolition'),
 ('gla_stealth','GLA','GLA Stealth'), ('gla_toxin','GLA','GLA Toxin');
CREATE TABLE game.versions (
    version_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    version_label text NOT NULL UNIQUE,
    created_at timestamptz NOT NULL DEFAULT now()
);
CREATE TABLE game.maps (
    map_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    map_key text NOT NULL UNIQUE,
    display_name text NOT NULL,
    content_sha256 text CHECK (content_sha256 ~ '^[a-f0-9]{64}$')
);
CREATE TABLE matches.matches (
    match_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    mode text NOT NULL CHECK (mode IN ('normal','ranked','custom')),
    version_id uuid REFERENCES game.versions(version_id),
    map_id uuid REFERENCES game.maps(map_id),
    status text NOT NULL DEFAULT 'created' CHECK (status IN ('created','running','completed','cancelled')),
    integrity_status text NOT NULL DEFAULT 'pending' CHECK (integrity_status IN ('pending','verified','disputed','invalid')),
    created_at timestamptz NOT NULL DEFAULT now(),
    started_at timestamptz,
    ended_at timestamptz,
    CHECK (ended_at IS NULL OR (started_at IS NOT NULL AND ended_at >= started_at))
);
CREATE TABLE matches.participants (
    match_id uuid NOT NULL REFERENCES matches.matches(match_id),
    slot smallint NOT NULL CHECK (slot BETWEEN 1 AND 8),
    player_id uuid NOT NULL REFERENCES identity.players(player_id),
    team_number smallint CHECK (team_number BETWEEN 1 AND 8),
    selected_army_code text REFERENCES game.armies(army_code),
    random_selected boolean NOT NULL DEFAULT false,
    actual_army_code text REFERENCES game.armies(army_code),
    result text CHECK (result IN ('win','loss','draw','abandoned')),
    PRIMARY KEY (match_id, slot),
    UNIQUE (match_id, player_id),
    CHECK (NOT random_selected OR selected_army_code IS NULL)
);
CREATE INDEX participants_player ON matches.participants(player_id, match_id);
CREATE INDEX matches_mode_time ON matches.matches(mode, created_at DESC);
CREATE TABLE integration.outbox_events (
    event_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    event_type text NOT NULL,
    event_version integer NOT NULL DEFAULT 1 CHECK (event_version > 0),
    aggregate_type text NOT NULL,
    aggregate_id uuid NOT NULL,
    payload jsonb NOT NULL CHECK (jsonb_typeof(payload) = 'object'),
    occurred_at timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX outbox_event_order ON integration.outbox_events(occurred_at, event_id);
CREATE TABLE integration.consumer_receipts (
    consumer text NOT NULL,
    event_id uuid NOT NULL REFERENCES integration.outbox_events(event_id),
    processed_at timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (consumer, event_id)
);
INSERT INTO gzh_meta.schema_migrations(version, sha256) VALUES (1, :'migration_sha');
\endif
COMMIT;
