-- Production Data & Identity Platform increment 1. PostgreSQL 16+.
-- Run in a NEW disposable database as a trusted migration administrator (CREATEROLE,
-- ability to SET ROLE and CREATE schema). Do not apply over the prior candidate schema.
\set ON_ERROR_STOP on
BEGIN;
DO $$
BEGIN
 IF current_setting('server_version_num')::integer < 160000 THEN RAISE EXCEPTION 'PostgreSQL 16+ required'; END IF;
 IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname IN ('investment_owner','investment_api','investment_auth')) THEN
   RAISE EXCEPTION 'Investment roles already exist: inspect before retry; cluster-wide roles intended';
 END IF;
END $$;
CREATE ROLE investment_owner NOLOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS;
CREATE ROLE investment_auth NOLOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS;
CREATE ROLE investment_api NOLOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS;
CREATE SCHEMA investment AUTHORIZATION investment_owner;
REVOKE ALL ON SCHEMA investment FROM PUBLIC;
SET LOCAL ROLE investment_owner;
SET LOCAL search_path = investment, pg_catalog;
ALTER DEFAULT PRIVILEGES REVOKE EXECUTE ON FUNCTIONS FROM PUBLIC;
ALTER DEFAULT PRIVILEGES REVOKE ALL ON TABLES FROM PUBLIC;
CREATE TABLE tenant(
 id uuid PRIMARY KEY, kind text NOT NULL CHECK(kind IN('individual','organization')),
 status text NOT NULL DEFAULT 'active' CHECK(status IN('active','suspended','closed')),
 created_at timestamptz NOT NULL DEFAULT clock_timestamp()
);
CREATE TABLE principal(
 id uuid PRIMARY KEY, issuer text NOT NULL CHECK(length(issuer) BETWEEN 1 AND 2048),
 subject text NOT NULL CHECK(length(subject) BETWEEN 1 AND 255),
 status text NOT NULL DEFAULT 'active' CHECK(status IN('active','suspended','closed')),
 revoked_before bigint NOT NULL DEFAULT 0 CHECK(revoked_before>=0),
 created_at timestamptz NOT NULL DEFAULT clock_timestamp(), UNIQUE(issuer,subject)
);
CREATE TABLE membership(
 tenant_id uuid NOT NULL REFERENCES tenant(id), principal_id uuid NOT NULL REFERENCES principal(id),
 role text NOT NULL CHECK(role IN('owner','member','viewer')),
 status text NOT NULL DEFAULT 'active' CHECK(status IN('active','suspended','closed')),
 created_at timestamptz NOT NULL DEFAULT clock_timestamp(), PRIMARY KEY(tenant_id,principal_id)
);
CREATE TABLE identity_session(
 principal_id uuid NOT NULL REFERENCES principal(id),
 session_id text NOT NULL CHECK(length(session_id) BETWEEN 1 AND 255),
 status text NOT NULL DEFAULT 'active' CHECK(status IN('active','revoked')),
 created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 expires_at timestamptz NOT NULL, revoked_before bigint NOT NULL DEFAULT 0 CHECK(revoked_before>=0),
 PRIMARY KEY(principal_id,session_id), CHECK(expires_at>created_at)
);
CREATE INDEX session_expiry ON identity_session(expires_at);
CREATE TABLE profile_version(
 tenant_id uuid NOT NULL, principal_id uuid NOT NULL, version bigint NOT NULL CHECK(version>0),
 payload jsonb NOT NULL CHECK(jsonb_typeof(payload)='object' AND octet_length(payload::text)<=4096),
 schema_version integer NOT NULL CHECK(schema_version=1),
 created_at timestamptz NOT NULL DEFAULT clock_timestamp(), request_id uuid NOT NULL,
 PRIMARY KEY(tenant_id,principal_id,version), UNIQUE(tenant_id,principal_id,request_id),
 FOREIGN KEY(tenant_id,principal_id) REFERENCES membership
);
CREATE TABLE consent_event(
 tenant_id uuid NOT NULL, principal_id uuid NOT NULL, id uuid NOT NULL,
 profile_version bigint NOT NULL, purpose text NOT NULL CHECK(purpose IN('research','activity')),
 granted boolean NOT NULL, notice_version text NOT NULL CHECK(notice_version='profile-v1-candidate'),
 occurred_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 PRIMARY KEY(tenant_id,principal_id,id), UNIQUE(tenant_id,principal_id,profile_version,purpose),
 FOREIGN KEY(tenant_id,principal_id,profile_version) REFERENCES profile_version
);
CREATE TABLE decision_snapshot(
 tenant_id uuid NOT NULL, principal_id uuid NOT NULL, id uuid NOT NULL, profile_version bigint NOT NULL,
 source_version text NOT NULL CHECK(length(source_version) BETWEEN 1 AND 80),
 evidence jsonb NOT NULL CHECK(jsonb_typeof(evidence)='object' AND octet_length(evidence::text)<=4096),
 created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 PRIMARY KEY(tenant_id,principal_id,id),
 FOREIGN KEY(tenant_id,principal_id,profile_version) REFERENCES profile_version
);
CREATE TABLE portfolio_account(
 tenant_id uuid NOT NULL, owner_id uuid NOT NULL, id uuid NOT NULL,
 label text NOT NULL CHECK(length(label) BETWEEN 1 AND 80),
 PRIMARY KEY(tenant_id,owner_id,id), FOREIGN KEY(tenant_id,owner_id) REFERENCES membership
);
CREATE TABLE ledger_event(
 tenant_id uuid NOT NULL, owner_id uuid NOT NULL, id uuid NOT NULL, account_id uuid NOT NULL,
 instrument_id text, event_type text NOT NULL CHECK(event_type IN('cash_in','cash_out','buy_recorded','sell_recorded','adjustment')),
 quantity numeric(30,10), amount_irr bigint NOT NULL, occurred_at timestamptz NOT NULL,
 source_ref text NOT NULL CHECK(length(source_ref) BETWEEN 1 AND 128),
 PRIMARY KEY(tenant_id,owner_id,id), UNIQUE(tenant_id,owner_id,account_id,source_ref),
 FOREIGN KEY(tenant_id,owner_id,account_id) REFERENCES portfolio_account
);
CREATE TABLE audit_event(
 tenant_id uuid NOT NULL, principal_id uuid NOT NULL, id uuid NOT NULL DEFAULT gen_random_uuid(),
 action text NOT NULL CHECK(action IN('profile.created','consent.recorded','decision.created')),
 target_type text NOT NULL CHECK(target_type IN('profile','consent','decision')),
 target_ref uuid NOT NULL, outcome text NOT NULL CHECK(outcome='success'),
 correlation_id uuid NOT NULL, occurred_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 PRIMARY KEY(tenant_id,principal_id,id), FOREIGN KEY(tenant_id,principal_id) REFERENCES membership
);
CREATE INDEX consent_latest ON consent_event(tenant_id,principal_id,purpose,profile_version DESC);
CREATE INDEX decision_history ON decision_snapshot(tenant_id,principal_id,created_at DESC,id);
CREATE INDEX ledger_lookup ON ledger_event(tenant_id,owner_id,account_id,occurred_at DESC,id);
CREATE INDEX audit_lookup ON audit_event(tenant_id,principal_id,occurred_at DESC,id);
-- Only the auth role can resolve a known, verified issuer/subject. No auth tables are readable by service roles.
CREATE FUNCTION resolve_identity(p_issuer text,p_subject text,p_tenant uuid,p_session text,p_iat bigint)
RETURNS TABLE(principal_id uuid,tenant_id uuid,membership_role text,principal_status text,membership_status text,session_status text,revoked_before bigint)
LANGUAGE sql STABLE SECURITY DEFINER SET search_path=pg_catalog,investment,pg_temp AS $$
 SELECT p.id,t.id,m.role,p.status,m.status,s.status,greatest(p.revoked_before,s.revoked_before)
 FROM investment.principal p
 JOIN investment.membership m ON m.principal_id=p.id
 JOIN investment.tenant t ON t.id=m.tenant_id
 JOIN investment.identity_session s ON s.principal_id=p.id
 WHERE p.issuer=p_issuer AND p.subject=p_subject AND m.tenant_id=p_tenant AND s.session_id=p_session
 AND p.status='active' AND m.status='active' AND t.status='active' AND s.status='active'
 AND s.expires_at>statement_timestamp()
 AND p_iat>greatest(p.revoked_before,s.revoked_before,0)
 AND p_iat>=floor(extract(epoch FROM s.created_at))::bigint
 AND p_iat<=floor(extract(epoch FROM statement_timestamp()))::bigint+30;
