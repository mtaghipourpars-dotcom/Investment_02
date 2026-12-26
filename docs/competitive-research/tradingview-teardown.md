# TradingView Product Teardown
**Investment_02 competitive research | 2026-12-26**

## 1. Executive summary

TradingView is best understood as a **market observation, charting, technical research, screening, scripting and alerting environment**. Its strongest product loop is:

**Observe → Analyze → Define a condition → Scan/Monitor → Alert → Review**

It is not simply a chart widget. The combination of chart state, watchlists, custom indicators, Pine Script, screeners, server-side alerts and Bar Replay creates a workflow in which a user can define what matters and stop watching every instrument continuously.

**Investment_02 implication:** adopt the workflow and alerting concepts, not a chart-first product identity. Our differentiator should be a unified investor workspace combining Sharesight-like trustworthy portfolio accounting, Morningstar-like portfolio diagnostics, Seeking Alpha-like opportunity research, and TradingView-like condition monitoring—localized to Iran's market data, liquidity and trading constraints.

## 2. Evidence standard

This report uses public TradingView product pages, official Help Centre and Pine Script documentation, public library documentation and a small sample of public community discussion. It does not claim authenticated hands-on testing of every subscription tier or private feature. Product entitlements and prices are snapshots and may vary by region, currency, tax and promotion.

Evidence labels:
- **Documented:** explicit in official public documentation.
- **Inference:** product/architecture interpretation.
- **Validate:** requires legitimate trial, technical test or customer evidence.

## 3. Positioning and target customers

TradingView presents itself as a multi-market charting and analysis platform with access to a large global instrument universe, web/desktop/mobile apps, community scripts, screeners and alerts. The pricing page describes more than 100 million users and access to millions of instruments. [S1]

Likely customer segments (inference):
- Active technical traders who need multi-chart layouts, indicators and alerts.
- Self-directed investors who monitor securities, funds, macro instruments and portfolios.
- Systematic/quantitative retail users who write custom indicators and strategies in Pine Script.
- Analysts and educators who publish scripts and chart ideas.
- Brokers and fintechs integrating charting or trading UI into their own products.

Jobs to be done:
- Observe price/volume and market structure without switching tools.
- Apply technical and fundamental filters to a large universe.
- Encode a repeatable market condition once and monitor it continuously.
- Reuse and share analytical logic.
- Review historical market behaviour and test a hypothesis.
- Receive timely notifications without remaining on the chart.

## 4. Product architecture and core journeys

### Journey A — Observe and analyse
1. Select an instrument and exchange.
2. Open a chart with configurable timeframe, chart type, indicators and drawings.
3. Compare symbols or add multiple chart panels.
4. Save chart layouts and templates.
5. Attach alerts to price, indicators, drawings or scripts.

The product tiers differentiate the number of charts per tab, parallel chart connections, indicators per chart, saved layouts and historical bars. [S1][S2]

### Journey B — Discover through a screener
1. Select stock, ETF, crypto or another screener.
2. Start with a predefined screen or construct filters.
3. Add/remove filters and columns.
4. Sort and inspect table/chart view.
5. Save the complete screen configuration.
6. Export results or apply a watchlist as a universe filter.

A saved screen preserves active/inactive filters, columns, sorting, view mode and screen name. [S3] Stock Screener filters include security information, market data, technical studies and signals, financial statement metrics, dividends and other fields. [S4]

### Journey C — Define a reusable condition
1. Use a built-in indicator or create a custom Pine Script indicator/strategy.
2. Configure parameters and timeframe.
3. Create an alert from a chart, indicator, strategy or drawing.
4. Select trigger frequency and expiration.
5. Select notification channels.
6. Review alert history and update/delete/recreate when the underlying logic changes.

### Journey D — Monitor a universe
Watchlist alerts apply one condition independently to every symbol in a list. Adding or removing symbols changes the universe to which the alert applies. This converts a one-symbol alert into a reusable monitoring rule. [S5]

### Journey E — Validate on historical data
Bar Replay lets users navigate historical price action and simulate trades in a separate replay session. Historical availability varies by instrument, timeframe and subscription tier. [S6][S7]

## 5. Charting and technical analysis

Documented capabilities include multiple chart types and configurable intervals, multi-chart layouts and synchronized chart connections, indicators and drawings, comparison symbols and templates, intraday and price-based chart types, spread charts and custom intervals on paid plans, volume profile/TPO/volume footprint on eligible plans, Bar Replay and chart data export. [S1][S2]

