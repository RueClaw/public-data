# Monte (monad-xyz/monte)

**Repo:** https://github.com/monad-xyz/monte
**Website:** https://www.monte.trade/
**License:** Apache-2.0; commercial modification/reuse permitted subject to license, change notices, attribution and any applicable NOTICE requirements. Dependencies and market-data rights remain separate.
**Reviewed:** 2026-12-09 (UTC)
**Revision:** `7061f36da8a496addadcd2304dc55b6f1d4002da` (commit dated 2026-12-09); scope: README, license, manifests, CI, research quickstart/sampling, simulator and queue implementation, strategy risk state, live controls, startup recovery, key loading and operating documentation.
**Verification:** Static inspection only. No source programs, tests, installers, trading connections or demos were executed; no accounts, credentials, trades, funding or paid services were used. Anonymous website and GitHub access verified.
**Stack:** Rust 1.95 / edition 2024; Python 3.10+ configuration and research; Avro/Zstandard archives; NATS; PostgreSQL catalog; browser viewers.
**What it is:** An integrated market-microstructure research, replay, market-making and live-execution framework for engineers, not a ready-made wealth-growth strategy.

---

## Verdict

⚠️ **Interesting — strong paper-research candidate, not evidence of profitable edge or a live deployment recommendation.** Monte has unusually concrete queue, timing, order-state and startup-safety engineering. Its fixtures, example returns and passing software checks do not establish robust net profitability, and several important protections require explicit configuration and external operational controls.

The useful near-term action is a credential-free, offline evaluation plan with frozen rules and untouched forward data. Do not promote the quickstart result, or a shadow run that never produces fills, into a claim of executable alpha.

## What It Is

Monte records venue streams into 15-minute Avro segments, replays them through a Rust market-data engine and signal graph, and feeds the same strategy/actor/order-manager path into simulation or live execution. Python produces configurations, fits valuations and analyzes outputs. Actors such as Quoter and Aggressor convert a valuation into order intentions; they are execution mechanisms, not intrinsically profitable strategies. [E1]

Coverage is deliberately asymmetric: a listed market-data venue is not necessarily executable or simulatable. At this revision, Databento equities and Uniswap pool data are research inputs, not supported order-book simulation targets. The queue-model dispatcher also declines CDC, KuCoin and Upbit. Website breadth must not be read as equivalent implementation depth across every market. [E2]

## Stack

| Layer | Technology and role |
|---|---|
| Core | Rust workspace: feeds, signals, engine, actors, strategy, execution, simulator, venues and runtime |
| Research | Python deterministic JSON configuration; standard-library quickstart; optional NumPy/pandas/SciPy/scikit-learn/notebooks |
| Data | Avro/Zstandard segments, live NATS stream, PostgreSQL metadata catalog |
| Operations | Recorders, deployment tooling, browser LiveViewer and Data Dashboard; production host setup targets Debian/Ubuntu |
| Credentials | Local environment/secrets file and venue-specific signing/API adapters; not a hosted custody service |

## Key Features and Findings

### 1. Simulation is substantive, but “queue-accurate” needs qualification

Order-by-order sources attach simulated orders behind named real orders. Level feeds instead estimate quantity ahead; unidentified cancellations are apportioned using `(ahead / level)^k`, default `k=2`. The implementation also recognizes recent joining sizes within 1%, accounts for book-before-trade timing, and uses venue-specific heuristics. These are useful explicit models, not observations of hidden queue position. [E2, E3]

Crossing orders consume visible depth at resting prices; already-consumed liquidity is tracked, and trade-through fills share a quantity budget. This is considerably better than filling every touched limit in a candle backtest. But historical market data does not react to the hypothetical strategy: endogenous impact, competitors adapting, hidden liquidity and an altered future book are not established by replay. Size/capacity and adverse-selection stress tests remain mandatory. [E3]

A particularly consequential heuristic exempts Lighter orders already canceling/modifying from certain book-crossing fills. Documentation motivates it with a 2026-11-25 MON observation. That is a source-reported calibration example, not independent validation across dates, products and account types. Refit queue/latency assumptions only on calibration data, then lock them for evaluation. [E3]

### 2. Fees exist; complete trading economics are not proven

The standard simulation spec resolves maker/taker defaults by venue, with explicit overrides. The lower-level simulator constructor starts with zero fees, so a custom harness must wire fees itself. The defaults are dated assumptions: Lighter selects Premium rates despite a zero-fee but delayed Standard tier; Coinbase includes a comment that its own fee page could not be read. Match the actual market, account tier and permission constraints rather than silently accepting defaults. [E4]

