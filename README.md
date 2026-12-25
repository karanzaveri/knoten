[![Knoten — German last-mile intelligence by Karan Zaveri](docs/cover.svg)](https://karanzaveri.github.io/knoten/)

# Decisions for a last-mile network

Knoten connects street-level dispatch, hub planning and order-level profitability in one Berlin operations workbench.

[Open the interactive site](https://karanzaveri.github.io/knoten/) · [Dispatch simulation](https://karanzaveri.github.io/knoten/#dispatch) · [Research laboratory](https://karanzaveri.github.io/knoten/#research) · [Six case studies](docs/research.md)

![Berlin courier simulation](docs/landing.png)

**Should couriers batch two orders?** I replayed 30 matched shifts with five dispatch rules. Batching improved mean contribution by €369.43 per shift versus nearest-first. It still lost €548.22 per shift. Cost matching achieved the highest on-time rate. I would test the two policies against each other on a fresh sample before rollout.

The public edition runs precomputed comparisons in the browser. The full local edition supports live warehouse analysis and additional solver settings. [Simulation rules](dispatch/README.md) · [Population reconciliation](population/README.md) · [Evidence agent](analyst/README.md)

I built Knoten to connect delivery operations, customer economics and expansion decisions. It is an independent portfolio project. Berlin roads, population, weather and Eurostat indicators come from public sources. Commercial records and event streams are synthetic. Financial results are scenario estimates.

![Knoten dispatch dashboard](docs/home.png)

## Where should Berlin open its next hub?

With Mitte fixed, **Schöneberg** is the lowest modeled cost choice among seven additional sites. The share of represented residents within a 20-minute bicycle trip increases from **37.86% to 55.05%**. The second site improves projected contribution by €1,152.91 a day, but leaves a €269.31 daily deficit at €8 contribution per order before network cost. I would test demand and secure at least €8.28 per order before signing a lease.

![Berlin two-site plan](docs/hub.png)

## Start the platform

Use Python 3.11 in the repository root. Run `python run.py` for the lightweight build or `python run.py --full` for 7.69 million orders. Open [Knoten](http://127.0.0.1:8530). Once built, launch directly with the project environment's `python platform_server.py`. Use `python run.py --workbench` for Streamlit.

Select **Guided demo** to choose a role-specific path. For the expansion case, open Hub optimizer, keep Mitte selected, compare one and two sites, then change the travel mode and close the central corridor.

[Road model](network/README.md) · [Market sources](market/README.md) · [Decision labs](labs/README.md) · [API, verification and deployment](docs/platform.md)

## Operations case study

**Should Berlin raise delivery fees after a dispatch incident?** At 22:00 UTC, the full replay shows a 22.6 percentage-point rise in late or cancelled outcomes across five cities. The largest concentration is Berlin Core. The joint optimizer suggests a more profitable fee schedule, but projected repeat purchase falls 7.2 points. Restore dispatch capacity first and test pricing separately.

![Evening operations replay](docs/tower.png)

**Try it in 60 seconds.** Run `python run.py --full` for the published numbers or `python run.py` for the lightweight demo. In Control Tower, rewind to 17:00 and start playback. Open Incident Review and switch from driver to zone. Compare the staffing-only and joint plans in Policy Optimizer. In Causal Lab, toggle interference to see why an individual holdout can mislead.

[Decision model, API, benchmark and deployment](docs/control.md) · [Digital twin methods](docs/twin.md)

## Last-mile digital twin | Five German cities

**Should Berlin pay for more couriers on a high-demand day?** For Berlin Core on 30 November 2026, the full simulation projects that adding 19 four-hour shifts and changing their timing would raise on-time delivery from 57.7% to 84.5%. The plan costs €1,368 more and improves expected daily contribution by €2,482. Expected contribution remains negative at −€173. Pilot the shift mix before scaling. The downside scenario loses €1,136 against the usual schedule at the 10th percentile.

![Berlin capacity planning](docs/planner.png)

The full run generated **7,685,754 orders for 500,000 customers** across Berlin, Hamburg, Munich, Frankfurt and Cologne. The model achieved 15.15% WAPE against 19.19% for the previous-week baseline. All network activity is simulated.

![Forecast and held-out demand](docs/forecast.png)

Run **`python run.py --full`** for the measured case or **`python run.py`** for a smaller population. The full dataset takes precedence in the dashboard when both exist. Select the dataset in the sidebar. Run `python check_twin.py` inside the project environment to reconcile the partitions and validate capacity behavior.

[Model card, benchmark and deployment](docs/twin.md)

```mermaid
flowchart LR
  A[Demand, disruptions and weather] --> B[Zone hours]
  B --> C[Monthly order Parquet]
  C --> D[Buyer cohorts]
  B --> E[Rolling forecasts]
  E --> F[Queue simulation]
  F --> G[Shift search and holdout]
  G --> H[Streamlit]
  D --> H
  I[Randomized promotion trials] --> H
```

## Berlin commercial case

**Should Berlin expand a €3 voucher?** In a simulated randomized trial, customers placed 0.103 more orders each while 28-day contribution fell by **€0.92 per eligible customer**. Stop this offer and test a minimum basket threshold.

| 28-day outcome | Control · 4,033 | Offer · 3,967 | Difference |
| --- | ---: | ---: | ---: |
| Contribution per eligible customer | €4.71 | €3.79 | −€0.92 |
| Orders per eligible customer | 0.739 | 0.842 | +0.103 |
| Two or more orders | 16.14% | 20.49% | +4.35 pp |

All customer, courier, ticket and transaction records are synthetic. The trial is a separate simulation. The operations replay uses real Berlin boundaries, DWD precipitation and simulated delays.

## Run locally

From the repository root with Python 3.11 run **`python run.py`**. First run installs dependencies into .venv. Use `python run.py --installed` for offline replay. To build without starting Streamlit add `--build`. Use the project environment to run `python verify.py` after building.

## Explore the decision

1. **Executive Overview → Voucher Experiment Lab**. Inspect the confidence interval and change the eligible rollout size. At 10,000 customers the point estimate implies €9,204 less contribution over 28 days.
2. **Berlin Operations Map → Margin Explorer**. Switch between late delivery and margin on four service areas. Reconcile €2,056.50 booked contribution across 417 orders. Recovering half of €117 in repeated subsidies would add €58.50 if behavior held constant.
3. **Customer Retention → AI Support Intelligence → Data Reliability**. Inspect censored cohorts, review synthetic ticket errors and trace four rejected webhooks.

```mermaid
flowchart LR
  A[Order replay + DWD] --> B[DuckDB raw]
  C[Randomized simulation] --> B
  D[DE/EN classifier] --> B
  B --> E[dbt validation]
  E --> F[Quarantine]
  E --> G[Operations and cohorts]
  E --> H[28-day ITT]
  I[Berlin WFS intersections] --> J[Streamlit]
  G --> J
  F --> J
  H --> J
  G --> K[Weekly brief]
```

[Decision memo and German summary](docs/case.md) · [Data contracts](docs/metrics.md) · [Implementation, provenance and deployment](docs/status.md) · [Berlin hiring research](docs/strategy.md)

Local DuckDB is the verified path. Full snapshots simplify replay and audit. The operations mart updates changed rows incrementally while still scanning the current snapshot. Hosted CI and cloud deployment require external execution.
