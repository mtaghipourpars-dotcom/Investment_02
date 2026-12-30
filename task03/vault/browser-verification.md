# T03.05-A — browser storage slice (internal synthetic only)
## Contract and safeguards
- `BrowserVault` extends the existing `VaultStoragePort` without modifying its frozen contract. The only persisted user-visible fields are synthetic fixture identifier and mode; fixture revision is authenticated and encrypted. No actual user holding, amount, profile or other PII may enter this adapter. Input form values used for comprehension tests must be invented and stay in transient UI memory unless separately authorized.
- Web Crypto AES-256-GCM (96-bit CSPRNG nonce fresh for each encryption) and PBKDF2-SHA256 with 600,000 iterations and a 16-byte creation salt. The validated v1.0.0 envelope/AEAD metadata, strict size/version check, and failure vocabulary are reused from the original in-memory crypto module. Export re-encrypts the authenticated record with a fresh nonce and leaves revision unchanged. Restore authenticates/validates before writing, assigns next local revision and re-encrypts with a fresh nonce. Nonce uniqueness is probabilistic with a CSPRNG, not a mathematically absolute guarantee; synthetic tests check the observed nonces.
- IndexedDB single encrypted record, random generation/epoch and monotonic clear metadata revision. A single strict read/write transaction performs compare-and-swap against the exact previously authenticated record, including ciphertext, and serializes conflicting tabs through IndexedDB. Crypto operations run outside IndexedDB transactions; authenticated ciphertext embeds revision. No optional Web Locks dependency. Losing write returns Conflict, not success; refresh/retry using the new revision. Delete writes tombstone so a stale tab cannot silently overwrite; a missing/replaced generation during an unlocked session yields StorageEvicted or Conflict. A fresh session cannot distinguish first use from a browser that already erased storage; local metadata is not anti-rollback proof against a hostile local environment.
- Passphrases are never persisted or retained as fields. The nonextractable key is held only while unlocked; lock releases references (not a JS memory-zeroization guarantee). Other tabs lock independently; reload requires unlocking; changing passphrase on restore can require re-unlock in other tabs. No service worker, analytics, console payload, localStorage or sessionStorage writes by this adapter. Same-origin executable JS is still a sensitive threat surface: production CSP/TLS/runtime XSS, dependency, browser storage and local device security must be separately reviewed.
- `requestPersistence()` returns explicit granted/persisted booleans. A refusal is normal and never guarantees retention. Quota errors mapped to typed failure without overwriting existing bytes; browser-internal actual quota exhaustion pending. PBKDF2 uses async Web Crypto, but the cost and UI responsiveness on older mobile devices have NOT been measured.
- API: `new BrowserVault()`; `status()`, `unlock(passphrase)`, `lock()`, `read()`, `write({mode:"SYNTHETIC",fixtureId:"fixture-demo"},expectedRevision)`, `exportEncrypted()` returns Uint8Array, `restoreEncrypted(bytes,passphrase,expectedRevision)` requires unlocked destination, `remove(expectedRevision)`, `requestPersistence()`. The plaintext fixture may be made visible to the user on unlocked read; do not log or persist the returned object.

## Executed evidence versus planned cases
Commands from `task03`:
```sh
node --check vault/browser-vault.mjs
node --test test_browser_vault_model.mjs
node test_vault_crypto.mjs
python -m unittest -v test_browser_vault  # optional Playwright + Chromium
```
| Scope | Suites/groups | Case methods / execution | Outcome |
|---|---:|---|---|
| Node transaction model, real Web Crypto, explicitly simulated IndexedDB scheduling | 1 file | 5 individual node:test cases | 5 pass; not actual browser/database conformance |
| Existing Node crypto regression | 4 scripted groups | group-level results, not individual-case count | 4 groups pass |
| Chromium Playwright integration | 1 unittest class | 8 defined case methods | 0 executed; setup skipped (browser executable missing) |

Actual browser test suite exercises persistent profile process relaunch; two tabs starting concurrent CAS and exactly one winner; changed nonce for two writes + two exports; ciphertext-only persistence, storage APIs, and rejected non-synthetic fields; backup import in clean isolated browser context with locked/unlocked sessions; wrong passphrase/tamper/truncation/future version rejected without mutation; persistence request and simulated erasure detected active-session; deletion tombstone against stale tab; actual browser CSP block of inline script and no external network. The eight case methods are automated test definitions, **not passed results**. The Linux chromium wrapper exists but executable `/usr/lib/chromium/chromium` does not. In the previous execution environment, the official Playwright install chromium attempt yielded HTTP 403 (Site Unavailable) from the distribution CDN; no repeat download attempted. No external publication. Set `CHROMIUM_PATH` to an installed supported Chromium executable, or install Playwright's browser normally, and rerun. Actual browser locale/device performance, multi-tab and recovery acceptance remain open. No real user acceptance, no closure of G09 or permission to enter sensitive data.

## Acceptance-only addendum
Two more Chromium cases defined: disposal of an ephemeral browser context, and same passphrase in separate contexts with distinct random creation salts and nonce. These are browser-context separation, not real profile isolation in the same origin. Total vault 10 + UI 5 = 15 planned, 0 executed in this environment. Launcher HTTP test and browser source tests are not substitutes. From task03 on Windows with Python and locally installed Chrome/Edge:
```cmd
py -3 -m pip install -r requirements-test.txt playwright
set "CHROMIUM_PATH=C:\Program Files\Google\Chrome\Application\chrome.exe"
py -3 -m unittest -v test_browser_vault test_customer_ui
py -3 -m unittest -v test_release_boundary test_web_server
```
Use the actual executable path if different. No launch skips accepted; run manual actual mobile, private-window cleanup and fresh-profile file restore as specified in the [gate record](../../docs/task03-gate-closure.md). No customer data.
