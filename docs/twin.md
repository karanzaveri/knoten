# Network model card and local benchmark

## Scope and reproducibility

Run python run.py --full --build with Python 3.11 for the full warehouse or omit --full for demo. Activate .venv and run python check_twin.py and python verify.py. Launch streamlit run app_or_bi/dashboard.py. Restart the server after changing simulation code to clear cached plans.

December 2024 through November 2026 inclusive covers 17,520 UTC hours per zone and 175,200 zone hours. Each city has illustrative core and outer service zones. The existing Berlin Operations Map separately uses public postcode and district intersections. The Berlin DWD extract supplies available hours for both Berlin zones. All other weather and all customer, traffic, disruption and demand records are simulated. See [source attribution and licensing](status.md).

Seed 202612 drives city intensity, time-of-day peaks, weekends, winter uplift, shared lognormal demand shocks, rain exposure and four-hour incidents. Customer sampling is skewed within home zones. A high-value segment changes gross contribution and voucher propensity. Minutes include travel, handling and an overload penalty. Late deliveries incur €2.50 and higher refund risk. The historical ledger subtracts vouchers, refunds and late charges before hourly staffing at €18. Shift counts are pooled headcounts. No individual couriers are represented.

| Observed local run | Demo | Full |
|---|---:|---:|
| Customers | 10,000 | 500,000 |
| Orders | 191,966 | 7,685,754 |
| Generation and partition writes | 2.25 s | 7.19 s |
| Initial Parquet bytes | 4,941,965 | 80,871,063 |
| Three forecasting folds | 2.87 s | 3.52 s |

Full run had 499,983 distinct buyers. Windows build 26300, AMD64 family 25 model 68 stepping 1, 16 logical CPUs. DuckDB generator used four threads and a 2 GB engine limit. Generation timing excludes imports, verification scan, model fitting, dbt and installation. Single local measurements. Monthly files replace via temporary files. Rebuilding regenerates all months. Run one writer and publish a complete snapshot before refreshing readers.

## Forecast evaluation

Each rolling interval spans 168 hours with origins 10, 17 and 24 November 2026 at 00:00 UTC. Training expands up to the start of the preceding calibration week. Calendar, zone, prior-week volume and the trailing four same-hour weekly observations are available by forecast origin. The Poisson gradient booster uses 90 iterations without random validation splits. The calibration week's zone-level 90th percentile absolute error supplies symmetric bands clipped at zero. Coverage may drift under regime changes.

| Full test set | MAE | Previous-week MAE | Coverage |
|---|---:|---:|---:|
| Berlin | 9.41 | 11.94 | 92.96% |
| Hamburg | 8.11 | 10.50 | 92.16% |
| Munich | 7.84 | 10.03 | 91.47% |
| Frankfurt | 6.89 | 8.38 | 89.78% |
| Cologne | 6.87 | 8.69 | 92.16% |

Across 5,040 test hours, mean absolute error was 7.82 orders. WAPE equals total absolute error divided by total demand. Network WAPE was 15.15% versus 19.19% seasonal naive. Empirical coverage was 91.71%. Zone breakdowns are in Forecast quality. The three November folds limit seasonal generalization. Sparse demo WAPE was 65.56%.

## Capacity decision

The planner uses a held-out day's predicted arrivals. Its forward scenario ledger assumes €8 contribution per arrival, €5 per late order and €12 per outstanding order at midnight. These explicit stress-test prices differ from the historical ledger. Shocks combine Poisson arrivals, a common lognormal daily multiplier, 11–17 minute travel, extra disruption minutes and 5–9 minute service. A fluid queue tracks hourly net flow. The fraction crossing the 45-minute threshold approximates SLA misses under uniform arrivals. Empty opening queues, no cross-zone transfers, no breaks and no overnight carry limit operational interpretation.

Baseline shifts round up 0.38 times mean hourly forecast in each four-hour block. Greedy one-shift additions and removals maximize mean contribution on 60 draws subject to the budget and one courier minimum per block. A reduced budget forces removals first. The search can stop at a local optimum. A separate seed evaluates both plans on 200 common draws. The displayed range is a scenario distribution. For Berlin Core on 30 November, +10% demand, zero extra minutes and 110% budget, the plan changes 191 shifts to 210. Mean on-time delivery rises from 57.7% to 84.5%. The projected €2,482 gain has a 10th–90th percentile range of −€1,136 to +€7,198.

## Commercial and delivery checks

Two additional randomized populations of 20,000 each simulate four opportunities in 28 days, 85% offer exposure and different assumed demand responses. Flat €3 yielded −€1.95 and the €2 threshold policy yielded −€0.42 per assigned customer relative to their own controls. Separate populations and assumptions preclude direct causal ranking. The observed cohort table instead tracks the second purchase before day 28 among mature buyers, by first observed month.

Local checks passed for both generation modes, ledger sums, shift cost, 24 partitions, forecast windows, baseline comparisons, overload and travel sensitivity, trial allocation, all eight app pages and the default dashboard margin and SLA. Edge screenshots checked the full-scale KPI. Hosted CI and cloud execution remain unverified.

For deployment start with an estimated 4 vCPU, 8 GB RAM and 5 GB scratch volume. Profile peak memory before sizing production. Run offline builds in a private job, version the Parquet directory and publish read-only snapshots to the UI. Restrict storage to the service identity, keep synthetic IDs separate from any production identity store, use EU storage and authenticated TLS. See [deployment notes](status.md) for the separate dbt path.

