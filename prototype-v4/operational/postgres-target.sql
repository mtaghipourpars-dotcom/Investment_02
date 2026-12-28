-- Candidate PostgreSQL 16+ target. NOT executed. Run with migration owner, not app role.
-- Tenant means individual customer or organization; memberships separate from tenant-owned data.
CREATE SCHEMA IF NOT EXISTS investment;
SET search_path=investment,pg_catalog;
CREATE TABLE tenant(id uuid PRIMARY KEY, kind text NOT NULL CHECK(kind IN('individual','organization')), created_at timestamptz NOT NULL DEFAULT now());
CREATE TABLE principal(id uuid PRIMARY KEY, issuer text NOT NULL, subject text NOT NULL, status text NOT NULL CHECK(status IN('active','suspended','closed')), UNIQUE(issuer,subject));
CREATE TABLE membership(tenant_id uuid REFERENCES tenant, principal_id uuid REFERENCES principal, role text NOT NULL CHECK(role IN('owner','member','viewer')), PRIMARY KEY(tenant_id,principal_id));
CREATE TABLE profile_version(tenant_id uuid REFERENCES tenant, principal_id uuid, version bigint CHECK(version>0), payload jsonb NOT NULL CHECK(jsonb_typeof(payload)='object'), schema_version integer NOT NULL, created_at timestamptz NOT NULL DEFAULT now(), request_id uuid NOT NULL, PRIMARY KEY(tenant_id,principal_id,version), UNIQUE(tenant_id,principal_id,request_id), FOREIGN KEY(tenant_id,principal_id) REFERENCES membership);
CREATE TABLE consent_event(tenant_id uuid REFERENCES tenant, principal_id uuid, id uuid, purpose text NOT NULL, granted boolean NOT NULL, notice_version text NOT NULL, occurred_at timestamptz NOT NULL DEFAULT now(), PRIMARY KEY(tenant_id,id), FOREIGN KEY(tenant_id,principal_id) REFERENCES membership);
CREATE TABLE portfolio_account(tenant_id uuid REFERENCES tenant, id uuid, owner_id uuid, label text NOT NULL, PRIMARY KEY(tenant_id,id), FOREIGN KEY(tenant_id,owner_id) REFERENCES membership);
CREATE TABLE ledger_event(tenant_id uuid, id uuid, account_id uuid, instrument_id text, event_type text NOT NULL, quantity numeric(30,10), amount_irr bigint NOT NULL, occurred_at timestamptz NOT NULL, source_ref text NOT NULL, PRIMARY KEY(tenant_id,id), UNIQUE(tenant_id,account_id,source_ref), FOREIGN KEY(tenant_id,account_id) REFERENCES portfolio_account);
CREATE TABLE decision_snapshot(tenant_id uuid, id uuid, principal_id uuid, profile_version bigint, source_version text NOT NULL, evidence jsonb NOT NULL, created_at timestamptz DEFAULT now(), PRIMARY KEY(tenant_id,id), FOREIGN KEY(tenant_id,principal_id,profile_version) REFERENCES profile_version);
CREATE TABLE billing_order(tenant_id uuid REFERENCES tenant,id uuid,principal_id uuid,sku text NOT NULL,offer_version text NOT NULL,amount_irr bigint NOT NULL CHECK(amount_irr>0),status text NOT NULL CHECK(status IN('pending','verified','review','failed','refunded')),request_id uuid NOT NULL,provider text,authority text,receipt_ref text,created_at timestamptz DEFAULT now(),PRIMARY KEY(tenant_id,id),UNIQUE(tenant_id,request_id),UNIQUE(provider,authority),UNIQUE(provider,receipt_ref),FOREIGN KEY(tenant_id,principal_id) REFERENCES membership);
CREATE TABLE billing_event(tenant_id uuid,id uuid,order_id uuid,event_type text NOT NULL,provider_event_id text,payload_hash text,created_at timestamptz NOT NULL DEFAULT now(),PRIMARY KEY(tenant_id,id),UNIQUE(tenant_id,provider_event_id),FOREIGN KEY(tenant_id,order_id) REFERENCES billing_order);
CREATE TABLE entitlement(tenant_id uuid REFERENCES tenant, id uuid, order_id uuid NOT NULL, feature_key text NOT NULL, valid_from timestamptz NOT NULL, valid_until timestamptz NOT NULL CHECK(valid_until>valid_from), PRIMARY KEY(tenant_id,id), UNIQUE(tenant_id,order_id,feature_key), FOREIGN KEY(tenant_id,order_id) REFERENCES billing_order);
CREATE TABLE audit_event(tenant_id uuid REFERENCES tenant,id uuid,principal_id uuid,action text NOT NULL,target_type text NOT NULL,target_ref text,outcome text NOT NULL,correlation_id uuid NOT NULL,occurred_at timestamptz DEFAULT now(),PRIMARY KEY(tenant_id,id),FOREIGN KEY(tenant_id,principal_id) REFERENCES membership);
CREATE TABLE outbox(tenant_id uuid REFERENCES tenant,id uuid,kind text NOT NULL,payload jsonb NOT NULL,created_at timestamptz DEFAULT now(),processed_at timestamptz,PRIMARY KEY(tenant_id,id));
CREATE INDEX profile_latest ON profile_version(tenant_id,principal_id,version DESC);
CREATE INDEX ledger_lookup ON ledger_event(tenant_id,account_id,occurred_at DESC);
CREATE INDEX audit_lookup ON audit_event(tenant_id,occurred_at DESC);
CREATE INDEX billing_reconcile ON billing_order(status,created_at);
CREATE INDEX outbox_pending ON outbox(created_at) WHERE processed_at IS NULL;
-- For individual tenants only at first launch. Organization member restrictions need further ABAC policies.
DO $$ DECLARE t text; BEGIN
 FOREACH t IN ARRAY ARRAY['membership','profile_version','consent_event','portfolio_account','ledger_event','decision_snapshot','billing_order','billing_event','entitlement','audit_event','outbox'] LOOP
 EXECUTE format('ALTER TABLE %I ENABLE ROW LEVEL SECURITY',t);
 EXECUTE format('ALTER TABLE %I FORCE ROW LEVEL SECURITY',t);
 EXECUTE format('CREATE POLICY tenant_scope ON %I USING (tenant_id = nullif(current_setting(''app.tenant_id'',true),'''')::uuid) WITH CHECK (tenant_id = nullif(current_setting(''app.tenant_id'',true),'''')::uuid)',t);
 END LOOP;
END $$;
-- App role is non-owner, NOBYPASSRLS, no DDL. SET LOCAL app.tenant_id only after server-side membership verification,
-- within one transaction. Do not grant direct browser access. Separate restricted auth lookup/worker roles.
-- GRANT only INSERT/SELECT on audit, consent, profile versions, ledger and decision tables; no UPDATE/DELETE.
-- Retention deletion uses dedicated privileged reviewed lifecycle procedure, not app SQL.
-- Explicit production migration: roles/grants, RLS principal-level organization policies, partitions, backup restore,
-- billing transaction/outbox and idempotent reconciliation, validation, migration/rollback and security tests pending.
