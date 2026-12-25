# Control tower | Decision record

## What the simulation supports

At 22:00 UTC on 30 November 2026, 4,522 closed evening outcomes showed a 34.0% late-or-cancelled rate, up 22.6 percentage points against 23 November. Contribution per outcome before staffing fell €0.66. Berlin Core accounted for about 720 excess failures under a current-volume comparison. The simulator adds 32 minutes to dispatch there and raises cancellations for orders placed from 16:00 through 19:59. The driver labels are known simulated causes. During real incident response they would need independent validation.

**Operational recommendation.** Restore dispatch in Berlin Core. Assess the staffing-only option while monitoring promise failures. The commercial optimizer describes a separate forward scenario using the same evening forecast. It does not estimate the effect of fixing this outage.

| Berlin evening scenario | Contribution | 10th percentile | Orders | On time | Repeat proxy |
|---|---:|---:|---:|---:|---:|
| Usual | −€255 | −€1,445 | 1,184 | 91.0% | 30.4% |
| Staffing only | −€162 | −€892 | 1,184 | 96.0% | 31.3% |
| Joint | €1,655 | €988 | 941 | 96.6% | 23.2% |

The joint policy raises gross fees from €2 to €4 and extends the outer promise to 60 minutes. The resulting on-time percentages measure different commitments. A randomized pilot should measure actual elapsed time and repeat behavior against a common benchmark. These are assumption-sensitive projections.

## Event contracts and detection

The monthly order partition joins hourly supply by zone and UTC timestamp. The replay derives placement, preparation, dispatch, delivery and cancellation events. Hourly availability messages represent pooled shift counts in zone-hours containing orders. Empty hours can retain the last reported supply. Placement minutes, merchant classes and customer segments use deterministic ID rules. Shift and transaction event keys are disjoint. A retry preserves the event key. The replay filters by receipt time, keeps the first receipt and reconstructs the latest known business state by event time. Late messages arrive 18 minutes after occurrence, versus 0–2 minutes normally. Rewinding recomputes from the same immutable log. This is a bounded in-memory replay of two historical dates.

Service review triggers when closed-outcome failure share rises more than five points or mean contribution drops more than €0.50. It is an operational rule with one comparator. Incomplete outcomes can bias early readings. The investigation ranks current volume × change in failure rate. Margin impact uses the same standardization. The baseline uses the corresponding prior slice, falling back to the prior network for new groups. Approximate normal 95% intervals assume independent observations. Shared incidents, sparse groups and overlapping dimensions weaken inference. Never sum across dimensions.

## Joint optimization

For each zone z choose exactly one candidate k using binary x[z,k]. SciPy MILP with HiGHS maximizes the sum of expected four-hour contributions times x over the discrete menu. Candidate choices combine integer staffing around the forecast heuristic, €2/3/4 gross fees, €0/1.50 subsidy per served order, €10/25 minimum baskets, 80/100% coverage and 45/60 minute promises. The voucher decision allocates by zone. Sum of shifts is capped at a configurable fraction of usual staffing. Coverage must sum to at least 1.8 across two zones. Expected on-time orders must reach 80% of volume, expected repeat equivalents 23%, and subsidies stay below €0.60 per original forecast order.

Hourly volume multiplies the forecast by coverage, a linear behavioral response and lognormal uncertainty. A fluid queue transforms average waiting time into a logistic miss probability. Margin includes basket contribution, net delivery fees, subsidies, fleet fuel, four paid hours per courier, missed promises and terminal backlog. Repeat is a simulated behavioral proxy. See app_or_bi/policy.py for coefficients. The existing shift heuristic is adapted to this four-hour menu using one-zone moves at fixed commercial terms. Training uses 250 common draws and reporting uses 250 independent draws. Expected constraints can fail on held-out draws. Optimality applies only to this menu and the assumed model.

## Causal laboratory

300 independent replications generate a direct effect of €1. Randomized contrasts assume exchangeability. CUPED uses the known pre-treatment slope 0.85, which would require historical estimation in practice. Difference-in-differences requires parallel untreated trends. A €0.60 differential trend shifted the mean estimate to €1.59. Paired switchbacks randomize block order and require stable demand within pairs and washout. Carryover lowered the estimate to €0.60. A €0.70 spillover to controls in a shared courier pool reduced the estimated direct effect to €0.28. Use independent geographic clusters or saturation designs to identify spillovers. Displayed quantiles describe the estimator distribution across simulations.