$$;
-- Independently revalidate membership and live session at every protected statement.
-- A malformed, missing or stale context yields no identity rather than granting access.
CREATE FUNCTION request_context()
RETURNS TABLE(tenant_id uuid,principal_id uuid,membership_role text)
LANGUAGE plpgsql STABLE SECURITY DEFINER SET search_path=pg_catalog,investment,pg_temp AS $$
DECLARE v_tid uuid; v_pid uuid; v_sid text; v_iat bigint;
BEGIN
 BEGIN
   v_tid:=nullif(current_setting('app.tenant_id',true),'')::uuid;
   v_pid:=nullif(current_setting('app.principal_id',true),'')::uuid;
   v_sid:=nullif(current_setting('app.session_id',true),'');
   v_iat:=nullif(current_setting('app.token_iat',true),'')::bigint;
 EXCEPTION WHEN invalid_text_representation OR numeric_value_out_of_range THEN RETURN;
 END;
 RETURN QUERY SELECT m.tenant_id,m.principal_id,m.role
 FROM investment.membership m JOIN investment.principal p ON p.id=m.principal_id
 JOIN investment.tenant t ON t.id=m.tenant_id JOIN investment.identity_session s ON s.principal_id=p.id
 WHERE m.tenant_id=v_tid AND m.principal_id=v_pid AND s.session_id=v_sid
 AND p.status='active' AND m.status='active' AND t.status='active' AND s.status='active'
 AND s.expires_at>statement_timestamp() AND v_iat>greatest(p.revoked_before,s.revoked_before,0)
 AND v_iat>=floor(extract(epoch FROM s.created_at))::bigint
 AND v_iat<=floor(extract(epoch FROM statement_timestamp()))::bigint+30;
