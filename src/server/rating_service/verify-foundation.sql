\set ON_ERROR_STOP on
DO $$ BEGIN
 IF NOT EXISTS (SELECT 1 FROM gzh_meta.schema_migrations WHERE version=7) THEN RAISE EXCEPTION 'Migration missing'; END IF;
 IF (SELECT count(*) FROM information_schema.tables WHERE table_schema='competitive' AND table_type='BASE TABLE') <> 6 THEN RAISE EXCEPTION 'Unexpected competitive table count'; END IF;
 IF has_schema_privilege('gzh_lobby','competitive','USAGE') THEN RAISE EXCEPTION 'Lobby must not access competitive schema'; END IF;
 IF EXISTS (SELECT 1 FROM competitive.player_ratings) OR EXISTS (SELECT 1 FROM competitive.rating_ledger) THEN RAISE EXCEPTION 'Foundation expects no official ratings'; END IF;
 IF EXISTS (SELECT 1 FROM competitive.ranked_ratings_public) THEN RAISE EXCEPTION 'Unexpected public ratings'; END IF;
END $$;
SELECT version,applied_at FROM gzh_meta.schema_migrations WHERE version=7;