Gas support is narrower than generic “on-chain cost modeling”: the checked resolver accepts configured gas entries only for KURU2 direct order entry. It uses call limits and specified/default gas prices, with MON valued at an ending mark or a fixed price. No gas entry means no such charge. The fill-model page even retains an introductory “no gas” statement while its later section describes opt-in gas; implementation is the better guide here. [E4]

Visible-depth execution models spread/depth slippage, not a universal realistic slippage guarantee. No funding, borrow-interest or liquidation engine was identified in the inspected simulator/runtime-summary scope. Treat these costs and solvency constraints as unverified/externally required for derivatives, not as zero. Include cancel/replace costs where applicable, conversion, final liquidation of residual inventory and infrastructure costs in a net-return ledger.

### 3. The research guidance is good; the demo is not investment evidence

The project explicitly warns that bundled CEX/perp-DEX fixtures are synthetic CI data and must not be used to select features or estimate predictive power. Its research guidance calls for chronological splits, an embargo at least as long as the target horizon, multiple days, independent-window counts, sign stability and incremental lift over baselines. Those are sound starting principles; 100,000 overlapping rows or a few days still do not establish independent evidence across market regimes. [E5]

The quickstart uses a roughly 15-minute training window and subsequent 15-minute test, 2-second labels, and 400 ms submit/cancel latency. It prints **in-sample** R² and an out-of-sample simulation comparison, not an audited live return series. Importantly, static inspection did **not** substantiate a simplistic boundary-leak allegation: `LookaheadNode::instantiate` refuses time targets at or beyond sampling end, and fitting discards missing targets. Although train-end equals test-start, retained training labels are bounded before the test. The test warmup precedes trading and is not by itself future leakage. [E5, E6]

The remaining risks are methodological: repeated tuning against the same test window, feature selection on evaluation data, stale/cross-venue clock alignment, missing data and synthetic-fixture generalization. The reviewed example does not supply nested walk-forward selection, multiple-testing adjustment, robust confidence intervals, capacity analysis or independently audited live performance. Good engine parity reduces implementation drift; it cannot create statistical edge.

### 4. Timing controls are valuable and easy to misuse

Submit/cancel latency defaults can be zero; documentation correctly calls that an optimistic smoke test. Negative fill-notification offsets and venue-clock replay intentionally let the simulator process ahead of public strategy observations. The configuration validates request latency against that lookahead, while strategy signals remain on the public cursor. Do not call every internal lookahead leakage, but do audit clock provenance and delayed response assumptions. [E6]

Venue-time/negative-offset modes can load an entire run into memory, and the documented run-end receive cutoff can miss late-arriving final fills. Separately, live proposed on-chain blocks differ from finalized historical replay. Neither runtime parity nor deterministic replay eliminates these data/timing differences. [E6, E7]

### 5. Risk controls exist, but are not an independent kill switch

Strategy state includes reduction/stopped modes, invalid-mark handling and drawdown thresholds; fills are marked before actors run again. Position checks and actor inventory limits provide useful controls. However, zero drawdown thresholds disable those protections, and missing thresholds resolve to zero. PnL/high-water tracking begins anew at launch; UI changes are in-memory unless saved to configuration. A restart is not a persistent daily/account loss budget. [E8]

A stopped strategy and graceful cancellation are not guaranteed account flattening. Network failure, killed processes or an unavailable venue can leave orders exposed. Require an independent reconciliation/loss-limit process, exchange-side controls where supported, stale-feed and outage drills, and a tested manual recovery path before considering live funds. Do not infer a hard maximum monetary loss from a software threshold. [E7, E8]

## Architecture, Authority and Recovery

### Live authority is real, including “pre-checks”

Live mode defaults to Stopped, and the operator normally enables Normal through LiveViewer; an initial-mode flag can override that default. Shadow mode uses local acknowledgments and **never creates fills**, so it tests plumbing and decision behavior, not paper PnL or execution quality. Crucially, the documented live zero-message pre-check still loads secrets, locks the account, cancels resting orders and reads positions. It is not a harmless read-only validation. None of these live paths were invoked in this review. [E7]

LiveViewer defaults to loopback and supports read-only mode. Its HTTP handler applies origin checks and forwards `/strategy-control` commands, including mode/risk changes. The inspected handler has no independent user login/token gate, and missing Origin is accepted. Origin policy is not authentication: keep the viewer private, use read-only for observers and protect write access and NATS subjects with authenticated network/service boundaries. A public reverse proxy would change the trust boundary materially. [E9]

### Key custody is local, not low authority