The chart is not merely a visualization. It is a contextual canvas where the user can inspect a candidate, define a rule, attach an alert and revisit the same analysis.

Adopt:
- Consistent chart state across symbol, timeframe, indicators, drawings and alerts.
- Saved layouts and templates.
- Symbol comparison and event markers.
- A small, high-quality set of chart types and indicators that match user jobs.
- Chart-to-research navigation without losing portfolio or candidate context.

Do not adopt blindly:
- Unlimited indicator sprawl that creates cognitive load.
- A charting surface that becomes the centre of the entire product.
- Claims of technical precision that ignore market microstructure, data quality and tradability.

For Iran, charts must correctly represent adjusted/unadjusted prices, corporate actions, trading halts, price limits, queues, session boundaries, auction phases and gaps. A chart that silently mixes adjusted and raw series can invalidate indicator and backtest conclusions.

## 6. Screener and opportunity discovery

TradingView's screeners support filters across market/security metadata, trading data, technical indicators, financial statements and dividend information. Screens can be saved, exported and reused. [S3][S4][S8]

Product strengths:
- User-defined filters and columns are first-class objects.
- A screen is reusable, not a one-off query.
- Predefined screens lower onboarding friction.
- A watchlist can become the input universe for a screener.
- Table and chart views provide different inspection modes.

Investment_02 design: a saved screen should preserve universe definition and inclusion/exclusion rules; filter expressions and parameter values; column selection and sort order; timeframe and market session; data source and freshness requirements; calculation/model version; creation/update timestamps and owner.

A saved screen should be reproducible. If the universe or data changes, users should distinguish current results from results as they were when saved/run.

Critical difference: TradingView is primarily a live/current-market screener. Investment_02 also needs research snapshots and historical point-in-time universes for reproducible analysis and backtesting.

## 7. Pine Script and programmable analysis

Pine Script allows users to build indicators and strategies and share them through TradingView's script ecosystem. It is a domain-specific language integrated with the chart and alert workflow. [S9][S10]

Important boundaries:
- Pine code defines alert events; it does not itself create a running alert. A user must create the alert through the UI. [S9]
- Running alerts execute on TradingView servers and do not require the user to stay logged in. When created, the alert stores a snapshot of the script, its inputs, symbol and timeframe. Later changes to the script or chart do not automatically change the existing alert; it must be recreated. [S9]
- Pine Screener has constraints: one indicator per screen, output plots/alertcondition required, no indicator-on-indicator, limited timeframes, maximum 4,000 symbols and limits on unique request calls. It does not support strategies or certain built-in tools. [S11]
- Repainting can occur when realtime higher-timeframe values are used differently from confirmed historical values. Pine documentation explains how unconfirmed request.security values can change after script restart. [S12]

Pine creates a powerful extension ecosystem, but also a large support, security, sandboxing and user-education surface.

Investment_02 design: do not make Pine Script the core extensibility strategy. Prefer a layered approach:
1. Built-in deterministic indicators and reusable rule templates;
2. A controlled condition builder for common use cases;
3. A versioned strategy/rule specification;
4. Advanced custom logic only in a sandbox with resource/time limits and a constrained API.

Any user-defined script must be isolated, resource-bounded, versioned and prevented from accessing other tenants' data or secrets.

## 8. Alert engine — the most transferable capability

TradingView supports alerts based on price levels/movement, technical indicators, strategies/order-fill events, drawing tools, watchlists and script-defined alert events. Users can choose trigger frequency such as once, every time, once per bar close or once per minute; choose expiration; and choose delivery channels. [S13][S14]

TradingView documents that alerts run 24/7 on its servers and do not require users to remain logged in. Alert creation stores a snapshot of the script and inputs, symbol and timeframe. This is a key product mechanism for users who cannot watch charts continuously. [S9]

A watchlist alert applies a rule independently to each symbol in the list; additions/removals change the active universe. Open-ended alerts are not available for watchlist alerts according to the alert configuration documentation. [S5][S14]

Notifications can include app, browser/toast, email, sound and webhook. Webhooks send HTTP POST requests to a user-specified endpoint; TradingView warns users not to include passwords or sensitive credentials and recommends secure authenticated endpoints. [S13][S15]

Alert reliability and semantics require careful design:
- Intrabar condition vs bar-close confirmation;
- Repainting vs confirmed signal;
- Alert snapshot vs current script version;
- Alert expiration vs active state;
- Duplicate events vs one-time triggers;
- Provider delay vs actual market event.