END $$;
-- Tenant and owner scoping are separate. An organization owner cannot read another
-- member's profile, consent, decisions, portfolio, or audit. No organization-wide read grant.
DO $$ DECLARE t text; owner_column text; BEGIN
 FOREACH t IN ARRAY ARRAY['profile_version','consent_event','decision_snapshot','audit_event','portfolio_account','ledger_event'] LOOP
  owner_column:= CASE WHEN t IN ('portfolio_account','ledger_event') THEN 'owner_id' ELSE 'principal_id' END;
  EXECUTE format('ALTER TABLE investment.%I ENABLE ROW LEVEL SECURITY',t);
  EXECUTE format('ALTER TABLE investment.%I FORCE ROW LEVEL SECURITY',t);
  EXECUTE format('CREATE POLICY own_read ON investment.%I FOR SELECT TO investment_api,investment_owner USING ((tenant_id,%I) IN (SELECT c.tenant_id,c.principal_id FROM investment.request_context() c))',t,owner_column);
  EXECUTE format('CREATE POLICY own_insert ON investment.%I FOR INSERT TO investment_owner WITH CHECK ((tenant_id,%I) IN (SELECT c.tenant_id,c.principal_id FROM investment.request_context() c WHERE c.membership_role IN (''owner'',''member'')))',t,owner_column);
 END LOOP;
END $$;
-- Fail even on accidental privileged rewrites, not a substitute for offsite WORM or role segregation.
CREATE FUNCTION reject_immutable() RETURNS trigger LANGUAGE plpgsql SET search_path=pg_catalog AS $$
BEGIN RAISE EXCEPTION 'immutable data: use reviewed correction/lifecycle procedure' USING ERRCODE='55000'; END $$;
DO $$ DECLARE t text; BEGIN
 FOREACH t IN ARRAY ARRAY['profile_version','consent_event','decision_snapshot','audit_event','ledger_event'] LOOP
  EXECUTE format('CREATE TRIGGER immutable_row BEFORE UPDATE OR DELETE ON investment.%I FOR EACH ROW EXECUTE FUNCTION investment.reject_immutable()',t);
  EXECUTE format('CREATE TRIGGER immutable_truncate BEFORE TRUNCATE ON investment.%I FOR EACH STATEMENT EXECUTE FUNCTION investment.reject_immutable()',t);
 END LOOP;
