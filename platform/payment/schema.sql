-- LOCAL REFERENCE ONLY. No actual provider, card data or custody.
CREATE TABLE payment_order(
 id TEXT PRIMARY KEY, tenant_id TEXT NOT NULL, principal_id TEXT NOT NULL,
 request_id TEXT NOT NULL, sku TEXT NOT NULL CHECK(sku IN('plus','pro','report')),
 cycle TEXT NOT NULL CHECK((sku IN('plus','pro') AND cycle IN('month','year')) OR (sku='report' AND cycle='once')),
 offer_version TEXT NOT NULL, amount_irr INTEGER NOT NULL CHECK(amount_irr>0 AND amount_irr%10=0),
 authority TEXT UNIQUE, receipt_ref TEXT UNIQUE,
 status TEXT NOT NULL CHECK(status IN('created','requesting','awaiting','review','verified')),
 created_at INTEGER NOT NULL, updated_at INTEGER NOT NULL,
 CHECK(created_at<=updated_at), CHECK(status NOT IN('awaiting','verified') OR authority IS NOT NULL),
 CHECK((status='verified')=(receipt_ref IS NOT NULL)),
 UNIQUE(tenant_id,principal_id,request_id), UNIQUE(tenant_id,principal_id,id)
) STRICT;
CREATE TABLE payment_event(
 seq INTEGER PRIMARY KEY, order_id TEXT NOT NULL REFERENCES payment_order(id),
 event TEXT NOT NULL CHECK(event IN('order.created','gateway.requesting','gateway.awaiting','gateway.review','payment.verified')),
 at INTEGER NOT NULL, UNIQUE(order_id,event)
) STRICT;
CREATE TABLE service_grant(
 order_id TEXT PRIMARY KEY, tenant_id TEXT NOT NULL, principal_id TEXT NOT NULL,
 sku TEXT NOT NULL, starts_at INTEGER NOT NULL, expires_at INTEGER,
 FOREIGN KEY(tenant_id,principal_id,order_id) REFERENCES payment_order(tenant_id,principal_id,id),
 CHECK((sku='report' AND expires_at IS NULL) OR (sku IN('plus','pro') AND expires_at>starts_at))
) STRICT;
CREATE INDEX grant_owner ON service_grant(tenant_id,principal_id,sku,expires_at);
CREATE INDEX order_owner ON payment_order(tenant_id,principal_id,created_at,id);
CREATE TRIGGER order_immutable BEFORE UPDATE OF id,tenant_id,principal_id,request_id,sku,cycle,offer_version,amount_irr,created_at ON payment_order BEGIN SELECT RAISE(ABORT,'immutable order facts'); END;
CREATE TRIGGER order_transition BEFORE UPDATE ON payment_order WHEN NOT (
 (OLD.status='created' AND NEW.status='requesting' AND NEW.authority IS NULL) OR
 (OLD.status='requesting' AND NEW.status='awaiting' AND NEW.authority IS NOT NULL) OR
 (OLD.status='requesting' AND NEW.status='review' AND NEW.authority IS NULL) OR
 (OLD.status='awaiting' AND NEW.status='verified' AND NEW.authority=OLD.authority AND NEW.receipt_ref IS NOT NULL)
) BEGIN SELECT RAISE(ABORT,'invalid payment transition'); END;
CREATE TRIGGER order_no_delete BEFORE DELETE ON payment_order BEGIN SELECT RAISE(ABORT,'immutable order facts'); END;
CREATE TRIGGER event_no_update BEFORE UPDATE ON payment_event BEGIN SELECT RAISE(ABORT,'immutable event'); END;
CREATE TRIGGER event_no_delete BEFORE DELETE ON payment_event BEGIN SELECT RAISE(ABORT,'immutable event'); END;
CREATE TRIGGER grant_no_update BEFORE UPDATE ON service_grant BEGIN SELECT RAISE(ABORT,'immutable grant'); END;
CREATE TRIGGER grant_no_delete BEFORE DELETE ON service_grant BEGIN SELECT RAISE(ABORT,'immutable grant'); END;
CREATE TRIGGER grant_verified_only BEFORE INSERT ON service_grant WHEN NOT EXISTS(
 SELECT 1 FROM payment_order o WHERE o.id=NEW.order_id AND o.tenant_id=NEW.tenant_id AND o.principal_id=NEW.principal_id AND o.sku=NEW.sku AND o.status='verified'
) BEGIN SELECT RAISE(ABORT,'verified order required'); END;
