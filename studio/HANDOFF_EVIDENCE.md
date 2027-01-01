# STUDIO01 handoff evidence — 2027-01-01 Asia/Tehran
Reference: sandbox/backend-integrated at 7e0cfb3d1ff7fd669721e11a667680d432d155d6 (GitHub compare identical at preparation). Historical CI Run 53109938225 was successful; its 29 Chrome and synthetic load results are not newly executed here.
Preparation used a scratch materialization of selected source files fetched at the pinned commit (Git blob digest verified byte-for-byte, including historical fixtures). 170 files are listed in studio/baseline-lock.json. Entire GitHub branch is created from the reference commit; local materialization is not claimed to be a full Git checkout.
| Command | Actual outcome |
|---|---|
| npm ci-compatible dependency lock (npm install --package-lock-only --ignore-scripts --offline) | PASS; no npm runtime dependencies added |
| npm run studio:check | PASS; Node v24.24.0, Python 3.12.16; pinned package versions, 170 blob hashes, Tehran zoneinfo, import, all release flags closed |
| npm run studio:smoke | PASS; actual localhost ASGI, /, /experience, catalogue, POST preview bank 50m free, ordered envelopes, unauthenticated 401, invalid origin 403 and CSP check. Temporary synthetic data directory removed. |
| npm run studio:oracle | PASS 7/7 full response/status comparisons from actual reference Python API |
| npm test | PASS Task03 415/415 (12.868s), Task02 85/85 (5.979s), Node 66/66 (zero skip, fail=0), total 566/566 |
| Actual Chrome and two load workflows on new branch | NOT RUN LOCALLY; studio-handoff CI defined, inspect actual run. |
| Google AI Studio imported workspace execution | NOT RUN; Google docs describe Node.js runtime, Python capability/branch selection/preview proxy unverified. |
| Node-only candidate | NOT IMPLEMENTED; conditional ST02–ST07 contracts only; no false parity claim. |
| G04/G06/G07/G08/G09/G10/G11 | unchanged OPEN, no public/live/real storage or payment. |
Initial local regression attempts reported missing scratch files from the partial materialization; fetched and hash-checked the missing baseline fixtures, then repeated the full exact suite successfully. No reference code or assertions were changed. npm environment proxy and Starlette test-client deprecation warnings were observed; no test failure in final run.
The reference backend remains the executable source of financial behavior. There are no new customer capabilities or runtime Gemini calls. No public deployment or paid infrastructure. Future Studio execution must record independent PASS/FAIL/BLOCKED, not reuse this as proof of that environment.