END $$;
CREATE FUNCTION valid_profile_v1(p jsonb) RETURNS boolean LANGUAGE plpgsql IMMUTABLE SET search_path=pg_catalog AS $$
BEGIN
 IF p IS NULL OR jsonb_typeof(p)<>'object' THEN RETURN false; END IF;
 IF (SELECT count(*) FROM jsonb_object_keys(p)) <> 13 OR NOT p ?& ARRAY['goal','horizon','liquidity','experience','risk','market','unit','language','timezone','notification','quietHours','researchConsent','activityConsent'] THEN RETURN false; END IF;
 RETURN coalesce(
 p->>'goal' IN ('preserve','growth','income','learn','unspecified')
 AND p->>'horizon' IN ('lt1','1to3','gt3','unspecified')
 AND p->>'liquidity' IN ('low','mid','high','unspecified')
 AND p->>'experience' IN ('beginner','intermediate','advanced','unspecified')
 AND p->>'risk' IN ('low','mid','high','unspecified')
 AND p->>'market' IN ('mixed','funds','equity','gold','fixed','unspecified')
 AND p->>'unit' IN ('IRR','TOMAN') AND p->>'language' IN ('fa','en')
 AND p->>'timezone' IN ('Asia/Tehran','UTC') AND p->>'notification' IN ('internal','none')
 AND p->>'quietHours' IN ('none','22-07','20-08')
 AND jsonb_typeof(p->'researchConsent')='boolean' AND jsonb_typeof(p->'activityConsent')='boolean',false);
END $$;
ALTER TABLE profile_version ADD CONSTRAINT valid_profile_values CHECK(valid_profile_v1(payload));
-- Exact idempotency, compare-and-set, audit + consent within the same transaction.
CREATE FUNCTION append_profile(p_expected_version bigint,p_request_id uuid,p_schema_version integer,p_payload jsonb,p_correlation_id uuid)
RETURNS investment.profile_version
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,investment,pg_temp AS $$
DECLARE c record; oldrow investment.profile_version%ROWTYPE; saved investment.profile_version%ROWTYPE; last_version bigint; key text;
BEGIN
 SELECT * INTO c FROM investment.request_context();
 IF NOT FOUND OR c.membership_role NOT IN ('owner','member') THEN RAISE EXCEPTION 'denied' USING ERRCODE='42501'; END IF;
 IF p_expected_version IS NULL OR p_expected_version<0 OR p_request_id IS NULL OR p_correlation_id IS NULL OR p_schema_version IS DISTINCT FROM 1 OR NOT investment.valid_profile_v1(p_payload) THEN
  RAISE EXCEPTION 'invalid profile request' USING ERRCODE='22023';
 END IF;
 PERFORM pg_advisory_xact_lock(hashtextextended(c.tenant_id::text||':'||c.principal_id::text,0));
 SELECT * INTO saved FROM investment.profile_version v WHERE v.tenant_id=c.tenant_id AND v.principal_id=c.principal_id AND v.request_id=p_request_id;
 IF FOUND THEN
  IF saved.payload IS DISTINCT FROM p_payload OR saved.schema_version IS DISTINCT FROM p_schema_version OR saved.version<>p_expected_version+1 THEN RAISE EXCEPTION 'idempotency mismatch' USING ERRCODE='22023'; END IF;
  RETURN saved;
 END IF;
 SELECT * INTO oldrow FROM investment.profile_version v WHERE v.tenant_id=c.tenant_id AND v.principal_id=c.principal_id ORDER BY version DESC LIMIT 1;
 last_version:=coalesce(oldrow.version,0);
 IF last_version<>p_expected_version THEN RAISE EXCEPTION 'profile version conflict' USING ERRCODE='40001'; END IF;
 INSERT INTO investment.profile_version(tenant_id,principal_id,version,schema_version,payload,request_id)
 VALUES(c.tenant_id,c.principal_id,last_version+1,p_schema_version,p_payload,p_request_id) RETURNING * INTO saved;
 INSERT INTO investment.audit_event(tenant_id,principal_id,action,target_type,target_ref,outcome,correlation_id)
 VALUES(c.tenant_id,c.principal_id,'profile.created','profile',p_request_id,'success',p_correlation_id);
 FOREACH key IN ARRAY ARRAY['researchConsent','activityConsent'] LOOP
  IF last_version=0 OR oldrow.payload->key IS DISTINCT FROM p_payload->key THEN
   INSERT INTO investment.consent_event(tenant_id,principal_id,id,profile_version,purpose,granted,notice_version)
   VALUES(c.tenant_id,c.principal_id,gen_random_uuid(),saved.version,CASE key WHEN 'researchConsent' THEN 'research' ELSE 'activity' END,(p_payload->>key)::boolean,'profile-v1-candidate');
   INSERT INTO investment.audit_event(tenant_id,principal_id,action,target_type,target_ref,outcome,correlation_id)
   VALUES(c.tenant_id,c.principal_id,'consent.recorded','consent',p_request_id,'success',p_correlation_id);
  END IF;
 END LOOP;
 RETURN saved;
