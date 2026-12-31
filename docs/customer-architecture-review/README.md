# Reproducibility and evidence — six-role customer architecture review
Baseline: 5578dee2f906370960aef5a36047296ef196cba7. This directory contains no product runtime changes. All tests synthetic. Read [architecture-amendment.md](architecture-amendment.md); [scenario-matrix.csv](scenario-matrix.csv) has 87 rows (62 executed + 25 planned). [summary.json](summary.json) distinguishes cases/subcases and evidence. manifest.json pins verified Git blob hashes. Regression logs are raw; the initial missing fixture error is preserved separately and fixed by fetching same-commit input, not changing code or test. Previous CI browser/scale evidence is in ../ledger-evidence; no new browser/human/operational acceptance.
    
## Reproduce
Checkout exact baseline runtime (not this docs directory alone), install existing task03/backend/requirements.txt in isolated local environment; never use actual portfolio/credentials. Copy the following harnesses into the baseline task03 directory (they import the actual modules from there); run inside task03. They use fixture source, no network, no actual trading.
- investor/investor-review.mjs — node investor-review.mjs (12 scenarios, 7 PASS, 5 GAP)
- asset-state/a23_adversarial.py — python a23_adversarial.py (17, 12 PASS, 5 FAIL relative to future target)
- fit-policy/independent-fit.mjs — node independent-fit.mjs (14, 7 PASS, 7 GAP)
- fit-policy/independent-policy.py — python independent-policy.py (6, 5 PASS, 1 GAP)
- market/adversarial_market.py — python adversarial_market.py -v (13, 7 PASS, 6 FAIL; nonzero exit is expected for baseline, not waived)
- cross/cross-review.mjs — node cross-review.mjs (10206 synthetic combinations)
The first four scripts report expected/observed case outcomes; inspect JSON/text case statuses rather than only process exit code. Existing regression:
```sh
node --test test_assessment.mjs test_assessment_integration.mjs test_fit_model.mjs test_dossier.mjs test_visual_projection.mjs
python -m unittest -v backend.test_ledger backend.test_backend backend.test_research_solver backend.test_source_transport test_market_overview test_chaos test_qa test_wave1 test_wave2 test_four_questions test_contract test_tsetmc_replay
```
Asset-state and market tests in role-specific logs overlap the above existing suites, and are not added again. Use build-matrix.py in the evidence directory after gathering identically named challenge receipts. Script parses completed evidence, does not execute runtime or fabricate pass. Human/G04/G07/G08/G09 require independent real evidence. 
