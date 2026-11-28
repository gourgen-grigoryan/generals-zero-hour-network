\set ON_ERROR_STOP on
BEGIN;
SELECT pg_catalog.pg_advisory_xact_lock(20261128, 1);
SET LOCAL ROLE gzh_dev_owner;
SET LOCAL search_path = pg_catalog;
DO $$ BEGIN
 IF NOT EXISTS (SELECT 1 FROM gzh_meta.schema_migrations WHERE version=2) THEN
   RAISE EXCEPTION 'Migration 002 required';
 END IF;
END $$;
SELECT EXISTS (SELECT 1 FROM gzh_meta.schema_migrations WHERE version=3) AS applied,
 NOT EXISTS (SELECT 1 FROM gzh_meta.schema_migrations WHERE version=3 AND sha256 <> :'migration_sha') AS checksum_ok
\gset
\if :checksum_ok
\else
DO $$ BEGIN RAISE EXCEPTION 'Migration 003 checksum mismatch'; END $$;
\endif
\if :applied
\echo Migration 003 already applied.
\else
LOCK TABLE identity.players IN SHARE ROW EXCLUSIVE MODE;
CREATE TABLE identity.native_profiles (
 native_profile_id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY CHECK (native_profile_id > 0),
 player_id uuid NOT NULL UNIQUE REFERENCES identity.players(player_id),
 created_at timestamptz NOT NULL DEFAULT now()
);
INSERT INTO identity.native_profiles(player_id) SELECT player_id FROM identity.players ORDER BY created_at,player_id;
CREATE FUNCTION identity.assign_native_profile() RETURNS trigger
 LANGUAGE plpgsql SET search_path = pg_catalog AS $$
BEGIN
 INSERT INTO identity.native_profiles(player_id) VALUES (NEW.player_id);
 RETURN NEW;
END $$;
REVOKE ALL ON FUNCTION identity.assign_native_profile() FROM PUBLIC;
GRANT EXECUTE ON FUNCTION identity.assign_native_profile() TO gzh_identity;
CREATE TRIGGER assign_native_profile AFTER INSERT ON identity.players
 FOR EACH ROW EXECUTE FUNCTION identity.assign_native_profile();
GRANT SELECT, INSERT ON identity.native_profiles TO gzh_identity;
GRANT USAGE ON SEQUENCE identity.native_profiles_native_profile_id_seq TO gzh_identity;
INSERT INTO gzh_meta.schema_migrations(version,sha256) VALUES (3, :'migration_sha');
\endif
COMMIT;
