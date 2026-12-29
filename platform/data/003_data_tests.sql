-- Rollback-only synthetic tests. Any assertion fails the command via ON_ERROR_STOP.
\set ON_ERROR_STOP on
BEGIN;
SET LOCAL ROLE investment_auth;
DO $$
DECLARE n integer; iat bigint:=floor(extract(epoch FROM statement_timestamp()))::bigint;
BEGIN
 SELECT count(*) INTO n FROM investment.resolve_identity('https://issuer.example.invalid','alice','10000000-0000-4000-8000-000000000002','synthetic-alice',iat);
 IF n<>1 THEN RAISE EXCEPTION 'expected active auth'; END IF;
 SELECT count(*) INTO n FROM investment.resolve_identity('https://issuer.example.invalid','bob','10000000-0000-4000-8000-000000000001','synthetic-bob',iat);
 IF n<>0 THEN RAISE EXCEPTION 'cross-tenant auth leaked'; END IF;
 SELECT count(*) INTO n FROM investment.resolve_identity('https://issuer.example.invalid','alice','10000000-0000-4000-8000-000000000002','synthetic-bob',iat);
 IF n<>0 THEN RAISE EXCEPTION 'session substitution accepted'; END IF;
 SELECT count(*) INTO n FROM investment.resolve_identity('https://issuer.example.invalid','alice','10000000-0000-4000-8000-000000000002','synthetic-alice',iat+3600);
 IF n<>0 THEN RAISE EXCEPTION 'future token accepted'; END IF;
 BEGIN PERFORM * FROM investment.principal; RAISE EXCEPTION 'auth direct table read unexpectedly allowed'; EXCEPTION WHEN insufficient_privilege THEN NULL; END;
 RAISE NOTICE 'identity checks passed';
END $$;
RESET ROLE;
SET LOCAL ROLE investment_api;
DO $$ BEGIN
 IF EXISTS(SELECT 1 FROM investment.request_context()) THEN RAISE EXCEPTION 'unset context passed'; END IF;
 IF EXISTS(SELECT 1 FROM investment.profile_version) THEN RAISE EXCEPTION 'unset context exposed rows'; END IF;
 PERFORM set_config('app.tenant_id','not-a-uuid',true);
 IF EXISTS(SELECT 1 FROM investment.request_context()) THEN RAISE EXCEPTION 'bad context passed'; END IF;
 BEGIN PERFORM * FROM investment.membership; RAISE EXCEPTION 'direct membership read allowed'; EXCEPTION WHEN insufficient_privilege THEN NULL; END;
 RAISE NOTICE 'fail closed / grants checks passed';
END $$;
SELECT set_config('app.tenant_id','10000000-0000-4000-8000-000000000002',true),
 set_config('app.principal_id','20000000-0000-4000-8000-000000000002',true),
 set_config('app.session_id','synthetic-bob',true),
 set_config('app.token_iat',floor(extract(epoch FROM statement_timestamp()))::bigint::text,true);
DO $$
DECLARE p jsonb:='{"goal":"preserve","horizon":"1to3","liquidity":"mid","experience":"intermediate","risk":"mid","market":"mixed","unit":"IRR","language":"fa","timezone":"Asia/Tehran","notification":"none","quietHours":"none","researchConsent":true,"activityConsent":false}';
 r investment.profile_version%ROWTYPE; n integer;
BEGIN
 SELECT * INTO r FROM investment.append_profile(0,'30000000-0000-4000-8000-000000000001',1,p,'40000000-0000-4000-8000-000000000001');
 IF r.version<>1 THEN RAISE EXCEPTION 'initial version wrong'; END IF;
 SELECT * INTO r FROM investment.append_profile(0,'30000000-0000-4000-8000-000000000001',1,p,'40000000-0000-4000-8000-000000000099');
 IF r.version<>1 THEN RAISE EXCEPTION 'replay wrong'; END IF;
 SELECT count(*) INTO n FROM investment.audit_event;
 IF n<>3 THEN RAISE EXCEPTION 'expected profile +2 consent audit, replay not duplicated: %',n; END IF;
 BEGIN
 PERFORM investment.append_profile(0,'30000000-0000-4000-8000-000000000001',1,jsonb_set(p,'{risk}','"low"'),'40000000-0000-4000-8000-000000000001');
 RAISE EXCEPTION 'changed replay accepted'; EXCEPTION WHEN invalid_parameter_value THEN NULL; END;
 BEGIN
 PERFORM investment.append_profile(0,'30000000-0000-4000-8000-000000000009',1,p,'40000000-0000-4000-8000-000000000001');
 RAISE EXCEPTION 'stale version accepted'; EXCEPTION WHEN serialization_failure THEN NULL; END;
 BEGIN
 PERFORM investment.append_profile(1,'30000000-0000-4000-8000-000000000009',1,p||'{"unknown":"field"}'::jsonb,'40000000-0000-4000-8000-000000000001');
 RAISE EXCEPTION 'invalid profile accepted'; EXCEPTION WHEN invalid_parameter_value THEN NULL; END;
 SELECT * INTO r FROM investment.append_profile(1,'30000000-0000-4000-8000-000000000002',1,jsonb_set(p,'{researchConsent}','false'),'40000000-0000-4000-8000-000000000002');
 IF r.version<>2 THEN RAISE EXCEPTION 'v2 wrong'; END IF;
 SELECT count(*) INTO n FROM investment.consent_event;
 IF n<>3 THEN RAISE EXCEPTION 'consent trail wrong: %',n; END IF;
 SELECT count(*) INTO n FROM investment.consent_event WHERE purpose='research' AND profile_version=2 AND NOT granted;
 IF n<>1 THEN RAISE EXCEPTION 'revocation missing'; END IF;
 PERFORM investment.append_decision('50000000-0000-4000-8000-000000000001',1,'fixture-v1','{"choice":"watch","exposureBp":1800}','40000000-0000-4000-8000-000000000003');
 BEGIN UPDATE investment.profile_version SET payload=p; RAISE EXCEPTION 'direct UPDATE allowed'; EXCEPTION WHEN insufficient_privilege THEN NULL; END;
 BEGIN DELETE FROM investment.audit_event; RAISE EXCEPTION 'direct DELETE allowed'; EXCEPTION WHEN insufficient_privilege THEN NULL; END;
 BEGIN INSERT INTO investment.audit_event(tenant_id,principal_id,action,target_type,target_ref,outcome,correlation_id) VALUES('10000000-0000-4000-8000-000000000002','20000000-0000-4000-8000-000000000002','profile.created','profile','30000000-0000-4000-8000-000000000001','success','40000000-0000-4000-8000-000000000003'); RAISE EXCEPTION 'direct audit INSERT allowed'; EXCEPTION WHEN insufficient_privilege THEN NULL; END;
 RAISE NOTICE 'append, replay, stale, invalid schema, revoke consent, decision and immutable privileges passed';