Investment_02 requirement: alert events must carry a stable event ID, instrument ID, rule/version ID, data timestamp, detection timestamp, timeframe/session, trigger semantics, confidence/quality state, and delivery status. The platform must deduplicate retries and expose alert lifecycle/history.

TradingView now documents natural-language alert setup: AI fills the familiar alert dialog, but the user reviews and confirms before the alert is created. AI does not create it autonomously. [S16]

Adopt the interaction pattern: natural-language request → structured rule preview → user confirmation → activation. Never let AI silently create or activate a market-monitoring rule.

## 9. Backtesting and Bar Replay

TradingView offers Bar Replay and strategy testing. Replay trading is separate from Paper Trading, and replay session trade data is not saved as a permanent portfolio history. [S6][S7]

Historical depth is plan- and symbol-dependent. Official documentation states that intraday chart history is bounded by bar limits, with different tiers offering different numbers of historical bars; Replay depth also varies by interval and subscription. [S2][S6][S17]

Pine strategy backtests use a broker emulator. The emulator makes assumptions about historical intrabar movement and order fills. The documentation explicitly notes that real-world slippage is dynamic and cannot be simulated precisely; limit-order fill assumptions are also approximations. [S10]

Failure modes:
- Bar-based backtest results may imply fills that were not executable in a queue-based market.
- A signal at the close cannot be assumed executable at the same close unless execution timing supports it.
- Zero slippage/commission defaults can inflate results.
- Price limits, suspensions and thin order books are not adequately represented by ordinary OHLC bars.
- Survivorship and look-ahead bias are not solved merely by using a charting platform's Strategy Tester.
- A replay session is not a complete auditable investment journal.

Investment_02 backtesting must be a separate deterministic research service with point-in-time instrument universe and delisted instruments; corporate-action-corrected and raw data versions; explicit signal timestamp and next executable opportunity; price-limit, queue, volume and execution-probability assumptions; fees, taxes, spread, slippage and market impact; out-of-sample and walk-forward evaluation; reproducible configuration, code/model version and immutable run record.

TradingView is a reference for usability and replay interaction—not the authority for our execution model.

## 10. Data architecture, chart libraries and licensing

TradingView distinguishes:
- **Widgets:** embedded components connected to TradingView data.
- **Advanced Charts:** a client-side charting library hosted by the customer and connected to the customer's own datafeed.
- **Trading Platform:** a broker-oriented library that adds trading functionality and broker integration.

The official documentation says Advanced Charts can connect to a custom data source through a Datafeed API; Trading Platform can connect order entry and broker functionality. Libraries may differ from tradingview.com because server-side features are not included. [S18][S19]

TradingView says it is not a raw market-data vendor for these libraries; customers must obtain and connect their own data provider. Advanced Charts/Trading Platform access requires an application and an eligible company/domain; source code is not provided for those libraries. Lightweight Charts is open source under Apache 2.0. [S20]

Investment_02 implications:
- Do not assume that embedding a TradingView chart gives Investment_02 rights to use TradingView market data as a product feed.
- For a commercial Iranian product, evaluate chart library licensing, attribution, domain restrictions and data rights before selecting it.
- A chart library is a presentation component, not the canonical market-data service.
- The internal canonical instrument model and market-data APIs must remain independent of any chart vendor.
- Consider Lightweight Charts for a narrow custom chart requirement, but evaluate feature gap and engineering cost; do not select it only because it is open source.

## 11. Pricing and entitlements (snapshot)

The public pricing page at the time of research showed annual-billing promotional monthly equivalents:
- Basic: free;
- Essential: about $12.95/month;
- Plus: about $29.95/month;
- Premium: about $59.95/month;
- Ultimate: about $199.95/month.

The page differentiates tiers by chart layouts/connections, indicators per chart, historical bars, active alerts, watchlist alerts, screener scans and real-time data subscriptions. For example, current public snapshots showed Essential with 20 price and 20 technical alerts and no watchlist alerts; Premium with 400 price and 400 technical alerts and 2 watchlist alerts; Ultimate with 1,000 price and 1,000 technical alerts and 15 watchlist alerts on some pricing snapshots. Promotions and regional/channel prices may differ. [S1][S2]

Commercial lesson: TradingView monetizes capacity and workflow intensity—more simultaneous charts/connections, indicators and historical depth, active alerts, screen/AI scans, real-time market-data subscriptions, advanced tools and support.

For Investment_02, avoid charging separately for every small feature. Entitlements should map to meaningful user jobs and measurable resource costs: portfolio size, number of monitored instruments/rules, research depth, historical analytics and agent usage.

