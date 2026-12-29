-- V1 LOCAL SYNTHETIC reference schema (SQLite), deliberately not production PostgreSQL.
-- Scope is always tenant_id + principal_id. No real money, credentials, PAN or customer data.
CREATE TABLE tenant(
 id TEXT PRIMARY KEY, kind TEXT NOT NULL CHECK(kind IN('individual','organization')),
 status TEXT NOT NULL DEFAULT 'active' CHECK(status IN('active','suspended','closed'))
) STRICT;
CREATE TABLE principal(
 id TEXT PRIMARY KEY, issuer TEXT NOT NULL CHECK(length(issuer) BETWEEN 1 AND 2048),
 subject TEXT NOT NULL CHECK(length(subject) BETWEEN 1 AND 255),
 status TEXT NOT NULL DEFAULT 'active' CHECK(status IN('active','suspended','closed')),
 revoked_before INTEGER NOT NULL DEFAULT 0 CHECK(revoked_before>=0), UNIQUE(issuer,subject)
) STRICT;
CREATE TABLE membership(
 tenant_id TEXT NOT NULL REFERENCES tenant(id), principal_id TEXT NOT NULL REFERENCES principal(id),
 role TEXT NOT NULL CHECK(role IN('owner','member','viewer')),
 status TEXT NOT NULL DEFAULT 'active' CHECK(status IN('active','suspended','closed')),
 PRIMARY KEY(tenant_id,principal_id)
) STRICT;
CREATE TABLE identity_session(
 tenant_id TEXT NOT NULL, principal_id TEXT NOT NULL, session_id TEXT NOT NULL UNIQUE,
 issued_at INTEGER NOT NULL CHECK(issued_at>0), expires_at INTEGER NOT NULL CHECK(expires_at>issued_at),
 status TEXT NOT NULL DEFAULT 'active' CHECK(status IN('active','revoked')),
 revoked_before INTEGER NOT NULL DEFAULT 0 CHECK(revoked_before>=0),
 PRIMARY KEY(tenant_id,principal_id,session_id), FOREIGN KEY(tenant_id,principal_id) REFERENCES membership,
 CHECK(length(session_id) BETWEEN 1 AND 255)
) STRICT;
CREATE INDEX session_expiry ON identity_session(expires_at);
CREATE TABLE profile_version(
 tenant_id TEXT NOT NULL, principal_id TEXT NOT NULL, version INTEGER NOT NULL CHECK(version>0),
 request_id TEXT NOT NULL, payload TEXT NOT NULL CHECK(json_valid(payload) AND json_type(payload)='object' AND length(payload)<=4096),
 schema_version INTEGER NOT NULL CHECK(schema_version=1),
 created_at TEXT NOT NULL,
 PRIMARY KEY(tenant_id,principal_id,version), UNIQUE(tenant_id,principal_id,request_id),
 FOREIGN KEY(tenant_id,principal_id) REFERENCES membership
) STRICT;
CREATE TABLE consent_event(
 tenant_id TEXT NOT NULL, principal_id TEXT NOT NULL, seq INTEGER NOT NULL CHECK(seq>0),
 profile_version INTEGER NOT NULL, purpose TEXT NOT NULL CHECK(purpose IN('research','activity')),
 granted INTEGER NOT NULL CHECK(granted IN(0,1)), notice_version TEXT NOT NULL CHECK(notice_version='profile-v1-local-candidate'),
 created_at TEXT NOT NULL,
 PRIMARY KEY(tenant_id,principal_id,seq), UNIQUE(tenant_id,principal_id,profile_version,purpose),
 FOREIGN KEY(tenant_id,principal_id,profile_version) REFERENCES profile_version
) STRICT;
CREATE TABLE decision_snapshot(
 tenant_id TEXT NOT NULL, principal_id TEXT NOT NULL, seq INTEGER NOT NULL CHECK(seq>0), id TEXT NOT NULL,
 profile_version INTEGER NOT NULL, choice TEXT NOT NULL CHECK(choice IN('review','no-action')),
 source_version TEXT NOT NULL CHECK(source_version IN('initial','corrected')),
 exposure_bp INTEGER NOT NULL CHECK((source_version='initial' AND exposure_bp=1800) OR (source_version='corrected' AND exposure_bp=1650)),
 created_at TEXT NOT NULL,
 PRIMARY KEY(tenant_id,principal_id,seq), UNIQUE(tenant_id,principal_id,id),
 FOREIGN KEY(tenant_id,principal_id,profile_version) REFERENCES profile_version
) STRICT;
CREATE TABLE audit_event(
 tenant_id TEXT NOT NULL, principal_id TEXT NOT NULL, seq INTEGER NOT NULL CHECK(seq>0), id TEXT NOT NULL,
 action TEXT NOT NULL CHECK(action IN('profile.version.create','consent.recorded','decision.create','view','payment.order.create','payment.verify')),
 outcome TEXT NOT NULL CHECK(outcome IN('ok','pending','verified','review','failed')),
 target TEXT NOT NULL CHECK(length(target) BETWEEN 1 AND 128),
 ts TEXT NOT NULL, correlation TEXT NOT NULL,
 PRIMARY KEY(tenant_id,principal_id,seq), UNIQUE(tenant_id,principal_id,id),
 FOREIGN KEY(tenant_id,principal_id) REFERENCES membership
) STRICT;
CREATE TABLE mock_order(
 tenant_id TEXT NOT NULL, principal_id TEXT NOT NULL, seq INTEGER NOT NULL CHECK(seq>0), id TEXT NOT NULL UNIQUE, request_id TEXT NOT NULL,
 sku TEXT NOT NULL CHECK(sku IN('plus','pro','report')), cycle TEXT NOT NULL CHECK(cycle IN('month','year','once')),
 offer_version TEXT NOT NULL CHECK(offer_version='IR-2026-12-28-candidate-01'),
 amount_irr INTEGER NOT NULL CHECK(amount_irr>0), provider TEXT NOT NULL CHECK(provider='MOCK_ONLY'),
 authority TEXT NOT NULL UNIQUE, status TEXT NOT NULL CHECK(status IN('pending','verified','review','failed')),
 receipt_ref TEXT UNIQUE, created_at TEXT NOT NULL, updated_at TEXT NOT NULL,
 PRIMARY KEY(tenant_id,principal_id,seq), UNIQUE(tenant_id,principal_id,id), UNIQUE(tenant_id,principal_id,request_id),
 FOREIGN KEY(tenant_id,principal_id) REFERENCES membership,
 CHECK((status='verified' AND receipt_ref IS NOT NULL) OR (status<>'verified' AND receipt_ref IS NULL)),
 CHECK((sku='plus' AND cycle='month' AND amount_irr=3900000) OR (sku='plus' AND cycle='year' AND amount_irr=39000000)
 OR (sku='pro' AND cycle='month' AND amount_irr=8900000) OR (sku='pro' AND cycle='year' AND amount_irr=89000000)
 OR (sku='report' AND cycle='once' AND amount_irr=1490000))
) STRICT;
CREATE TABLE billing_event(
 tenant_id TEXT NOT NULL, principal_id TEXT NOT NULL, seq INTEGER NOT NULL CHECK(seq>0),
 order_id TEXT NOT NULL, event_type TEXT NOT NULL CHECK(event_type IN('created','verified','review','failed')),
 created_at TEXT NOT NULL, PRIMARY KEY(tenant_id,principal_id,seq), UNIQUE(tenant_id,principal_id,order_id,event_type),
 FOREIGN KEY(tenant_id,principal_id,order_id) REFERENCES mock_order(tenant_id,principal_id,id)
) STRICT;
CREATE TRIGGER order_transition BEFORE UPDATE ON mock_order BEGIN
 SELECT CASE WHEN OLD.status<>'pending' OR NEW.status NOT IN('verified','review','failed')
 OR NEW.tenant_id IS NOT OLD.tenant_id OR NEW.principal_id IS NOT OLD.principal_id OR NEW.seq IS NOT OLD.seq
 OR NEW.id IS NOT OLD.id OR NEW.request_id IS NOT OLD.request_id OR NEW.sku IS NOT OLD.sku OR NEW.cycle IS NOT OLD.cycle
 OR NEW.offer_version IS NOT OLD.offer_version OR NEW.amount_irr IS NOT OLD.amount_irr OR NEW.provider IS NOT OLD.provider
 OR NEW.authority IS NOT OLD.authority OR NEW.created_at IS NOT OLD.created_at
 THEN RAISE(ABORT,'invalid order transition') END;
