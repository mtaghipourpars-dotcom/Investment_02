-- Independent PostgreSQL runtime acceptance, synthetic disposable cluster ONLY.
-- Requires 001 migration and 002 seed, and data team's rollback-only 003 assertions.
-- A persistent synthetic row is deliberately committed to verify context isolation
-- across transaction boundaries (dispose the entire test cluster after the run).
\set ON_ERROR_STOP on
DO $$
BEGIN
 IF EXISTS (
   SELECT 1 FROM pg_roles WHERE rolname IN ('investment_owner','investment_api','investment_auth')
   AND (rolcanlogin OR rolsuper OR rolbypassrls OR rolcreaterole OR rolcreatedb)
 ) THEN RAISE EXCEPTION 'role privilege boundary failed'; END IF;
 IF (SELECT count(*) FROM pg_roles WHERE rolname IN ('investment_owner','investment_api','investment_auth'))<>3
 THEN RAISE EXCEPTION 'expected roles missing'; END IF;
 IF (SELECT count(*) FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace
 WHERE n.nspname='investment' AND c.relname IN ('profile_version','consent_event','decision_snapshot','audit_event','portfolio_account','ledger_event')
 AND c.relrowsecurity AND c.relforcerowsecurity AND c.relkind='r')<>6
 THEN RAISE EXCEPTION 'FORCE RLS coverage incomplete'; END IF;
 IF pg_has_role('investment_api','investment_owner','MEMBER')
 OR pg_has_role('investment_auth','investment_owner','MEMBER')
 OR pg_has_role('investment_api','investment_auth','MEMBER')
 OR pg_has_role('investment_auth','investment_api','MEMBER')
 THEN RAISE EXCEPTION 'role separation failed'; END IF;
 IF has_function_privilege('investment_api','investment.resolve_identity(text,text,uuid,text,bigint)','EXECUTE')
 OR has_function_privilege('investment_auth','investment.append_profile(bigint,uuid,integer,jsonb,uuid)','EXECUTE')
 OR has_table_privilege('investment_api','investment.identity_session','SELECT')
 OR has_table_privilege('investment_auth','investment.profile_version','SELECT')
 OR has_table_privilege('investment_api','investment.profile_version','UPDATE,DELETE,TRUNCATE,INSERT')
 THEN RAISE EXCEPTION 'unexpected direct privilege'; END IF;
 RAISE NOTICE 'QA-RLS-01 role/policy metadata separation passed';
END $$;

BEGIN;
SET LOCAL ROLE investment_api;
SELECT set_config('app.tenant_id','10000000-0000-4000-8000-000000000002',true),
 set_config('app.principal_id','20000000-0000-4000-8000-000000000002',true),
 set_config('app.session_id','synthetic-bob',true),
 set_config('app.token_iat',floor(extract(epoch FROM statement_timestamp()))::bigint::text,true);
DO $$
DECLARE v investment.profile_version%ROWTYPE;
BEGIN
 SELECT * INTO v FROM investment.append_profile(0,'60000000-0000-4000-8000-000000000001',1,
 '{"goal":"preserve","horizon":"1to3","liquidity":"mid","experience":"intermediate","risk":"mid","market":"mixed","unit":"IRR","language":"fa","timezone":"Asia/Tehran","notification":"none","quietHours":"none","researchConsent":true,"activityConsent":false}',
 '60000000-0000-4000-8000-000000000099');
 IF v.version IS DISTINCT FROM 1::bigint THEN RAISE EXCEPTION 'QA fixture wrong version'; END IF;
 IF (SELECT count(*) FROM investment.profile_version)<>1 THEN RAISE EXCEPTION 'QA fixture missing'; END IF;
END $$;
COMMIT;

-- Same physical psql backend, new transaction: no stale context from previous request.
BEGIN;
SET LOCAL ROLE investment_api;
DO $$ BEGIN
 IF EXISTS(SELECT 1 FROM investment.request_context()) OR EXISTS(SELECT 1 FROM investment.profile_version)
 OR EXISTS(SELECT 1 FROM investment.audit_event) OR EXISTS(SELECT 1 FROM investment.consent_event)
 THEN RAISE EXCEPTION 'context retention across commit / protected rows leaked'; END IF;
 RAISE NOTICE 'QA-RLS-02 no context leakage after commit';
END $$;
SELECT set_config('app.tenant_id','10000000-0000-4000-8000-000000000002',true),
 set_config('app.principal_id','20000000-0000-4000-8000-000000000001',true),
 set_config('app.session_id','synthetic-alice',true),
 set_config('app.token_iat',floor(extract(epoch FROM statement_timestamp()))::bigint::text,true);
DO $$ BEGIN
 IF (SELECT count(*) FROM investment.request_context() WHERE membership_role='owner')<>1
 OR EXISTS(SELECT 1 FROM investment.profile_version)
 OR EXISTS(SELECT 1 FROM investment.audit_event)
 OR EXISTS(SELECT 1 FROM investment.consent_event)
 THEN RAISE EXCEPTION 'owner saw committed org peer data or own identity absent'; END IF;
 RAISE NOTICE 'QA-RLS-03 org owner cannot read committed peer data';
END $$;
ROLLBACK;

BEGIN;
SET LOCAL ROLE investment_api;
DO $$ BEGIN
 IF EXISTS(SELECT 1 FROM investment.request_context()) OR EXISTS(SELECT 1 FROM investment.profile_version)
 THEN RAISE EXCEPTION 'context retention across rollback'; END IF;
END $$;
SELECT set_config('app.tenant_id','10000000-0000-4000-8000-000000000002',true),
 set_config('app.principal_id','20000000-0000-4000-8000-000000000002',true),
 set_config('app.session_id','synthetic-bob',true),
 set_config('app.token_iat',floor(extract(epoch FROM statement_timestamp()))::bigint::text,true);
DO $$ BEGIN
 IF (SELECT count(*) FROM investment.profile_version WHERE request_id='60000000-0000-4000-8000-000000000001')<>1
 OR (SELECT count(*) FROM investment.consent_event)<>2
 OR (SELECT count(*) FROM investment.audit_event WHERE correlation_id='60000000-0000-4000-8000-000000000099')<>3
 THEN RAISE EXCEPTION 'committed data/audit counts changed'; END IF;
 RAISE NOTICE 'QA-RLS-04 no leakage after rollback and committed data persists';
END $$;
ROLLBACK;
\echo 'PASS: four independent role, RLS, transaction-context and persistence assertion groups'
