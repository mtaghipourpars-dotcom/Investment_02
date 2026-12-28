CREATE TABLE IF NOT EXISTS ops_user (
  user_key TEXT PRIMARY KEY NOT NULL, created_at TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'active' CHECK(status IN ('active','closed'))
);
--> statement-breakpoint
CREATE TABLE IF NOT EXISTS ops_profile_version (
  user_key TEXT NOT NULL REFERENCES ops_user(user_key),
  version INTEGER NOT NULL CHECK(version>0), payload TEXT NOT NULL CHECK(json_valid(payload)),
  created_at TEXT NOT NULL, request_id TEXT NOT NULL,
  PRIMARY KEY(user_key,version), UNIQUE(user_key,request_id)
);
--> statement-breakpoint
CREATE TABLE IF NOT EXISTS ops_decision (
  user_key TEXT NOT NULL REFERENCES ops_user(user_key), id TEXT NOT NULL,
  profile_version INTEGER NOT NULL, choice TEXT NOT NULL CHECK(choice IN ('review','no-action')),
  source_version TEXT NOT NULL CHECK(source_version IN ('initial','corrected')),
  exposure_bp INTEGER NOT NULL, created_at TEXT NOT NULL,
  PRIMARY KEY(user_key,id), FOREIGN KEY(user_key,profile_version) REFERENCES ops_profile_version(user_key,version)
);
--> statement-breakpoint
CREATE TABLE IF NOT EXISTS ops_order (
  user_key TEXT NOT NULL REFERENCES ops_user(user_key), id TEXT NOT NULL,
  request_id TEXT NOT NULL, sku TEXT NOT NULL CHECK(sku IN ('plus','pro','report')),
  cycle TEXT NOT NULL CHECK(cycle IN ('month','year','once')),
  offer_version TEXT NOT NULL, amount_irr INTEGER NOT NULL CHECK(amount_irr>0),
  provider TEXT NOT NULL CHECK(provider='MOCK_ONLY'), authority TEXT NOT NULL UNIQUE,
  status TEXT NOT NULL CHECK(status IN ('pending','verified','failed','review')),
  receipt_ref TEXT UNIQUE, created_at TEXT NOT NULL, updated_at TEXT NOT NULL,
  PRIMARY KEY(user_key,id), UNIQUE(user_key,request_id)
);
--> statement-breakpoint
CREATE TABLE IF NOT EXISTS ops_audit (
  user_key TEXT NOT NULL, id TEXT NOT NULL, action TEXT NOT NULL, outcome TEXT NOT NULL,
  target TEXT NOT NULL, ts TEXT NOT NULL, correlation TEXT NOT NULL,
  PRIMARY KEY(user_key,id)
);
--> statement-breakpoint
CREATE INDEX IF NOT EXISTS ops_audit_user_time ON ops_audit(user_key,ts DESC,id DESC);
--> statement-breakpoint
CREATE INDEX IF NOT EXISTS ops_orders_user_time ON ops_order(user_key,created_at DESC,id DESC);
--> statement-breakpoint
CREATE INDEX IF NOT EXISTS ops_decisions_user_time ON ops_decision(user_key,created_at DESC,id DESC);
--> statement-breakpoint
CREATE TABLE IF NOT EXISTS ops_rate (user_key TEXT PRIMARY KEY, minute INTEGER NOT NULL, n INTEGER NOT NULL CHECK(n>0));
--> statement-breakpoint
CREATE TRIGGER IF NOT EXISTS ops_profile_no_update BEFORE UPDATE ON ops_profile_version BEGIN SELECT RAISE(ABORT,'immutable profile version'); END;
--> statement-breakpoint
CREATE TRIGGER IF NOT EXISTS ops_profile_no_delete BEFORE DELETE ON ops_profile_version BEGIN SELECT RAISE(ABORT,'immutable profile version'); END;
--> statement-breakpoint
CREATE TRIGGER IF NOT EXISTS ops_decision_no_update BEFORE UPDATE ON ops_decision BEGIN SELECT RAISE(ABORT,'immutable decision'); END;
--> statement-breakpoint
CREATE TRIGGER IF NOT EXISTS ops_decision_no_delete BEFORE DELETE ON ops_decision BEGIN SELECT RAISE(ABORT,'immutable decision'); END;
--> statement-breakpoint
CREATE TRIGGER IF NOT EXISTS ops_audit_no_update BEFORE UPDATE ON ops_audit BEGIN SELECT RAISE(ABORT,'append-only audit'); END;
--> statement-breakpoint
CREATE TRIGGER IF NOT EXISTS ops_audit_no_delete BEFORE DELETE ON ops_audit BEGIN SELECT RAISE(ABORT,'append-only audit'); END;