END;
CREATE TRIGGER order_delete BEFORE DELETE ON mock_order BEGIN SELECT RAISE(ABORT,'immutable order'); END;
CREATE TRIGGER profile_version_update BEFORE UPDATE ON profile_version BEGIN SELECT RAISE(ABORT,'immutable profile_version'); END;
CREATE TRIGGER profile_version_delete BEFORE DELETE ON profile_version BEGIN SELECT RAISE(ABORT,'immutable profile_version'); END;
CREATE TRIGGER consent_event_update BEFORE UPDATE ON consent_event BEGIN SELECT RAISE(ABORT,'immutable consent_event'); END;
CREATE TRIGGER consent_event_delete BEFORE DELETE ON consent_event BEGIN SELECT RAISE(ABORT,'immutable consent_event'); END;
CREATE TRIGGER decision_snapshot_update BEFORE UPDATE ON decision_snapshot BEGIN SELECT RAISE(ABORT,'immutable decision_snapshot'); END;
CREATE TRIGGER decision_snapshot_delete BEFORE DELETE ON decision_snapshot BEGIN SELECT RAISE(ABORT,'immutable decision_snapshot'); END;
CREATE TRIGGER audit_event_update BEFORE UPDATE ON audit_event BEGIN SELECT RAISE(ABORT,'immutable audit_event'); END;
CREATE TRIGGER audit_event_delete BEFORE DELETE ON audit_event BEGIN SELECT RAISE(ABORT,'immutable audit_event'); END;
CREATE TRIGGER billing_event_update BEFORE UPDATE ON billing_event BEGIN SELECT RAISE(ABORT,'immutable billing_event'); END;
CREATE TRIGGER billing_event_delete BEFORE DELETE ON billing_event BEGIN SELECT RAISE(ABORT,'immutable billing_event'); END;