END $$;
-- Alice is organization owner, still not authorized to view Bob's personal rows.
SELECT set_config('app.principal_id','20000000-0000-4000-8000-000000000001',true),set_config('app.session_id','synthetic-alice',true);
DO $$ BEGIN
 IF NOT EXISTS(SELECT 1 FROM investment.request_context()) THEN RAISE EXCEPTION 'Alice context missing'; END IF;
 IF EXISTS(SELECT 1 FROM investment.profile_version) OR EXISTS(SELECT 1 FROM investment.consent_event) OR EXISTS(SELECT 1 FROM investment.decision_snapshot) OR EXISTS(SELECT 1 FROM investment.audit_event) THEN RAISE EXCEPTION 'organization member isolation failed'; END IF;
 RAISE NOTICE 'organization owner isolation passed';
END $$;
SELECT set_config('app.principal_id','20000000-0000-4000-8000-000000000003',true),set_config('app.session_id','synthetic-viewer',true);
DO $$ BEGIN
 IF NOT EXISTS(SELECT 1 FROM investment.request_context()) THEN RAISE EXCEPTION 'viewer context missing'; END IF;
 BEGIN PERFORM investment.append_profile(0,gen_random_uuid(),1,'{}',gen_random_uuid()); RAISE EXCEPTION 'viewer write unexpectedly permitted'; EXCEPTION WHEN insufficient_privilege THEN NULL; END;
 RAISE NOTICE 'viewer deny passed';
END $$;
-- Exact iat revocation boundary must match identity adapter, even after prior auth.
RESET ROLE;
SET LOCAL ROLE investment_owner;
UPDATE investment.principal SET revoked_before=current_setting('app.token_iat')::bigint WHERE id='20000000-0000-4000-8000-000000000002';
RESET ROLE;
SET LOCAL ROLE investment_auth;
DO $$ BEGIN
 IF EXISTS(SELECT 1 FROM investment.resolve_identity('https://issuer.example.invalid','bob','10000000-0000-4000-8000-000000000002','synthetic-bob',current_setting('app.token_iat')::bigint)) THEN RAISE EXCEPTION 'exact revocation epoch accepted by auth'; END IF;
END $$;
RESET ROLE;
SET LOCAL ROLE investment_api;
SELECT set_config('app.principal_id','20000000-0000-4000-8000-000000000002',true),set_config('app.session_id','synthetic-bob',true);
DO $$ BEGIN
 IF EXISTS (SELECT 1 FROM investment.request_context()) OR EXISTS (SELECT 1 FROM investment.profile_version) THEN RAISE EXCEPTION 'revocation epoch boundary RLS failed'; END IF;
 RAISE NOTICE 'exact revocation epoch denied by DB and auth';
END $$;
-- Simulate operator/session revocation AFTER an auth verdict. Statement-local RLS denies immediately.
RESET ROLE;
SET LOCAL ROLE investment_owner;
UPDATE investment.principal SET revoked_before=0 WHERE id='20000000-0000-4000-8000-000000000002';
UPDATE investment.identity_session SET status='revoked' WHERE principal_id='20000000-0000-4000-8000-000000000002';
RESET ROLE;
SET LOCAL ROLE investment_api;
SELECT set_config('app.principal_id','20000000-0000-4000-8000-000000000002',true),set_config('app.session_id','synthetic-bob',true);
DO $$ BEGIN
 IF EXISTS (SELECT 1 FROM investment.request_context()) OR EXISTS (SELECT 1 FROM investment.profile_version) THEN RAISE EXCEPTION 'revoked session still reads'; END IF;
 RAISE NOTICE 'session revocation after context selection passed';
END $$;
ROLLBACK;
\echo 'PASS: rollback-only data assertion groups (actual PostgreSQL execution required)'
