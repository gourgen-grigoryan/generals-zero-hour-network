\set ON_ERROR_STOP on
BEGIN;
SET LOCAL ROLE gzh_dev_owner;
SET LOCAL search_path=pg_catalog;
DO $$
DECLARE a uuid; b uuid; p uuid; q uuid; room uuid; nm uuid; rm uuid; ev uuid:=gen_random_uuid(); d text:=repeat('a',64);
BEGIN
 INSERT INTO identity.accounts(email) VALUES(gen_random_uuid()::text||'@example.invalid') RETURNING account_id INTO a;
 INSERT INTO identity.accounts(email) VALUES(gen_random_uuid()::text||'@example.invalid') RETURNING account_id INTO b;
 INSERT INTO identity.players(account_id,nickname) VALUES(a,gen_random_uuid()::text) RETURNING player_id INTO p;
 INSERT INTO identity.players(account_id,nickname) VALUES(b,gen_random_uuid()::text) RETURNING player_id INTO q;
 INSERT INTO lobby.rooms(host_player_id,name,capacity) VALUES(p,'isolated-schema-test',2) RETURNING room_id INTO room;
 INSERT INTO matches.matches(mode) VALUES('custom') RETURNING match_id INTO nm;
 INSERT INTO matches.matches(mode) VALUES('ranked') RETURNING match_id INTO rm;
 INSERT INTO matchmaking.assignments(match_id,team_size,expires_at,policy_version) VALUES(rm,1,now()+interval '2 minutes','dev-fifo-v1');
 INSERT INTO matches.participants(match_id,slot,player_id) VALUES(nm,1,p),(rm,1,q);
 INSERT INTO match_evidence.contexts(match_id,origin,product_mode,room_id,ruleset_sha256,roster_sha256) VALUES(nm,'custom_lobby','normal',room,d,d);
 INSERT INTO match_evidence.contexts(match_id,origin,product_mode,assignment_id,ruleset_sha256,roster_sha256) VALUES(rm,'quickmatch','ranked',rm,d,d);
 BEGIN
  UPDATE match_evidence.contexts SET origin='custom_lobby',product_mode='normal',room_id=room,assignment_id=NULL WHERE match_id=rm;
  RAISE EXCEPTION 'test failed: ranked custom context accepted';
 EXCEPTION WHEN check_violation THEN NULL; END;
 BEGIN
  UPDATE match_evidence.contexts SET product_mode='ranked' WHERE match_id=nm;
  RAISE EXCEPTION 'test failed: cross-mode context accepted';
 EXCEPTION WHEN check_violation THEN NULL; END;
 INSERT INTO match_evidence.observations(match_id,player_id,kind,source_event_id,payload_sha256) VALUES(nm,p,'start_claim',ev,d);
 BEGIN
  INSERT INTO match_evidence.observations(match_id,player_id,kind,source_event_id,payload_sha256) VALUES(nm,p,'end_claim',ev,d);
  RAISE EXCEPTION 'test failed: duplicate event accepted';
 EXCEPTION WHEN unique_violation THEN NULL; END;
 BEGIN
  INSERT INTO match_evidence.observations(match_id,player_id,kind,source_event_id,payload_sha256) VALUES(nm,q,'result_claim',gen_random_uuid(),d);
  RAISE EXCEPTION 'test failed: nonparticipant accepted';
 EXCEPTION WHEN foreign_key_violation THEN NULL; END;
 BEGIN
  INSERT INTO match_evidence.replay_artifacts(match_id,player_id,sha256,byte_count,storage_key) VALUES(nm,p,d,0,gen_random_uuid());
  RAISE EXCEPTION 'test failed: zero bytes accepted';
 EXCEPTION WHEN check_violation THEN NULL; END;
 INSERT INTO match_evidence.replay_artifacts(match_id,player_id,sha256,byte_count,storage_key) VALUES(nm,p,d,100,gen_random_uuid());
 INSERT INTO match_evidence.review_requests(match_id,revision,reason_code) VALUES(nm,1,'missing_evidence');
 BEGIN
  INSERT INTO match_evidence.review_requests(match_id,revision,previous_revision,reason_code) VALUES(nm,3,2,'policy_pending');
  RAISE EXCEPTION 'test failed: missing predecessor accepted';
 EXCEPTION WHEN foreign_key_violation THEN NULL; END;
 INSERT INTO match_evidence.review_requests(match_id,revision,previous_revision,reason_code) VALUES(nm,2,1,'policy_pending');
 IF EXISTS(SELECT 1 FROM matches.matches WHERE match_id IN(nm,rm) AND (integrity_status<>'pending' OR status<>'created' OR started_at IS NOT NULL OR ended_at IS NOT NULL)) THEN RAISE EXCEPTION 'Official match changed'; END IF;
 RAISE NOTICE 'PASS: two origins, mode guard, duplicate claim, participant FK, artifact size, review chain, unchanged result';
END $$;
ROLLBACK;
