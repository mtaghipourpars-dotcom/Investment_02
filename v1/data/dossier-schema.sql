-- Local synthetic investment plan history. Each version is immutable and bound to the identity.
CREATE TABLE investment_plan_version(
 tenant_id TEXT NOT NULL,principal_id TEXT NOT NULL,version INTEGER NOT NULL CHECK(version>0),
 request_id TEXT NOT NULL,profile_version INTEGER NOT NULL CHECK(profile_version>=0),
 payload TEXT NOT NULL CHECK(json_valid(payload) AND json_type(payload)='object' AND length(payload)<=2048),
 created_at TEXT NOT NULL,correlation TEXT NOT NULL,
 PRIMARY KEY(tenant_id,principal_id,version),UNIQUE(tenant_id,principal_id,request_id),
 FOREIGN KEY(tenant_id,principal_id) REFERENCES membership
) STRICT;
CREATE TRIGGER investment_plan_update BEFORE UPDATE ON investment_plan_version BEGIN SELECT RAISE(ABORT,'immutable investment plan'); END;
CREATE TRIGGER investment_plan_delete BEFORE DELETE ON investment_plan_version BEGIN SELECT RAISE(ABORT,'immutable investment plan'); END;
-- Immutable login/revocation changes; older rows are labelled reconstructed from stored state.
CREATE TABLE identity_lifecycle_event(
 seq INTEGER NOT NULL CHECK(seq>0),tenant_id TEXT NOT NULL,principal_id TEXT NOT NULL,session_id TEXT NOT NULL,
 event_type TEXT NOT NULL CHECK(event_type IN('created','revoked')),
 occurred_epoch INTEGER NOT NULL CHECK(occurred_epoch>0),expires_epoch INTEGER NOT NULL,
 origin TEXT NOT NULL CHECK(origin IN('captured','reconstructed')),
 PRIMARY KEY(tenant_id,principal_id,seq),UNIQUE(session_id,event_type),FOREIGN KEY(tenant_id,principal_id) REFERENCES membership
) STRICT;
CREATE INDEX identity_lifecycle_scope ON identity_lifecycle_event(tenant_id,principal_id,seq);
INSERT INTO identity_lifecycle_event(seq,tenant_id,principal_id,session_id,event_type,occurred_epoch,expires_epoch,origin)
 SELECT row_number() OVER(PARTITION BY tenant_id,principal_id ORDER BY occurred_epoch,event_type,session_id),tenant_id,principal_id,session_id,event_type,occurred_epoch,expires_epoch,'reconstructed'
 FROM (SELECT tenant_id,principal_id,session_id,'created' event_type,issued_at occurred_epoch,expires_at expires_epoch FROM identity_session
 UNION ALL SELECT tenant_id,principal_id,session_id,'revoked',revoked_before,expires_at FROM identity_session WHERE status='revoked' AND revoked_before>0);
CREATE TRIGGER identity_lifecycle_created AFTER INSERT ON identity_session BEGIN
 INSERT INTO identity_lifecycle_event(seq,tenant_id,principal_id,session_id,event_type,occurred_epoch,expires_epoch,origin)
 VALUES((SELECT coalesce(max(seq),0)+1 FROM identity_lifecycle_event WHERE tenant_id=NEW.tenant_id AND principal_id=NEW.principal_id),NEW.tenant_id,NEW.principal_id,NEW.session_id,'created',NEW.issued_at,NEW.expires_at,'captured');
END;
CREATE TRIGGER identity_lifecycle_revoked AFTER UPDATE OF status ON identity_session WHEN OLD.status='active' AND NEW.status='revoked' BEGIN
 INSERT INTO identity_lifecycle_event(seq,tenant_id,principal_id,session_id,event_type,occurred_epoch,expires_epoch,origin)
 VALUES((SELECT coalesce(max(seq),0)+1 FROM identity_lifecycle_event WHERE tenant_id=NEW.tenant_id AND principal_id=NEW.principal_id),NEW.tenant_id,NEW.principal_id,NEW.session_id,'revoked',NEW.revoked_before,NEW.expires_at,'captured');
END;
CREATE TRIGGER identity_lifecycle_update BEFORE UPDATE ON identity_lifecycle_event BEGIN SELECT RAISE(ABORT,'immutable identity lifecycle');END;
CREATE TRIGGER identity_lifecycle_delete BEFORE DELETE ON identity_lifecycle_event BEGIN SELECT RAISE(ABORT,'immutable identity lifecycle');END;
