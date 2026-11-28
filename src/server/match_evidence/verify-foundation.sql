\set ON_ERROR_STOP on
BEGIN READ ONLY;
DO $$ BEGIN
 IF (SELECT count(*) FROM gzh_meta.schema_migrations WHERE version BETWEEN 1 AND 8)<>8 THEN RAISE EXCEPTION 'Migration history incomplete'; END IF;
 IF (SELECT count(*) FROM information_schema.tables WHERE table_schema='match_evidence' AND table_type='BASE TABLE')<>4 THEN RAISE EXCEPTION 'Evidence schema mismatch'; END IF;
 IF has_schema_privilege('gzh_lobby','match_evidence','USAGE') OR has_schema_privilege('gzh_identity','match_evidence','USAGE') THEN RAISE EXCEPTION 'Unexpected runtime access'; END IF;
 IF EXISTS(SELECT 1 FROM match_evidence.contexts) OR EXISTS(SELECT 1 FROM match_evidence.observations) OR EXISTS(SELECT 1 FROM match_evidence.replay_artifacts) OR EXISTS(SELECT 1 FROM match_evidence.review_requests) THEN RAISE EXCEPTION 'Foundation must be empty'; END IF;
 IF EXISTS(SELECT 1 FROM competitive.player_ratings) OR EXISTS(SELECT 1 FROM competitive.rating_ledger) OR EXISTS(SELECT 1 FROM competitive.ranked_ratings_public) THEN RAISE EXCEPTION 'Unexpected official rating'; END IF;
END $$;
SELECT version,sha256,applied_at FROM gzh_meta.schema_migrations ORDER BY version;
COMMIT;
