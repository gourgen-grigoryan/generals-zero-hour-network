\set ON_ERROR_STOP on
BEGIN;
SELECT pg_catalog.pg_advisory_xact_lock(20261128, 1);
DO $$ BEGIN
 IF NOT EXISTS (SELECT 1 FROM gzh_meta.schema_migrations WHERE version=3) THEN
   RAISE EXCEPTION 'Migration 003 required';
 END IF;
 IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname='gzh_lobby') THEN
   CREATE ROLE gzh_lobby LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS;
 END IF;
 IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname='gzh_lobby' AND
   (NOT rolcanlogin OR rolsuper OR rolcreatedb OR rolcreaterole OR rolreplication OR rolbypassrls))
 OR EXISTS (SELECT 1 FROM pg_authid WHERE rolname='gzh_lobby' AND rolpassword IS NOT NULL)
 OR EXISTS (SELECT 1 FROM pg_auth_members WHERE member=(SELECT oid FROM pg_roles WHERE rolname='gzh_lobby')) THEN
   RAISE EXCEPTION 'Unexpected lobby runtime role privileges';
 END IF;
END $$;
SET LOCAL ROLE gzh_dev_owner;
SET LOCAL search_path = pg_catalog;
SELECT EXISTS (SELECT 1 FROM gzh_meta.schema_migrations WHERE version=4) AS applied,
 NOT EXISTS (SELECT 1 FROM gzh_meta.schema_migrations WHERE version=4 AND sha256 <> :'migration_sha') AS checksum_ok
\gset
\if :checksum_ok
\else
DO $$ BEGIN RAISE EXCEPTION 'Migration 004 checksum mismatch'; END $$;
\endif
\if :applied
\echo Migration 004 already applied.
\else
CREATE SCHEMA lobby;
CREATE TABLE lobby.presence (
 player_id uuid PRIMARY KEY REFERENCES identity.players(player_id),
 expires_at timestamptz NOT NULL
);
CREATE INDEX presence_expiry ON lobby.presence(expires_at);
CREATE TABLE lobby.rooms (
 room_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
 host_player_id uuid NOT NULL REFERENCES identity.players(player_id),
 name text NOT NULL CHECK (length(name) BETWEEN 1 AND 64),
 capacity smallint NOT NULL CHECK (capacity BETWEEN 2 AND 8),
 created_at timestamptz NOT NULL DEFAULT now(),
 closed_at timestamptz
);
CREATE TABLE lobby.room_members (
 room_id uuid NOT NULL REFERENCES lobby.rooms(room_id),
 player_id uuid NOT NULL UNIQUE REFERENCES identity.players(player_id),
 joined_at timestamptz NOT NULL DEFAULT now(),
 PRIMARY KEY (room_id,player_id)
);
CREATE TABLE lobby.chat_messages (
 message_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
 sender_id uuid NOT NULL REFERENCES identity.players(player_id),
 message text NOT NULL CHECK (length(message) BETWEEN 1 AND 512),
 created_at timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX chat_order ON lobby.chat_messages(created_at DESC,message_id DESC);
CREATE INDEX chat_sender ON lobby.chat_messages(sender_id,created_at DESC);
GRANT CONNECT ON DATABASE gzh_network_dev TO gzh_lobby;
GRANT USAGE ON SCHEMA identity,lobby,integration TO gzh_lobby;
GRANT SELECT (player_id,nickname) ON identity.players TO gzh_lobby;
GRANT SELECT,INSERT,UPDATE,DELETE ON lobby.presence,lobby.room_members TO gzh_lobby;
GRANT SELECT,INSERT ON lobby.rooms,lobby.chat_messages TO gzh_lobby;
GRANT UPDATE (host_player_id,closed_at) ON lobby.rooms TO gzh_lobby;
GRANT INSERT ON integration.outbox_events TO gzh_lobby;
INSERT INTO gzh_meta.schema_migrations(version,sha256) VALUES (4, :'migration_sha');
\endif
COMMIT;
