\set ON_ERROR_STOP on
BEGIN READ ONLY;
DO $$ BEGIN
 IF (SELECT array_agg(version ORDER BY version) FROM gzh_meta.schema_migrations) <> ARRAY[1,2,3,4,5,6,7,8,9] THEN RAISE EXCEPTION 'Migration history mismatch'; END IF;
 IF (SELECT count(*) FROM information_schema.tables WHERE table_schema='match_lifecycle' AND table_type='BASE TABLE')<>4 THEN RAISE EXCEPTION 'Lifecycle schema mismatch'; END IF;
 IF NOT has_schema_privilege('gzh_lobby','match_lifecycle','USAGE') OR NOT has_schema_privilege('gzh_lobby','match_evidence','USAGE') OR has_schema_privilege('gzh_identity','match_lifecycle','USAGE') OR has_schema_privilege('gzh_identity','match_evidence','USAGE') THEN RAISE EXCEPTION 'Schema privilege mismatch'; END IF;
 IF NOT has_table_privilege('gzh_lobby','match_evidence.observations','INSERT') OR has_table_privilege('gzh_lobby','match_evidence.observations','UPDATE') OR has_table_privilege('gzh_lobby','match_evidence.observations','DELETE') OR has_table_privilege('gzh_lobby','match_evidence.replay_artifacts','INSERT') OR has_table_privilege('gzh_lobby','match_evidence.review_requests','INSERT') OR has_column_privilege('gzh_lobby','matches.matches','integrity_status','UPDATE') OR has_column_privilege('gzh_lobby','matches.participants','result','UPDATE') THEN RAISE EXCEPTION 'Runtime privilege mismatch'; END IF;
 IF EXISTS(SELECT 1 FROM competitive.player_ratings) OR EXISTS(SELECT 1 FROM competitive.rating_ledger) OR EXISTS(SELECT 1 FROM competitive.ranked_ratings_public) THEN RAISE EXCEPTION 'Unexpected official rating'; END IF;
END $$;
SELECT version,sha256,applied_at FROM gzh_meta.schema_migrations ORDER BY version;
COMMIT;