`strategy_key.rs` reads a named environment variable into a string. Documentation recommends per-strategy secrets files with restrictive permissions and venue-specific keys; that is hygiene, not hardware isolation or a guarantee that keys cannot be extracted by a compromised process. Direct-chain keys and exchange API credentials have different scopes; on-chain account/relay delegation can separate trading from funds, but permissions must be checked at the venue. Use restricted trading-only permissions, no withdrawals where supported, isolated accounts, bounded capital and audited key handling before any later live decision. No key material was accessed for this review. [E7, E10]

### Recovery is better than “restart and assume flat,” not exactly-once finance

The shared startup policy cancels resting orders, re-reads the account and refuses persistent leftovers after up to three rounds. Position initialization reads real balances/positions, with a required spot baseline. Wallet/account locks are filesystem/process locks: they do not prove cross-host exclusivity against another machine or external trader. Some market-visibility limits are explicitly documented for KURU2. [E10]

Per-run logs and post-trade files improve auditability; the checked log writer flushes buffered data to the OS, not an explicitly fsynced transactional ledger. Telemetry can drop newest queued messages rather than stall trading. Do not equate dashboard state, CSV output or local locks with persistent, exactly-once accounting. The inspected startup recovery and adapter machinery are positive engineering, but continuous independent broker/exchange reconciliation and restart-spanning risk accounting were not established by this review. [E10, E11]

## Maturity and Verification

Anonymous GitHub metadata retrieved on 2026-12-09 reported 121 stars, 37 forks, 23 open items (GitHub count includes pull requests), last push `2026-12-09T08:00:26Z`, and no releases returned by the releases API. Package/workspace versions are 0.1.0. An open issue reports last-ULP macOS differences in a signal-sampling test: deterministic expectations still have platform qualifications. These are snapshots, not guarantees of quality. [E12]

The pinned commit’s public checks reported success for Rust clippy/profiling/doctests, Rust and Python tests, Python/JS/repository invariants, RustSec advisories and Socket Security. Workflow definitions and tests were inspected; **none were run independently here**. Passing those checks verifies reported software gates, not live exchange behavior, operational security or profitable returns. Review scope was targeted, not an exhaustive adapter audit or penetration test. [E12]

## Comparison

These are workflow alternatives, not newly audited recommendations:

| Option | Better reason to investigate | Monte tradeoff |
|---|---|---|
| [hftbacktest](https://github.com/nkaz001/hftbacktest) | Focused high-frequency queue/latency replay research | Monte packages recording, modeling, execution and operations together; compare identical data and fill assumptions |
| [NautilusTrader](https://github.com/nautechsystems/nautilus_trader) | Broader event-driven trading and adapter ecosystem | Monte is specifically strong in microstructure and its supported crypto/on-chain venues; adapters and risk semantics need venue-by-venue comparison |
| Simple chronological baseline/notebook | Low-complexity baseline and independent economic accounting | Cannot reproduce queues, but helps catch apparent sophistication that adds no net out-of-sample benefit |

A second engine is a cross-check, not independent market evidence if both use the same flawed data or optimistic assumptions.

## Self-Hosting Notes and Costs

There is no source-license fee and the bundled local workflow needs no account, database or paid data. That does not make credible research or production free. Expect CPU/RAM for replay and builds, retained raw archives, backup/storage/egress, recording hosts and monitoring. Optional scientific Python packages and the dashboard add dependency surfaces. Venue-time whole-run buffering particularly deserves memory sizing. [E1, E6]

Real-history coverage can require recording time, third-party data or chain backfill; Databento data has separate licensing/subscription considerations. Production may add RPC, low-latency placement, gas and exchange fees. The setup guide mentions an approximate $30/month server-auction example, explicitly subject to changing prices; this review did not verify that price and it is **not** an all-in budget. Data retention/redistribution rights and venue eligibility must be reviewed separately. No service purchase is recommended or authorized by this review. [E13]

## Practical Paper-Only Next Step

1. Freeze the reviewed revision, instrument/venue scope, target horizon, baseline, fee tier and acceptance criteria in a written experiment specification. Keep keys absent and order-entry networking unavailable. The quickstart can later demonstrate plumbing in an approved sandbox; its PnL must not count as evidence.
2. Obtain permissioned real chronological data spanning multiple regimes. Record provenance, gaps and receive/venue clock quality. Use train → validation → untouched test, purge label overlap and embargo each split; fit all normalization, feature selection and queue calibration only upstream of the test.
3. Compare a no-trade baseline and simple midpoint/imbalance baseline against the frozen strategy. Report independent windows, turnover, drawdown, inventory, executable liquidation cost and net PnL after all applicable fees/funding/borrow/gas. Stress latency tails, queue conservatism, smaller fill rates, outages and size. Reject benefits that disappear under modest adverse assumptions.
4. Only after a separate authorization, consider a credential-free live-feed observer/shadow check for signal parity. Because Monte shadow mode has no fills, use a separately validated paper-fill/replay evaluation for economics. Do not cross into live pre-checks, accounts, keys or capital merely to complete a tutorial.

**Go/no-go now:** worthwhile for an offline quant-engineering evaluation; **no-go for treating it as a proven wealth-growth bot or funding it based on the demo**.

## Evidence (Pinned Source)

All implementation links below use the exact reviewed revision, not moving `main`.

- **E1:** [README.md](https://github.com/monad-xyz/monte/blob/7061f36da8a496addadcd2304dc55b6f1d4002da/README.md); [Cargo.toml](https://github.com/monad-xyz/monte/blob/7061f36da8a496addadcd2304dc55b6f1d4002da/Cargo.toml); [pyproject.toml](https://github.com/monad-xyz/monte/blob/7061f36da8a496addadcd2304dc55b6f1d4002da/pyproject.toml); [LICENSE](https://github.com/monad-xyz/monte/blob/7061f36da8a496addadcd2304dc55b6f1d4002da/LICENSE)
- **E2:** [crates/simulator/src/simulator/level_queue.rs](https://github.com/monad-xyz/monte/blob/7061f36da8a496addadcd2304dc55b6f1d4002da/crates/simulator/src/simulator/level_queue.rs)
- **E3:** [crates/simulator/src/simulator.rs](https://github.com/monad-xyz/monte/blob/7061f36da8a496addadcd2304dc55b6f1d4002da/crates/simulator/src/simulator.rs); [crates/simulator/src/simulator/level_venue.rs](https://github.com/monad-xyz/monte/blob/7061f36da8a496addadcd2304dc55b6f1d4002da/crates/simulator/src/simulator/level_venue.rs); [docs/concepts/simulator-fill-model/level-venues.md](https://github.com/monad-xyz/monte/blob/7061f36da8a496addadcd2304dc55b6f1d4002da/docs/concepts/simulator-fill-model/level-venues.md)
- **E4:** [crates/venues/src/fees.rs](https://github.com/monad-xyz/monte/blob/7061f36da8a496addadcd2304dc55b6f1d4002da/crates/venues/src/fees.rs); [crates/runtime/src/strategy_simulation/spec.rs](https://github.com/monad-xyz/monte/blob/7061f36da8a496addadcd2304dc55b6f1d4002da/crates/runtime/src/strategy_simulation/spec.rs); [crates/runtime/src/strategy_simulation/gas.rs](https://github.com/monad-xyz/monte/blob/7061f36da8a496addadcd2304dc55b6f1d4002da/crates/runtime/src/strategy_simulation/gas.rs); [crates/simulator/src/config.rs](https://github.com/monad-xyz/monte/blob/7061f36da8a496addadcd2304dc55b6f1d4002da/crates/simulator/src/config.rs); [docs/concepts/simulator-fill-model/README.md](https://github.com/monad-xyz/monte/blob/7061f36da8a496addadcd2304dc55b6f1d4002da/docs/concepts/simulator-fill-model/README.md)
- **E5:** [docs/core-workflow/signal-research-best-practices.md](https://github.com/monad-xyz/monte/blob/7061f36da8a496addadcd2304dc55b6f1d4002da/docs/core-workflow/signal-research-best-practices.md); [examples/local_quickstart.py](https://github.com/monad-xyz/monte/blob/7061f36da8a496addadcd2304dc55b6f1d4002da/examples/local_quickstart.py); [docs/quickstart.md](https://github.com/monad-xyz/monte/blob/7061f36da8a496addadcd2304dc55b6f1d4002da/docs/quickstart.md)
- **E6:** [crates/signal_sampling/src/lookaheads.rs](https://github.com/monad-xyz/monte/blob/7061f36da8a496addadcd2304dc55b6f1d4002da/crates/signal_sampling/src/lookaheads.rs); [crates/signal_sampling/src/process.rs](https://github.com/monad-xyz/monte/blob/7061f36da8a496addadcd2304dc55b6f1d4002da/crates/signal_sampling/src/process.rs); [crates/runtime/src/strategy_simulation/lookahead.rs](https://github.com/monad-xyz/monte/blob/7061f36da8a496addadcd2304dc55b6f1d4002da/crates/runtime/src/strategy_simulation/lookahead.rs); [docs/concepts/execution-and-simulator-semantics.md](https://github.com/monad-xyz/monte/blob/7061f36da8a496addadcd2304dc55b6f1d4002da/docs/concepts/execution-and-simulator-semantics.md)
- **E7:** [docs/operations/live-strategies.md](https://github.com/monad-xyz/monte/blob/7061f36da8a496addadcd2304dc55b6f1d4002da/docs/operations/live-strategies.md)
- **E8:** [crates/strategy/src/state.rs](https://github.com/monad-xyz/monte/blob/7061f36da8a496addadcd2304dc55b6f1d4002da/crates/strategy/src/state.rs); [crates/strategy/src/runtime.rs](https://github.com/monad-xyz/monte/blob/7061f36da8a496addadcd2304dc55b6f1d4002da/crates/strategy/src/runtime.rs); [crates/strategy/src/engine.rs](https://github.com/monad-xyz/monte/blob/7061f36da8a496addadcd2304dc55b6f1d4002da/crates/strategy/src/engine.rs); [docs/concepts/strategies/README.md](https://github.com/monad-xyz/monte/blob/7061f36da8a496addadcd2304dc55b6f1d4002da/docs/concepts/strategies/README.md); [docs/architecture/prod-strategy-architecture.md](https://github.com/monad-xyz/monte/blob/7061f36da8a496addadcd2304dc55b6f1d4002da/docs/architecture/prod-strategy-architecture.md)
- **E9:** [crates/live_viewer/src/http.rs](https://github.com/monad-xyz/monte/blob/7061f36da8a496addadcd2304dc55b6f1d4002da/crates/live_viewer/src/http.rs); [crates/live_viewer/src/config.rs](https://github.com/monad-xyz/monte/blob/7061f36da8a496addadcd2304dc55b6f1d4002da/crates/live_viewer/src/config.rs); [crates/runtime/src/bot/strategy_control.rs](https://github.com/monad-xyz/monte/blob/7061f36da8a496addadcd2304dc55b6f1d4002da/crates/runtime/src/bot/strategy_control.rs)
- **E10:** [crates/venues/src/strategy_key.rs](https://github.com/monad-xyz/monte/blob/7061f36da8a496addadcd2304dc55b6f1d4002da/crates/venues/src/strategy_key.rs); [crates/venues/src/resting_at_startup.rs](https://github.com/monad-xyz/monte/blob/7061f36da8a496addadcd2304dc55b6f1d4002da/crates/venues/src/resting_at_startup.rs); [crates/runtime/src/venue_position.rs](https://github.com/monad-xyz/monte/blob/7061f36da8a496addadcd2304dc55b6f1d4002da/crates/runtime/src/venue_position.rs); [crates/runtime/src/wallet_lock.rs](https://github.com/monad-xyz/monte/blob/7061f36da8a496addadcd2304dc55b6f1d4002da/crates/runtime/src/wallet_lock.rs)
- **E11:** [crates/runtime/src/bot/strategy_control/log_file.rs](https://github.com/monad-xyz/monte/blob/7061f36da8a496addadcd2304dc55b6f1d4002da/crates/runtime/src/bot/strategy_control/log_file.rs); [crates/runtime/src/bot/strategy_control.rs](https://github.com/monad-xyz/monte/blob/7061f36da8a496addadcd2304dc55b6f1d4002da/crates/runtime/src/bot/strategy_control.rs)
- **E12:** [.github/workflows/tests.yml](https://github.com/monad-xyz/monte/blob/7061f36da8a496addadcd2304dc55b6f1d4002da/.github/workflows/tests.yml); [.github/workflows/advisories.yml](https://github.com/monad-xyz/monte/blob/7061f36da8a496addadcd2304dc55b6f1d4002da/.github/workflows/advisories.yml)
- **E13:** [docs/operations/production-setup.md](https://github.com/monad-xyz/monte/blob/7061f36da8a496addadcd2304dc55b6f1d4002da/docs/operations/production-setup.md); [docs/venues/market-data/databento.md](https://github.com/monad-xyz/monte/blob/7061f36da8a496addadcd2304dc55b6f1d4002da/docs/venues/market-data/databento.md)
- **Public metadata:** [repository API](https://api.github.com/repos/monad-xyz/monte), [releases](https://github.com/monad-xyz/monte/releases), [pinned checks](https://github.com/monad-xyz/monte/commit/7061f36da8a496addadcd2304dc55b6f1d4002da/checks), [issue #691](https://github.com/monad-xyz/monte/issues/691).

---

**Attribution:** Monad / monad-xyz contributors, [monad-xyz/monte](https://github.com/monad-xyz/monte), Apache-2.0. This review is independent analysis, not an endorsement, return promise or financial advice.
