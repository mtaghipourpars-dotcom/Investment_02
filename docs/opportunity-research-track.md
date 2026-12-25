# Opportunity Research Track — Iran Market

**Date:** 2026-12-25  
**Status:** Research capability within the self-directed product; release subject to data, validation and legal gates

## 1. Why this track exists

Prior discussions established a specific user problem: the investor cannot watch Iranian market charts continuously during the approximate 08:45–12:30 session. The product should monitor a broad supported universe, discover research candidates and notify the user when meaningful conditions change. Under the selected self-directed model, it supplies ideas and evidence; the user decides and executes independently.

This track complements the broader Iranian Investor Co-pilot. It does not redefine the product as an auto-trader.

## 2. User outcome

A user should be able to:
- see which instruments merit research and why;
- understand what changed since the previous scan;
- compare supporting and contradicting evidence;
- see data freshness, liquidity and execution constraints;
- receive a timely alert tied to a transparent condition;
- decide independently whether to investigate or act;
- review later what the system knew at the time.

## 3. Candidate discovery, not automatic trade signals

The internal workflow may identify candidate setups and monitor conditions. Until qualified Iranian legal review establishes the permissible operating model, external language should remain neutral and research-oriented. Do not publish individualized buy/sell/hold calls, target prices or action-oriented security rankings without legal clearance.

An internal research candidate is not a recommendation. A condition being observed is not an instruction to trade. The user must see the thesis, counter-thesis, risks, data time and invalidation conditions.

## 4. Research universe and sources

Earlier discussion referenced TSETMC and BRSAPI, a local historical database of approximately 2.5GB, and an initial universe including Mowj, Ahrom, Ayar, Alton and Etemad. These must be audited for:
- exact instrument identifiers and current status;
- coverage and timestamp granularity;
- missing/duplicate/corrected observations;
- adjusted versus unadjusted price history;
- source permissions, rate limits and operational reliability;
- ability to reconstruct point-in-time data.

Do not assume these sources or instruments are approved or sufficient until verified.

## 5. Analysis families

Use only when the data supports them:
- trend and market regime;
- momentum and volatility;
- price/volume behavior;
- liquidity, spread, queue and execution feasibility;
- fund price versus NAV/premium-discount and disclosed holdings;
- event/disclosure context;
- cross-sectional relative strength and peer comparison.

Do not make generic RSI or a single indicator the product. A research thesis should combine independent evidence and explicit counter-evidence.

## 6. Ranking framework

A research priority score may combine:
- data reliability/freshness;
- liquidity and practical executability;
- quality and persistence of the observed setup;
- agreement/disagreement among independent analyses;
- market regime fit;
- downside scenarios and event risk;
- historical robustness of the analysis family.

The score is a queue-prioritization tool, not a probability of profit. Publish factor contributions and methodology version. The system must be allowed to return no qualifying candidates.

## 7. Historical testing requirements

- Point-in-time data only; no future disclosure or revised data leakage.
- Include delisted/suspended instruments where appropriate to avoid survivorship bias.
- Model price limits, queues, halts, spreads, fees, taxes, slippage and non-fills.
- Distinguish theoretical signal price from achievable execution.
- Evaluate walk-forward and out-of-sample periods.
- Report sample size, uncertainty, drawdown, tail outcomes and regime sensitivity.
- Compare with simple baselines and no-trade.
- Preserve failed hypotheses and false alerts.

## 8. Alert design

Alert only on meaningful state transitions or material evidence changes. Each alert should show:
- instrument and research case;
- what changed and when;
- latest data timestamp and freshness;
- condition observed;
- evidence for and against;
- key risks and invalidation;
- link to full research case.

Provide user-controlled watchlists, alert thresholds and quiet hours. Do not create urgency or imply an obligation to trade.

## 9. Release gates

Do not release this capability as a paid public feature until:
1. data rights and reliability are documented;
2. point-in-time history and quality controls pass;
3. backtest and execution assumptions are independently reviewed;
4. false-alert rate and latency meet predeclared thresholds;
5. customer use and willingness to pay are demonstrated;
6. the exact wording, ranking and delivery model are legally reviewed.

## 10. Relationship to roadmap

The initial Portfolio Intelligence demo remains the recommended first commercial validation because it can deliver a useful recurring workflow without beginning with personalized security recommendations. The Opportunity Research Workbench is the next major product track. Its technical research can proceed in parallel in a sandbox, but public release is gated by validation and legal clearance.