## 12. Public community signal (anecdotal)

Public TradingView discussions include reports of repainting misunderstandings and missed/different alert outcomes, often where users mix intrabar and bar-close logic or rely on script state. These are anecdotes, not measured platform-wide failure rates. One public discussion describes a user moving stateful execution logic to an external server and adding idempotency after observing repeated or reset alert behaviour. [S21][S22]

This reinforces an architectural rule: TradingView-style webhooks should be event transport, not the source of truth for strategy state or order execution.

## 13. Iran localization

| TradingView capability | Iran market constraint | Investment_02 treatment |
|---|---|---|
| Global symbol charts | Local symbols, tickers and exchange IDs need canonical mapping | Canonical instrument registry and alias resolution |
| Intraday charting | Tehran session, auctions, halts, price limits and holidays | Tehran calendar/session engine and market-state markers |
| Technical indicators | Corporate actions and adjusted-price conventions alter signals | Raw/adjusted series explicitly versioned; indicators declare input series |
| Watchlists | Large local universe with heterogeneous asset types | User lists plus typed instrument universes |
| Price/technical alerts | Price alone misses queue and execution constraints | Add queue, order-book depth, volume, liquidity and tradability conditions |
| Multi-condition alerts | Cross-sectional and portfolio context may matter | Condition builder supports instrument + portfolio + market state |
| Screener | Local fundamentals and sector taxonomy differ | Codal/TSETMC-derived filters with source and period lineage |
| Pine/custom scripts | Arbitrary code introduces security and support risk | Bounded internal rule language first; advanced sandbox later |
| Bar Replay | Historical intraday depth and point-in-time book data may be incomplete | Replay only with visible coverage; no false execution certainty |
| Strategy Tester | OHLC broker emulator insufficient for Iranian queues | Separate execution-aware backtest engine |
| Webhooks | Network restrictions and provider instability | Authenticated internal event bus, retries, signatures, idempotency |
| Real-time data | Provider rights, latency and continuity | Licensed provider adapters, freshness SLOs, graceful degradation |
| Global subscription pricing | Iran payment and FX constraints | Local pricing/entitlements and usage economics |

Local monitoring event taxonomy:
1. Price threshold/crossing;
2. Percentage move and volatility;
3. Volume/turnover anomaly;
4. Queue formation/change and order-book imbalance;
5. Liquidity/execution probability;
6. Trading halt/resumption and price-limit state;
7. Codal disclosure/corporate action;
8. Fund NAV, premium/discount and holdings change;
9. Portfolio concentration or risk threshold;
10. Research thesis invalidation or evidence/model change;
11. Data provider freshness/quality incident.

A signal should not be labelled actionable solely because a technical condition occurred. Tradability and data quality are independent gates.

## 14. Feature disposition

| Capability | Disposition | Rationale |
|---|---|---|
| Professional charting | Adopt selectively | Useful analytical workspace; scope should match target user |
| Multi-chart layouts and saved templates | Adopt | Repeatable workflows and context |
| Basic indicators and drawings | Adopt | Expected baseline |
| Large public indicator marketplace | Defer | Moderation, quality, licensing and security overhead |
| Stock/ETF screener | Adopt / Localize | Core discovery workflow |
| Saved screens and export | Adopt | Reproducible user workflow |
| Watchlists as screener universe | Adopt | Bridges discovery and monitoring |
| Price and technical alerts | Adopt | Core recurring value |
| Watchlist alerts | Adopt / Localize | High leverage for unattended monitoring |
| Multi-condition rule builder | Adopt | Better than one-condition alert sprawl |
| Natural-language alert drafting | Adopt with confirmation | AI reduces setup friction but user approves |
| Pine Script clone | Defer / Validate | High complexity and security/support burden |
| Bar Replay UX | Adopt selectively | Useful for research and education |
| Strategy Tester | Localize / Build independently | Must model Iranian execution constraints |
| TradingView Advanced Charts | Validate commercially | Licensing and integration dependency |
| TradingView data as backend feed | Reject assumption | Chart library does not grant data rights |
| Broker order-entry integration | Reject for initial model | Conflicts with current Self-directed product boundary |

## 15. Integrated Investment_02 architecture implications

TradingView patterns map to existing capability areas:

**Market & Instrument Intelligence**
- Chart view and instrument history;
- Market session/holiday/corporate-action markers;
- Technical indicators as deterministic calculations;
- Chart-to-instrument/research navigation.

