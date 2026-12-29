# Recovery QA — independent scoped acceptance evidence (2026-12-29)

**Recommendation:** Local development increment executable; **G05/G06/G07/G08 production and commercial acceptance remains BLOCKED/FAIL**, not an operational release. Implementation agents and independent QA ran different suites; tests exercise actual local loopback HTTP/SQLite and separate synthetic payment handler, not a representative live bank/market/identity service. Earlier failure evidence is retained unchanged.

## Independent scenarios executed

Command: `node --test v1/qa/recovery-independent.test.mjs` (Node v24.24.0). Latest run: 9 tests (7 integrated subtests, enclosing parent, 1 isolated payment HTTP test), 9 pass, 0 fail, 0 skip. See [test source](recovery-independent.test.mjs) and [machine-readable results](../evidence/recovery-independent.json).

| Scenario | Verified result (synthetic only) |
|---|---|
| New ledger and research HTTP routes | Anonymous request rejected; hostile/missing origin rejected; static research asset present; no-store directive present. |
| FIFO realized/unrealized and transfer | Deposit 200,000 IRR; buy 3×10,000 + 10 fee; transfer 25,000 between owned accounts preserves aggregate 205,990 NAV; sell one at 11,000 − 7 fee; cash 180,983, remaining basis 20,007, realized 990, unrealized 3,993, initial NAV 204,983, profit 4,983; corrected NAV 205,983 and profit 5,983. Stale source valuation and unrealized return are null, not zero; cash remains known. |
| Negative input and replay | Altered replay and stale version rejected; identical replay returns same event. Negative/fractional amount, unknown symbol, injected owner, self-transfer, oversell, excessive withdrawal, invalid query and unbounded pagination rejected. Pagination leaves full aggregate unaffected. |
| Tenant/user isolation | Separate tenant and separate principal in same tenant cannot share ledger history; spoofed caller-supplied identity denied; stale expected actor denied. |
| Concurrent compare-and-set | Two distinct writes at same expected version produce exactly one HTTP success and one conflict. |
| Point-in-time fund revision and coverage | Initial 5% premium, corrected 3.96%, delayed receipt does not appear prematurely; zero NAV premium unavailable; bitemporal lookup does not mutate prior snapshot; scenario 50% allocated, 50% undeployed, 20% missing composition, specified exposure 6%, corrected exposure 4.5%; unknown return fails neither explicitly nor implicitly as known. Malformed timestamps, duplicate and excessive weight, unknown IDs, owner injection and persistence flag rejected. No hypothetical ledger writes. Existing decision snapshot requires profile and remains unchanged after later query; it is a separate, fixed synthetic snapshot, **not derived from actual research payload**. |
| Persistence/integrity | Restart preserves ledger totals, user isolation; direct SQLite `integrity_check=ok`, zero FK violations and immutable event update/delete triggers. |
| Standalone payment HTTP | RSA signed synthetic bearer/tenant authorization; exact server price; forged browser return and untrusted origin denied; independent synthetic provider marks paid; five callback retries produce one grant; other user/tenant denied access; expiry revokes effective tier while receipt history retained; late callback does not reactivate. No bank service was invoked. |

## 1000 distinct authenticated users — expanded workload

Both runs use existing synthetic login, actual local service and private SQLite, no weakening of authorization. 11 calls per user: identity, profile read/write, decision write, legacy portfolio read, actual ledger deposit/buy/readback, research funds/scenario, profile history. Each tenth user also creates/verifies an existing **mock** order (2 calls). Each ledger deposit differs by owner and is independently reconciled against persisted payload. The separate standalone payment reference is not included in workload. Login measured separately.

| Trial | Unique principals / tenants | Completed journeys | Actual HTTP calls | HTTP/journey errors | Peak outstanding HTTP | p95 / p99 | RPS | Duration | Gate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| [Cold](../evidence/recovery-load-cold.json) | 1000 / 1000 | 1000 | 11,200 | 0 / 0 | 1000 | 10,817.03 / 20,771.27 ms | 473.47 | 23.655 s | FAIL latency |
| [Paced](../evidence/recovery-load-paced.json) | 1000 / 1000 | 1000 | 11,200 | 0 / 0 | 432 | 838.90 / 2,101.23 ms | 277.54 | 40.354 s | FAIL latency |

Both runs reconciled exactly: 2,000 portfolio events; 1,000 distinct owners and exact per-owner ledger payload match; 1,000 profile and decision records; 2,000 consents; 4,200 central audit facts; 100 verified mock orders, 200 billing events; SQLite integrity ok and zero FK violations. Immutable portfolio events are the ledger's audit fact; they are not duplicated in the central audit count. No lost write or observed cross-owner error within this synthetic workload. Combined process peak RSS cold 347,316,224 bytes, paced 328,048,640 bytes; login durations 4.359 s and 7.878 s. Host Linux x86_64, reported 9 logical processors, shared executor on which other agents were working. CPU telemetry and separate generator/server RSS unavailable; observed cold/paced results are not directly comparable to earlier shorter 6200-call workload. Cold p95/99 are dominated by initial connection/request fanout; `GET /v1/me` p95 22,100.34 ms. Root cause not proven; do not lower thresholds. Prior provisional gate p95 ≤ 500 ms, p99 ≤ 1500 ms remains unchanged.

Commands (use new paths on retest, do not overwrite preserved failures):

```sh
node v1/qa/recovery-load.mjs 1000 /tmp/recovery-cold-retest.json cold
node v1/qa/recovery-load.mjs 1000 /tmp/recovery-paced-retest.json paced
```

Exit code 1 is expected for a failed threshold; integrity can pass independently. Paced users use deterministic pseudorandom initial 0–10s delay and accelerated 1–3s think time. Both have peak 1000 active virtual journeys but neither demonstrates a representative sustained operational workload (only one journey per user).

## Blockers and release recommendation

- **P0 launch blocker / performance:** both local expanded trials fail predefined tail latency; production 1,000 active-user sustained, spike, endurance and recovery acceptance not run. Need representative deployment, external load generator, runtime telemetry, 60min/8h tests with actual approved workload and dependencies. Keep auth/audit/precision unchanged while diagnosing. No cost evidence yet.
- **P0 launch blocker / provider and data:** no licensed Iran live data, actual IdP/MFA, real market ingestion, live PSP or signed merchant acceptance. Standalone synthetic payment and V1 mock billing are distinct; payment grants are not integrated into V1 feature quota enforcement. No live trading/custody requested or implemented.
- **P0 launch blocker / production operations:** PostgreSQL and real driver integration, TLS/WAF, KMS/secret handling, security/pentest review, restore/PITR drill, incident alerting and privacy/legal approval not proven by these tests.
- **P0 launch blocker / functional:** broader 33 capability and integrated acceptance catalog remains unaccepted; independent local probes cover the named vertical slices only. No UI DOM/browser acceptance in this report; no customer usability or willingness-to-pay study.
- **P2 cleanup / transport:** loopback response may duplicate semantically equivalent `private, no-store` directives due to merged response headers. Verified `no-store` present. Normalize headers in a later controlled revision; no cacheability asserted.

No product acceptance promotion or public deployment authorized from this work package. The correct designation is scoped local functional development/integration evidence with release blockers.
