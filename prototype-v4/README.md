# Integrated Visual Demo V4 — 2026-12-28
[Private hosted demo](https://sarang-investment02-workspace-v4.partedheron16.chatgpt.site) · [V3 historical baseline](../prototype/index.html) · [Capability catalogue](../docs/features-and-functions.md) · [Reference model](../reference-model/README.md).
V4 is a new separate, responsive RTL Persian demonstration preserving V3 and its audit. It uses synthetic data and one browser-session state, no persistent customer data, no production integrations. All 33 capability IDs, names, descriptions, priorities and 125 dependency references are copied from the canonical catalogue and acceptance manifest at `216f55b`; the catalogue routes each ID to the corresponding workflow example. Stored reference model output is shown separately, not executed in the browser.

## Reproduce
Open `dist/index.html` in a browser (no dependencies, network or build). From this directory run `node smoke.cjs`. Host all four files under dist together.
Hosted source commit: efe854ce9bfac8fd67b127ac3a1691ecc07a0cd6.

## Verified
- Node syntax checks on app.js/catalog.js; 13 scoped VM assertions pass (catalogue uniqueness/counts/dependency references; valid route mapping; all ten screens render; total by account; 18% to 16.5% correction; stale abstention; threshold crossing and repeated state suppression; stale/halt blocks alerts; scenario isolation).
- Desktop browser visual inspection: dashboard/plot/donut; seven main workflow pages and proof/catalogue render; account A scope (750M vs all 1250M) preserved into portfolio; 18% saved decision remains 18% after revision while live example becomes 16.5%; all 33 catalogue entries visible; alert trigger can be repeated without a new event; profile opens. Alert controls initially disappeared after condition creation; ternary grouping repaired and browser retest passed.
- Browser mobile viewport, full 121 product acceptance criteria, load, real data rights/quality and security not verified.

## Scope limits
Every capability has a visual route or interaction, not full business implementation. Structured import/image rows and market disclosures are pre-defined; OCR, live data, authentication, payment, external notification, full portfolio accounting and AI inference are absent. User decisions and rules disappear on refresh; export of notes is local. No trade path. All figures explicitly synthetic. Performance approximates flow at period start; scenario and option examples are independent, not advice. Reference evidence remains the previously recorded 27 scoped checks across 14 partially implemented capabilities; not new acceptance evidence. V3 product defects are not closed by this UI demo or the scoped checks.
