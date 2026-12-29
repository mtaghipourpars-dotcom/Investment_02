-- Synthetic QA ONLY, not production provisioning. Requires migration, trusted admin.
\set ON_ERROR_STOP on
BEGIN;
SET LOCAL ROLE investment_owner;
INSERT INTO investment.tenant(id,kind) VALUES
 ('10000000-0000-4000-8000-000000000001','individual'),
 ('10000000-0000-4000-8000-000000000002','organization');
INSERT INTO investment.principal(id,issuer,subject) VALUES
 ('20000000-0000-4000-8000-000000000001','https://issuer.example.invalid','alice'),
 ('20000000-0000-4000-8000-000000000002','https://issuer.example.invalid','bob'),
 ('20000000-0000-4000-8000-000000000003','https://issuer.example.invalid','viewer');
INSERT INTO investment.membership(tenant_id,principal_id,role) VALUES
 ('10000000-0000-4000-8000-000000000001','20000000-0000-4000-8000-000000000001','owner'),
 ('10000000-0000-4000-8000-000000000002','20000000-0000-4000-8000-000000000001','owner'),
 ('10000000-0000-4000-8000-000000000002','20000000-0000-4000-8000-000000000002','member'),
 ('10000000-0000-4000-8000-000000000002','20000000-0000-4000-8000-000000000003','viewer');
INSERT INTO investment.identity_session(principal_id,session_id,created_at,expires_at) VALUES
 ('20000000-0000-4000-8000-000000000001','synthetic-alice',statement_timestamp()-interval '5 minutes',statement_timestamp()+interval '1 day'),
 ('20000000-0000-4000-8000-000000000002','synthetic-bob',statement_timestamp()-interval '5 minutes',statement_timestamp()+interval '1 day'),
 ('20000000-0000-4000-8000-000000000003','synthetic-viewer',statement_timestamp()-interval '5 minutes',statement_timestamp()+interval '1 day');
COMMIT;