**Opportunity Research Workbench**
- Saved multi-criteria screens;
- Watchlist-based universe filters;
- Technical and fundamental filter combinations;
- Candidate-to-research-case transition.

**Monitoring & Alert Centre**
- Server-side condition evaluation;
- Watchlist and portfolio-wide rules;
- Multi-condition alert builder;
- Trigger semantics, lifecycle, deduplication, retries and delivery tracking;
- Natural-language alert draft with explicit user confirmation.

**Research & Agent Orchestration**
- AI can translate user intent into a draft rule specification.
- Deterministic rule validation and condition evaluation remain outside the LLM.
- AI cannot silently activate rules, execute orders or change a production strategy.

**Investment Memory & Learning**
- Save the rule version, evidence snapshot and user rationale.
- Record alert events and subsequent user review.
- Distinguish a rule firing from a user decision or executed transaction.

Suggested product journey:
**Market/Portfolio context → Screen → Candidate → Chart + fundamentals → Define monitoring rule → Confirm → Server-side monitoring → Alert → Inspect evidence → User decision → Review outcome.**

## 16. Executive simulation

- **CEO:** TradingView's key lesson is the monitoring loop, not a chart-centric strategy. Investment_02 must remain an investor operating workspace.
- **CFO:** Charting libraries, real-time data, alert infrastructure and high-frequency evaluation can create cost without willingness-to-pay evidence. Start with essential charting and high-value alerts.
- **Engineering:** Need canonical instrument IDs, deterministic indicator service, rule versioning, event IDs, idempotency and a resilient event pipeline.
- **Operations/Market:** Iranian queues, price limits and session phases make price-only alerts insufficient.
- **Data/Supply:** Chart vendor licensing and underlying market-data licensing are separate.
- **Security:** User scripts and webhook endpoints are attack surfaces; sandbox code, validate URLs/payloads, authenticate and avoid secrets in alert bodies.
- **Digital architecture:** Charts are a UI consumer of shared data services, never a second source of truth.
- **Commitment Manager:** Do not promise 24/7/real-time alerting until provider latency, event processing, delivery retries, 1,000-user concurrency and incident handling are load-tested.

## 17. RACI and business rules

| Workstream | A | R | C | I |
|---|---|---|---|---|
| Charting/screener product scope | Product Owner | Product Lead | Research, Engineering, UX | Delivery team |
| Canonical market data and sessions | Engineering/Data Lead | Data Agents | Market Research, QA, Legal | Product Owner |
| Technical indicator definitions | Research Lead | Quant/Calculation Agents | Engineering, QA | Product Owner |
| Alert/rule engine | Engineering Lead | Platform/Backend Agents | Security, Data, Product | Product Owner |
| AI rule drafting | Product/Engineering Lead | AI Agent Team | Security, Research, QA | Product Owner |
| Custom script sandbox | Engineering Lead | Platform Team | Security, Legal, Research | Product Owner |
| Release approval | Product Owner | QA/Release Lead | Security, Data, Research, Legal | All roles |

Non-negotiable business rules:
1. Every alert references an immutable rule/version and canonical instrument ID.
2. Alert events carry event time, data time, detection time, timeframe, session and source.
3. Bar-close and intrabar triggers are different event types and must be visible to users.
4. Any change to a running rule creates a new version; prior alerts retain their original configuration.
5. Delivery retries must be idempotent; duplicate webhook delivery must not create duplicate decisions or transactions.
6. Stale or low-quality data suppresses or downgrades alerts rather than generating false precision.
7. No user script may access another tenant's data, secrets, internal APIs or arbitrary network resources.
8. AI may draft rules; activation requires explicit user confirmation.
9. Backtests must disclose fill, slippage, liquidity, fee and data assumptions.
10. No order routing or autonomous execution in the initial Self-directed product.
11. The 1,000 concurrent-user, security/privacy and provider-failure requirements apply to chart, screener and alert workflows.
12. Any commercial charting library requires license review; market-data rights must be separately verified.

## 18. Open validation items

- Confirm whether Advanced Charts licensing is available and commercially suitable for our entity, domain and use case.
- Compare Advanced Charts, Lightweight Charts and an in-house minimal chart against required workflows.
- Test chart datafeed behaviour with Iranian instrument identifiers, adjusted prices, halts and auction/session states.
- Measure alert latency end-to-end under 1,000 concurrent active users and provider degradation.
- Validate watchlist-alert semantics and quotas in a legitimate trial.
- Test Pine Screener and saved-screen workflows directly if a trial is available.
- Define whether our first release needs full charting or only chart snapshots/basic interactive chart plus strong monitoring.
- Validate willingness to pay for unattended monitoring and portfolio-aware alerts.

