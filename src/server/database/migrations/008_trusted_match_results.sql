-- Development foundation only; no runtime writer, adjudication or replay upload.
\set ON_ERROR_STOP on
BEGIN;
SELECT pg_catalog.pg_advisory_xact_lock(20261128,1);
SET LOCAL ROLE gzh_dev_owner;
SET LOCAL search_path=pg_catalog;
DO $$ BEGIN
 IF (SELECT count(*) FROM gzh_meta.schema_migrations WHERE version BETWEEN 1 AND 7) <> 7 THEN RAISE EXCEPTION 'Migrations 001-007 required'; END IF;
 IF EXISTS (SELECT 1 FROM gzh_meta.schema_migrations WHERE version>8) THEN RAISE EXCEPTION 'Unexpected later migration'; END IF;
END $$;
SELECT EXISTS(SELECT 1 FROM gzh_meta.schema_migrations WHERE version=8) AS applied,
 NOT EXISTS(SELECT 1 FROM gzh_meta.schema_migrations WHERE version=8 AND sha256<>:'migration_sha') AS checksum_ok
\gset
\if :checksum_ok
\else
DO $$ BEGIN RAISE EXCEPTION 'Migration 008 checksum mismatch'; END $$;
\endif
\if :applied
\echo Migration 008 already applied.
\else
CREATE SCHEMA match_evidence;
REVOKE ALL ON SCHEMA match_evidence FROM PUBLIC;
-- No backfill: legacy FIFO and custom rows are not classified retroactively.
CREATE TABLE match_evidence.contexts (
 match_id uuid PRIMARY KEY REFERENCES matches.matches(match_id),
 origin text NOT NULL CHECK(origin IN ('custom_lobby','quickmatch')),
 product_mode text NOT NULL CHECK(product_mode IN ('normal','ranked')),
 room_id uuid REFERENCES lobby.rooms(room_id),
 assignment_id uuid REFERENCES matchmaking.assignments(match_id),
 ruleset_sha256 text NOT NULL CHECK(ruleset_sha256 ~ '^[a-f0-9]{64}$'),
 roster_sha256 text NOT NULL CHECK(roster_sha256 ~ '^[a-f0-9]{64}$'),
 recorded_at timestamptz NOT NULL DEFAULT now(),
 CHECK ((origin='custom_lobby' AND product_mode='normal' AND room_id IS NOT NULL AND assignment_id IS NULL) OR
 (origin='quickmatch' AND product_mode='ranked' AND room_id IS NULL AND assignment_id IS NOT NULL AND assignment_id=match_id))
);
-- Validate context against current legacy match classification, without rewriting it.
CREATE FUNCTION match_evidence.check_context() RETURNS trigger
LANGUAGE plpgsql SET search_path=pg_catalog AS $$
DECLARE stored_mode text;
BEGIN
 SELECT mode INTO STRICT stored_mode FROM matches.matches WHERE match_id=NEW.match_id;
 IF NEW.origin='quickmatch' AND stored_mode<>'ranked' THEN
  RAISE EXCEPTION 'QuickMatch context requires ranked match' USING ERRCODE='23514';
 END IF;
 IF NEW.origin='custom_lobby' AND (stored_mode NOT IN ('normal','custom') OR EXISTS
   (SELECT 1 FROM matchmaking.assignments WHERE match_id=NEW.match_id)) THEN
  RAISE EXCEPTION 'Custom context requires non-ranked unassigned match' USING ERRCODE='23514';
 END IF;
 RETURN NEW;
END $$;
CREATE TRIGGER context_guard BEFORE INSERT OR UPDATE ON match_evidence.contexts
FOR EACH ROW EXECUTE FUNCTION match_evidence.check_context();
REVOKE ALL ON FUNCTION match_evidence.check_context() FROM PUBLIC;
CREATE TABLE match_evidence.observations (
 observation_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
 match_id uuid NOT NULL REFERENCES match_evidence.contexts(match_id),
 player_id uuid NOT NULL,
 kind text NOT NULL CHECK(kind IN ('start_claim','end_claim','result_claim')),
 source_event_id uuid NOT NULL,
 payload_sha256 text NOT NULL CHECK(payload_sha256 ~ '^[a-f0-9]{64}$'),
 received_at timestamptz NOT NULL DEFAULT now(),
 FOREIGN KEY(match_id,player_id) REFERENCES matches.participants(match_id,player_id),
 UNIQUE(match_id,player_id,source_event_id),
 UNIQUE(match_id,observation_id)
);
-- Metadata for future stored artifacts; claims remain separate. No bytes or parser here.
CREATE TABLE match_evidence.replay_artifacts (
 artifact_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
 match_id uuid NOT NULL REFERENCES match_evidence.contexts(match_id),
 player_id uuid NOT NULL,
 sha256 text NOT NULL CHECK(sha256 ~ '^[a-f0-9]{64}$'),
 byte_count bigint NOT NULL CHECK(byte_count>0),
 storage_key uuid NOT NULL UNIQUE,
 received_at timestamptz NOT NULL DEFAULT now(),
 FOREIGN KEY(match_id,player_id) REFERENCES matches.participants(match_id,player_id),
 UNIQUE(match_id,player_id,sha256)
);
-- Review requests only; cannot encode verified outcomes in this increment.
CREATE TABLE match_evidence.review_requests (
 match_id uuid NOT NULL REFERENCES match_evidence.contexts(match_id),
 revision integer NOT NULL CHECK(revision>0),
 previous_revision integer,
 reason_code text NOT NULL CHECK(reason_code IN ('missing_evidence','conflicting_claims','replay_pending','policy_pending')),
 recorded_at timestamptz NOT NULL DEFAULT now(),
 PRIMARY KEY(match_id,revision),
 FOREIGN KEY(match_id,previous_revision) REFERENCES match_evidence.review_requests(match_id,revision),
 CHECK((revision=1 AND previous_revision IS NULL) OR (revision>1 AND previous_revision IS NOT NULL AND previous_revision=revision-1))
);
REVOKE ALL ON ALL TABLES IN SCHEMA match_evidence FROM PUBLIC;
-- No grants, seed rows, write API or changes to existing tables/roles.
INSERT INTO gzh_meta.schema_migrations(version,sha256) VALUES(8,:'migration_sha');
\endif
COMMIT;
