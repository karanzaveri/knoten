[![Knoten — German last-mile intelligence by Karan Zaveri, overlaid on Berlin street and hub routes](docs/cover.svg)](https://karanzaveri.github.io/knoten/)

# What should Berlin change before the next delivery peak?

Knoten is my workbench for deciding where to put couriers, when to batch orders, and whether a second hub or a voucher pays for itself. I built it around Berlin’s street network, with a five-city warehouse for forecasting and commercial analysis.

**[Open Knoten ↗](https://karanzaveri.github.io/knoten/)** · [Replay a shift](https://karanzaveri.github.io/knoten/#dispatch) · [Research lab](https://karanzaveri.github.io/knoten/#research) · [Case studies](docs/research.md)

[Employer demos, learning centre and interview exercises](https://karanzaveri.github.io/knoten/#career) · [Career materials](docs/career.md)

## 01 / Put five dispatch policies on the same streets

[![Knoten dispatch view showing courier movement and policy results](docs/dispatch.png)](https://karanzaveri.github.io/knoten/#dispatch)

Over 30 matched shifts, batching improved mean contribution by **€369 per shift** against nearest-courier dispatch. The paired 95% interval was **€355 to €384**. The batch policy still lost **€548 per shift**, and cost-optimized assignment had the highest on-time rate. The next comparison is batching versus cost-based assignment, with contribution and on-time delivery tracked together. [Simulation methods](dispatch/README.md)

## 02 / Follow the decisions

| Question | What the analysis found | Open the workbench |
| :--- | :--- | :--- |
| **Where should the second hub go?** | In the central Berlin study, adding Schöneberg raised modeled 20-minute bicycle coverage from **37.86% to 55.05%**. The network needed **€8.28** per order to break even. | [Hub optimizer](https://karanzaveri.github.io/knoten/#hub) |
| **Should we expand the €3 voucher?** | The randomized simulation lifted repeat purchase **4.35 pp** and reduced contribution **€0.92** per eligible customer over 28 days. | [Experiment write-up](docs/case.md) |
| **How much capacity should we add?** | In a Berlin Core peak scenario, a revised shift mix raised modeled on-time delivery from **57.7% to 84.5%**. The 10th-percentile outcome lost **€1,136** against the usual schedule. | [Staffing and uncertainty](docs/twin.md) |
| **Can we beat last week’s demand forecast?** | Rolling holdouts measured **15.15% WAPE** versus **19.19%** for the previous-week baseline. The nominal 90% interval covered **91.71%**. | [Forecast workbench](https://karanzaveri.github.io/knoten/#forecast) |
| **What drove the late-order spike?** | Berlin Core had the largest concentration of deterioration in the incident replay. Inspect the executed evidence before changing capacity or fees. | [Evidence explorer](https://karanzaveri.github.io/knoten/#assistant) |

## 03 / Trace the result back to its source

[![Knoten lineage from Berlin roads, resident blocks and order events through DuckDB, routing and statistical models to the local API and public snapshot](docs/architecture.svg)](https://karanzaveri.github.io/knoten/#architecture)

- **7,685,754 orders and 500,000 customers** across Berlin, Hamburg, Munich, Frankfurt and Cologne. [Generation and backtests](docs/twin.md)
- **18,548 retained street links** in the central Berlin routing graph. [Network and attribution](network/README.md)
- **5,819** reproduced for the published OR-Library p-median optimum. The experiment validates the solver on an independent test instance. [Benchmark methods](docs/research.md)
- **3,896,900 residents** in the citywide block layer. The earlier central hub study used **1,945,847** residents and keeps that denominator. [Population reconciliation](population/README.md)
- **12 supported questions and six abstentions** passed the offline evidence agent’s authored evaluation. [Queries and evaluation](analyst/README.md)

Berlin Detailnetz streets, official resident records, DWD weather and Eurostat indicators provide the public inputs. Customer, courier and commercial scenarios are generated for reproducible comparisons. Financial results describe the modeled decisions. The public edition serves exported outputs and an interactive replay. [Source register](market/README.md) · [API and deployment](docs/platform.md)

## Run Knoten locally

Use Python 3.11 from the repository root.

```bash
python run.py
```

Open [the local workbench](http://127.0.0.1:8530). Use `python run.py --full` for the five-city dataset or `python run.py --workbench` for the Streamlit workbench.

[Hosted regression run](https://github.com/karanzaveri/knoten/actions/runs/51788506409) · [Metric definitions](docs/metrics.md) · [Decision memo and German summary](docs/case.md)

Built by [Karan Zaveri](https://github.com/karanzaveri).