## 19. Final operational verdict

**[⚠️ Adopt selectively, with data, security, execution and licensing gates]**

Adopt saved multi-criteria screens; watchlist-based monitoring; server-side alerts and multi-condition rules; chart-to-research continuity; rule versioning and event history; replay/strategy research as a controlled later capability.

Localize session/calendar, corporate actions, raw/adjusted prices; queue, liquidity and execution-probability conditions; local disclosure, fund NAV and market-state events; alert delivery and provider-resilience behaviour.

Defer full Pine Script ecosystem, public script marketplace, complex broker integration, and advanced charting library commitment until license and datafeed economics are proven.

Reject treating a TradingView chart integration as a market-data licence; treating a bar-based strategy backtest as proof of executable Iranian-market performance; allowing AI or alerts to place orders or autonomously alter live strategy logic.

**Architecture conclusion:** TradingView completes the fourth international reference. The integrated product concept now has four complementary capability patterns:
- Sharesight: trustworthy portfolio ledger and performance;
- Morningstar: portfolio diagnostics and look-through;
- Seeking Alpha: opportunity research and factor evidence;
- TradingView: charting, screening and unattended monitoring.

The next approved phase is Iran localization synthesis and then deep teardown of domestic competitors—Polaris, Rahavard 365, Boors365, Mofid App and Fundbase—before product architecture v1.0 is frozen. Detailed technical architecture remains gated.

## Sources

- [S1] TradingView pricing and plan comparison: https://www.tradingview.com/pricing/
- [S2] TradingView pricing comparison, historical bars and alert quotas: https://www.tradingview.com/pricing/
- [S3] Create, save and update a custom screen: https://www.tradingview.com/support/solutions/43000718804-how-to-create-save-and-update-a-custom-screen/
- [S4] Stock Screener filters and workflows: https://www.tradingview.com/support/solutions/43000718866-tradingview-stock-screener-trade-smarter-not-harder/
- [S5] Watchlist alerts: https://www.tradingview.com/support/solutions/43000739708-watchlist-alerts-your-trading-edge/
- [S6] Bar Replay data availability: https://www.tradingview.com/support/solutions/43000692816-how-much-data-is-available-for-bar-replay/
- [S7] Replay Trading on historical data: https://www.tradingview.com/support/solutions/43000691889-learn-to-trade-on-historical-data/
- [S8] Export screener data: https://www.tradingview.com/support/solutions/43000474432-how-to-export-screener-data/
- [S9] Pine Script alerts: https://www.tradingview.com/pine-script-docs/concepts/alerts/
- [S10] Pine Script strategies and broker emulator: https://www.tradingview.com/pine-script-docs/concepts/strategies/
- [S11] Pine Screener requirements and limitations: https://www.tradingview.com/support/solutions/43000742436-tradingview-pine-screener-key-features-and-requirements/
- [S12] Pine Script repainting: https://www.tradingview.com/pine-script-docs/concepts/repainting/
- [S13] Introduction to TradingView alerts: https://www.tradingview.com/support/solutions/43000520149-introduction-to-tradingview-alerts/
- [S14] Alert configuration and trigger settings: https://www.tradingview.com/support/solutions/43000763312-learn-how-to-configure-alerts/
- [S15] Webhook alerts and security guidance: https://www.tradingview.com/support/solutions/43000529348-how-to-configure-webhook-alerts/
- [S16] AI alert creation with user confirmation: https://www.tradingview.com/support/solutions/43000797696-how-to-create-alerts-with-ai/
- [S17] Historical intraday data and bar limits: https://www.tradingview.com/support/solutions/43000480679-historical-intraday-data-bars-and-limits-explained/
- [S18] Charting Library API and datafeed: https://tradingview.com/charting-library-docs/latest/api/
- [S19] Charting Library FAQ (Widgets vs Advanced Charts vs Trading Platform): https://tradingview.com/charting-library-docs/latest/resources/Frequently-Asked-Questions/
- [S20] Free charting libraries, licensing and datafeed requirements: https://www.tradingview.com/free-charting-libraries/
- [S21] Public Reddit discussion on Pine state/reloads (anecdotal): https://www.reddit.com/r/TradingView/comments/1pgfrht/
- [S22] Public Reddit discussion on alerts/repainting (anecdotal): https://www.reddit.com/r/TradingView/comments/1sz51ov/
