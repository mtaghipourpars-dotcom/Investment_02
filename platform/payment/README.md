# Payment and subscription reference — recovery increment

**Status: executable synthetic reference, not a live payment provider or an accepted billing platform.** All values in this reference are the already documented candidate price hypotheses in [monetization-model.md](../../docs/monetization-model.md), not authorized price offers. The V1 application's existing mock order flow is separate; this module is exercised by local tests, not by the V1 browser checkout. No credentials, payment card fields, investment funds, automatic renewal debit, or actual PSP request.

## Implementation and trust boundary

| Component | Responsibility |
|---|---|
| `payment.mjs` | Server-selected offer version/price, integer rial/toman conversion, scoped durable order, single initiation claim, callback cross-check against a server-owned synthetic provider, immutable history, same-tier renewal and active entitlement decision, read-only reconciliation |
| `schema.sql` | SQLite STRICT schema, unique order/request/authority/receipt/grant keys, scoped foreign keys, permitted state transitions, immutable facts/events/grants and verified-only grant constraint |
| `http.mjs` | Loopback request handler using authenticated tenant context, bounded strict JSON, no-store responses, explicit routes and closed error responses |
| `payment.test.mjs` | Positive, negative, boundary, concurrency, restart and HTTP tests with locally signed fixture access tokens, synthetic provider and on-disk database |

States: `created -> requesting -> awaiting -> verified`; `requesting -> review` on uncertain provider initiation. Retry of the same request cannot initiate a second payment. A crash or uncertain provider outcome may leave `requesting` or `review`; neither grants access. Intervention/reconciliation must be implemented in a real provider integration; never auto-retry an unknown charge. The browser callback only signals `{orderId, authority}`; the payment adapter independently verifies the exact order, opaque authority, amount and unique receipt. `verified`, audit event and grant insert are one transaction. Duplicate callback delivery does not grant twice. Receipt uniqueness is global to the synthetic provider. Reconciliation compares independently obtained provider statement rows to verified local orders; it cannot grant service. Synthetic clock/30-day and 365-day terms are candidate policies, not contract commitments.

### Routes and usage

All order reads/writes require a verified access token and `X-Tenant-Id`; actor and role must result from server-side membership verification. No other user can read a peer's private records, including in an organization. Billing writes require owner/member, not viewer. Callback has no user token but never returns private order data or accepts a browser verdict. Public origin must be literal HTTP loopback 127.0.0.1; the module refuses a non-synthetic adapter or external callback URL. The actual listening socket must also be bound to loopback (transport caller responsibility).

| Method | Route | Input / output |
|---|---|---|
| POST | `/payment/orders` | `{requestId,sku,cycle,offerVersion}`; server quote, status, opaque authority only while awaiting |
| GET | `/payment/orders/{uuid}` | Own order/status, receipt, candidate price |
| POST | `/payment/callback` | `{orderId,authority}` only; provider-verified or deny; no user data |
| GET | `/payment/grants` | Own historical service grants |
| GET | `/payment/entitlement` | Own effective tier, active grant end, plan-limit metadata, verified report receipt count |

Effective tier uses server clock and intervals `[starts_at,expires_at)`, Pro over Plus, otherwise Base. `assertTier(actor, minimum)` is a server-side policy boundary for downstream gated services; those services and quota consumption remain unwired. A one-off report receipt records a purchase, **not** a fulfilled report or remaining report count. History remains readable after expiry. `events(actor,id)` and `reconcile(rows)` are service functions, not public routes; reconciliation is operator-only and not yet integrated with an admin UI. All source inputs are synthetic.

```bash
# Node.js 24+; no npm dependencies, disposable temp files created by tests
node --test platform/payment/payment.test.mjs
bash platform/qa/run-acceptance.sh local
```

## Iran provider selection and external acceptance

The provider-neutral protocol represents candidate **service purchase** integration, not deposit into or custody of investment assets. Provider candidate research includes NextPay's provider-hosted [technical guide v2.0](https://nextpay.ir/docs/NextPay-WebService-Technical-Guid-V2.0.pdf), a historical document with a separate transaction request and server verification using merchant credentials, order reference, transaction reference and amount; do not treat legacy HTTP examples as currently supported or safe. Provider protocol, exact returned fields, unit convention, credentials, acceptance process, refund and settlement interfaces, permissible merchant activity and contractual fees must be confirmed with the selected provider in its current official merchant agreement and approved sandbox. No provider selected or contracted; the synthetic `receiptRef` shape is intentionally provider-neutral, not a claim that NextPay returns it.

Release gates:
- Confirm merchant eligibility, provider identity/authority, data/financial/legal terms, terms of service, pricing, VAT/invoicing and refund policy with qualified stakeholders; do not infer permissions or rates.
- Obtain approved test credentials and HTTPS endpoint contract; secrets in secret manager; fixed allowlisted provider host and merchant callback, no arbitrary redirects, no card fields stored or processed by app.
- Implement exact versioned provider adapter with timeout/idempotency/reconciliation policy from provider contract; avoid retrying ambiguous charges; verify authenticity, amount and currency/unit at server; record receipt and make activation atomic.
- Prove external sandbox under distinct success/failure/unknown/replay/network-loss cases, duplicate prevention across processes, provider statement/settlement matching, refunds (if permitted), expiry/cancellation/trial/grace/admin policy and alerting. Sandbox is not live acceptance.
- Run authorized real charge/settlement/refund acceptance only after owner, legal, provider and operator approval. Ensure real PostgreSQL and application entitlement integration, live monitoring, incident response, backup/restore and security review. No bank or PSP integration in this reference claims acceptance.
