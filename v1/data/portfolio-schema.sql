-- Local synthetic portfolio migration v2. Each row is an immutable event/audit fact.
CREATE TABLE portfolio_event(
 tenant_id TEXT NOT NULL, principal_id TEXT NOT NULL,
 seq INTEGER NOT NULL CHECK(seq BETWEEN 1 AND 500),
 request_id TEXT NOT NULL CHECK(length(request_id)=36),
 payload TEXT NOT NULL CHECK(json_valid(payload) AND json_type(payload)='object' AND length(payload)<=1024),
 created_at TEXT NOT NULL, correlation TEXT NOT NULL CHECK(length(correlation)=36),
 PRIMARY KEY(tenant_id,principal_id,seq),
 UNIQUE(tenant_id,principal_id,request_id),
 FOREIGN KEY(tenant_id,principal_id) REFERENCES membership
) STRICT;
CREATE TRIGGER portfolio_event_update BEFORE UPDATE ON portfolio_event BEGIN SELECT RAISE(ABORT,'immutable portfolio_event'); END;
CREATE TRIGGER portfolio_event_delete BEFORE DELETE ON portfolio_event BEGIN SELECT RAISE(ABORT,'immutable portfolio_event'); END;
