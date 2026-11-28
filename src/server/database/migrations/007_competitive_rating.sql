-- GZH competitive foundation. No live writer or rating activation.
\set ON_ERROR_STOP on
BEGIN;
SELECT pg_catalog.pg_advisory_xact_lock(20261128, 1);
DO $$ BEGIN
 IF NOT EXISTS (SELECT 1 FROM gzh_meta.schema_migrations WHERE version=6) THEN
  RAISE EXCEPTION 'Migration 006 required';
 END IF;
END $$;
SET LOCAL ROLE gzh_dev_owner;
SET LOCAL search_path = pg_catalog;
SELECT EXISTS (SELECT 1 FROM gzh_meta.schema_migrations WHERE version=7) AS applied,
 NOT EXISTS (SELECT 1 FROM gzh_meta.schema_migrations WHERE version=7 AND sha256 <> :'migration_sha') AS checksum_ok
\gset
\if :checksum_ok
\else
DO $$ BEGIN RAISE EXCEPTION 'Migration 007 checksum mismatch'; END $$;
\endif
\if :applied
\echo Migration 007 already applied.
\else
CREATE SCHEMA competitive;
REVOKE ALL ON SCHEMA competitive FROM PUBLIC;
CREATE TABLE competitive.rating_policies (
 policy_id text PRIMARY KEY,
 algorithm text NOT NULL,
 parameters jsonb NOT NULL CHECK (jsonb_typeof(parameters)='object'),
 status text NOT NULL DEFAULT 'draft' CHECK (status IN ('draft','approved','retired')),
 created_at timestamptz NOT NULL DEFAULT now()
);
CREATE TABLE competitive.seasons (
 season_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
 season_code text NOT NULL UNIQUE,
 starts_at timestamptz NOT NULL,
 ends_at timestamptz NOT NULL CHECK (ends_at > starts_at),
 status text NOT NULL DEFAULT 'draft' CHECK (status IN ('draft','open','closed'))
);
-- NULL team_size denotes a shared-format pool; actual pooling policy is not yet approved.
CREATE TABLE competitive.rating_pools (
 pool_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
 season_id uuid NOT NULL REFERENCES competitive.seasons(season_id),
 mode text NOT NULL CHECK (mode IN ('normal','ranked')),
 team_size smallint CHECK (team_size BETWEEN 1 AND 4),
 policy_id text NOT NULL REFERENCES competitive.rating_policies(policy_id),
 UNIQUE NULLS NOT DISTINCT (season_id,mode,team_size)
);
CREATE TABLE competitive.player_ratings (
 pool_id uuid NOT NULL REFERENCES competitive.rating_pools(pool_id),
 player_id uuid NOT NULL REFERENCES identity.players(player_id),
 mmr numeric(12,4) NOT NULL CHECK (mmr >= 0 AND mmr <> 'NaN'::numeric),
 rated_matches integer NOT NULL DEFAULT 0 CHECK (rated_matches >= 0),
 calibration_matches integer NOT NULL DEFAULT 0 CHECK (calibration_matches >= 0 AND calibration_matches <= rated_matches),
 calibrated boolean NOT NULL DEFAULT false,
 updated_at timestamptz NOT NULL DEFAULT now(),
 PRIMARY KEY (pool_id,player_id)
);
CREATE TABLE competitive.rating_ledger (
 entry_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
 pool_id uuid NOT NULL,
 player_id uuid NOT NULL,
 match_id uuid NOT NULL,
 policy_id text NOT NULL REFERENCES competitive.rating_policies(policy_id),
 entry_kind text NOT NULL CHECK (entry_kind IN ('apply','correction')),
 corrects_entry_id uuid,
 reason text NOT NULL CHECK (length(btrim(reason)) > 0),
 mmr_before numeric(12,4) NOT NULL CHECK (mmr_before >= 0 AND mmr_before <> 'NaN'::numeric),
 mmr_after numeric(12,4) NOT NULL CHECK (mmr_after >= 0 AND mmr_after <> 'NaN'::numeric),
 delta numeric(13,4) GENERATED ALWAYS AS (mmr_after - mmr_before) STORED,
 occurred_at timestamptz NOT NULL DEFAULT now(),
 UNIQUE(entry_id,pool_id,player_id,match_id),
 FOREIGN KEY (pool_id,player_id) REFERENCES competitive.player_ratings(pool_id,player_id),
 FOREIGN KEY (match_id,player_id) REFERENCES matches.participants(match_id,player_id),
 FOREIGN KEY (corrects_entry_id,pool_id,player_id,match_id) REFERENCES competitive.rating_ledger(entry_id,pool_id,player_id,match_id),
 CHECK ((entry_kind='apply' AND corrects_entry_id IS NULL) OR (entry_kind='correction' AND corrects_entry_id IS NOT NULL AND corrects_entry_id <> entry_id))
);
CREATE UNIQUE INDEX rating_one_apply ON competitive.rating_ledger(pool_id,player_id,match_id) WHERE entry_kind='apply';
CREATE UNIQUE INDEX rating_one_correction ON competitive.rating_ledger(corrects_entry_id) WHERE entry_kind='correction';
CREATE INDEX rating_history ON competitive.rating_ledger(player_id,pool_id,occurred_at,entry_id);
CREATE TABLE competitive.military_rank_definitions (
 policy_id text NOT NULL REFERENCES competitive.rating_policies(policy_id),
 rank_code text NOT NULL,
 display_name text NOT NULL,
 minimum_mmr numeric(12,4) NOT NULL CHECK (minimum_mmr >= 0 AND minimum_mmr <> 'NaN'::numeric),
 PRIMARY KEY (policy_id,rank_code),
 UNIQUE(policy_id,minimum_mmr)
);
-- Defense in depth only. A verified flag alone is NOT authoritative evidence;
-- a separate future trusted result writer is required before activation.
CREATE FUNCTION competitive.check_rating_entry() RETURNS trigger
LANGUAGE plpgsql SET search_path=pg_catalog AS $$
DECLARE p record; m record;
BEGIN
 SELECT rp.mode,rp.team_size,rp.policy_id,s.starts_at,s.ends_at,s.status AS season_status,pol.status AS policy_status
 INTO STRICT p FROM competitive.rating_pools rp JOIN competitive.seasons s USING(season_id)
 JOIN competitive.rating_policies pol USING(policy_id) WHERE rp.pool_id=NEW.pool_id;
 SELECT mm.mode,mm.status,mm.integrity_status,mm.ended_at,mp.result
 INTO STRICT m FROM matches.matches mm JOIN matches.participants mp USING(match_id)
 WHERE mm.match_id=NEW.match_id AND mp.player_id=NEW.player_id;
 IF NEW.entry_kind='apply' AND (p.policy_status <> 'approved' OR p.season_status <> 'open'
 OR NEW.policy_id <> p.policy_id OR m.mode <> p.mode OR m.status <> 'completed'
 OR m.integrity_status <> 'verified' OR m.ended_at IS NULL OR m.ended_at < p.starts_at OR m.ended_at >= p.ends_at
 OR m.result IS NULL OR m.result NOT IN ('win','loss','draw')
 OR (p.team_size IS NOT NULL AND NOT EXISTS (SELECT 1 FROM matchmaking.assignments a WHERE a.match_id=NEW.match_id AND a.team_size=p.team_size AND a.cancelled_at IS NULL))) THEN
 RAISE EXCEPTION 'Rating application requires approved pool and eligible verified match';
 END IF;
 RETURN NEW;
END $$;
CREATE TRIGGER rating_entry_gate BEFORE INSERT ON competitive.rating_ledger FOR EACH ROW EXECUTE FUNCTION competitive.check_rating_entry();
-- No runtime role is granted access. This is a future controlled read projection.
CREATE VIEW competitive.ranked_ratings_public WITH (security_barrier=true) AS
 SELECT r.player_id,p.season_id,p.team_size,r.mmr,r.rated_matches,r.updated_at
 FROM competitive.player_ratings r JOIN competitive.rating_pools p USING(pool_id)
 JOIN competitive.seasons s USING(season_id) JOIN competitive.rating_policies pol USING(policy_id)
 WHERE p.mode='ranked' AND r.calibrated AND s.status IN ('open','closed') AND pol.status IN ('approved','retired');
REVOKE ALL ON ALL TABLES IN SCHEMA competitive FROM PUBLIC;
REVOKE ALL ON ALL FUNCTIONS IN SCHEMA competitive FROM PUBLIC;
-- No seed seasons, pools, policies, ratings, rank thresholds or synthetic results.
INSERT INTO gzh_meta.schema_migrations(version,sha256) VALUES (7, :'migration_sha');
\endif
COMMIT;