A separate T-learner fits two random forests on 4,000 randomized records. Among 1,000 unseen records, estimated uplift had €0.25 RMSE. The synthetic expected value of targeting positive predicted effects was €0.565 per eligible customer versus €0.232 for universal treatment. This evaluation relies on known counterfactuals and treatment overlap.

## German operating assumptions

- The general minimum wage effective 1 January 2026 was €13.90 gross per hour. The scenario defaults to an assumed €18 loaded hourly cost. Employer contributions, contractual rates, scheduling rules and special-day supplements require separate validation. [Federal government](https://www.bundesregierung.de/breg-de/service/fragen-und-antworten/mindestlohn-steigt-2391010)
- Sunday 29 November and Christmas Day 25 December 2026 default to closure. An explicit scenario override assumes lawful operations and an adjustable uplift. The holiday uses 125% of Monday volume. Scope covers these examples only. [Bundesbank calendar](https://www.bundesbank.de/resource/blob/749314/edbf269e7e236ff9dcf3e95dab122a0b/472B63F073F071307366337C94F8C870/feiertage-in-deutschland-1-data.pdf), [ArbZG §9](https://www.gesetze-im-internet.de/arbzg/__9.html), [§10 exceptions](https://www.gesetze-im-internet.de/arbzg/__10.html)
- The fee scenario uses gross divided by 1.19, with a 7% sensitivity setting. Actual tax classification depends on the transaction. [UStG §12](https://www.gesetze-im-internet.de/ustg_1980/__12.html)
- €1.75/litre, 3 km/order and 7.5 litres/100 km are illustrative. Berlin's 2023 resident motorized private mode share anchors a 22% sensitivity input across cities. Actual delivery fleet composition is unknown. [EU Weekly Oil Bulletin](https://energy.ec.europa.eu/data-and-analysis/weekly-oil-bulletin_en), [Berlin SrV 2023](https://www.berlin.de/sen/uvk/_assets/verkehr/verkehrsdaten/zahlen-und-fakten/mobilitaet-in-staedten-srv-2023/srv_2023_berlin_modal_split_je_bezirk.pdf)

## Verification and release

Run python run.py --build, then use the project environment to run python verify.py, python check_twin.py and python test_control.py. The last suite checks HTTP response and rejection paths, replay ordering and retries, terminal coverage, solver constraints and estimator behavior. Both dataset sizes passed locally. All 12 pages passed Streamlit AppTest. The full opening page was checked in Edge.

| Single local run | Demo | Full |
|---|---:|---:|
| Generated receipts across two dates | 2,939 | 105,086 |
| DuckDB read and join | 52 ms | 149 ms |
| Event generation | 112 ms | 409 ms |
| Snapshot reconstruction | 43 ms | 189 ms |
| Peak traced allocations during replay | 1.70 MB | 54.82 MB |
| Policy search and evaluation | 54 ms | 124 ms |

Timing includes allocation tracing for replay. Native engine memory, browser and whole-process RSS are outside the traced figures. Original full generation used 80.87 MB for 7.69 million orders plus customer and hourly Parquet files, about 10.5 bytes per order including those tables. See [hardware and generation details](twin.md).

Streamlit fragments provide a timed replay while preserving the original Python decision tools. A custom client would be worthwhile for persistent multi-user collaboration or high-frequency map streaming. The separate read-only API uses the same replay functions. Run python api.py with NETWORK_PATH=data/full or the default data/demo. GET /health and GET /v1/replay?minute=1320 use port 8080. The API exposes aggregate evidence and has no authentication. Keep it private behind an authenticated rate-limited gateway.

Docker Compose configuration validated locally. Docker Desktop's Linux engine was unavailable, so image build and container startup remain unverified. Run docker compose up --build on a Docker host. The image builds only demo data and runs verification during build. CI runs on changes. Manual workflow dispatch packages a compressed Docker image after tests. Hosted CI and external deployment are unverified. For a cloud demo, provision an approved EU container service, start with 2 vCPU and 4 GB RAM per demo replica, publish only the dashboard port behind TLS, configure WebSocket support and session affinity, cap replicas and disable public API access. Build-time synthetic fixtures require no model key. No cloud resources were provisioned.