END $$;
CREATE FUNCTION append_decision(p_decision_id uuid,p_profile_version bigint,p_source_version text,p_evidence jsonb,p_correlation_id uuid)
RETURNS investment.decision_snapshot
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,investment,pg_temp AS $$
DECLARE c record; saved investment.decision_snapshot%ROWTYPE;
BEGIN
 SELECT * INTO c FROM investment.request_context();
 IF NOT FOUND OR c.membership_role NOT IN ('owner','member') THEN RAISE EXCEPTION 'denied' USING ERRCODE='42501'; END IF;
 -- No free-form notes in this initial slice; only bounded, validated reference fields.
 IF p_decision_id IS NULL OR p_correlation_id IS NULL OR p_profile_version IS NULL OR p_profile_version<1
 OR p_source_version IS NULL OR p_source_version !~ '^[A-Za-z0-9._:-]{1,80}$'
 OR p_evidence IS NULL OR jsonb_typeof(p_evidence)<>'object'
 OR (SELECT count(*) FROM jsonb_object_keys(p_evidence)) <> 2
 OR NOT p_evidence ?& ARRAY['choice','exposureBp']
 OR NOT coalesce(p_evidence->>'choice' IN ('record','watch','skip') AND jsonb_typeof(p_evidence->'exposureBp')='number',false)
 THEN RAISE EXCEPTION 'invalid decision' USING ERRCODE='22023'; END IF;
 IF (p_evidence->>'exposureBp')::numeric NOT BETWEEN 0 AND 10000 OR trunc((p_evidence->>'exposureBp')::numeric)<>(p_evidence->>'exposureBp')::numeric THEN
 RAISE EXCEPTION 'invalid exposure' USING ERRCODE='22023'; END IF;
 PERFORM pg_advisory_xact_lock(hashtextextended(c.tenant_id::text||':'||c.principal_id::text,0));
 SELECT * INTO saved FROM investment.decision_snapshot d WHERE d.tenant_id=c.tenant_id AND d.principal_id=c.principal_id AND d.id=p_decision_id;
 IF FOUND THEN
  IF saved.profile_version IS DISTINCT FROM p_profile_version OR saved.source_version IS DISTINCT FROM p_source_version OR saved.evidence IS DISTINCT FROM p_evidence THEN RAISE EXCEPTION 'idempotency mismatch' USING ERRCODE='22023'; END IF;
  RETURN saved;
 END IF;
 INSERT INTO investment.decision_snapshot(tenant_id,principal_id,id,profile_version,source_version,evidence)
 VALUES(c.tenant_id,c.principal_id,p_decision_id,p_profile_version,p_source_version,p_evidence) RETURNING * INTO saved;
 INSERT INTO investment.audit_event(tenant_id,principal_id,action,target_type,target_ref,outcome,correlation_id)
 VALUES(c.tenant_id,c.principal_id,'decision.created','decision',p_decision_id,'success',p_correlation_id);
 RETURN saved;
END $$;

REVOKE ALL ON ALL TABLES IN SCHEMA investment FROM PUBLIC;
REVOKE EXECUTE ON ALL FUNCTIONS IN SCHEMA investment FROM PUBLIC;
GRANT USAGE ON SCHEMA investment TO investment_auth,investment_api;
GRANT EXECUTE ON FUNCTION resolve_identity(text,text,uuid,text,bigint) TO investment_auth;
GRANT EXECUTE ON FUNCTION request_context(),append_profile(bigint,uuid,integer,jsonb,uuid),append_decision(uuid,bigint,text,jsonb,uuid) TO investment_api;
GRANT SELECT ON profile_version,consent_event,decision_snapshot,portfolio_account,ledger_event,audit_event TO investment_api;
RESET ROLE;
COMMIT;
