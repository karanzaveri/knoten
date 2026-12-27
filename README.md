[![Knoten — Berlin last-mile intelligence. Open the interactive shift replay.](docs/landing.jpg)](https://karanzaveri.github.io/knoten/)

# Knoten · What does a faster delivery cost?

**Batching saved €369 per shift. The shift still lost €548.** I built Knoten to see where delivery speed and profitability pull in different directions. The Berlin replay puts five dispatch rules on the same streets with the same orders. The wider workbench covers staffing, hub locations, forecasts and voucher experiments across a five-city warehouse.

**[Open Knoten ↗](https://karanzaveri.github.io/knoten/)** · [Control tower](https://karanzaveri.github.io/knoten/#home) · [Compare dispatch rules](https://karanzaveri.github.io/knoten/#dispatch) · [Research lab](https://karanzaveri.github.io/knoten/#research) · [Case studies](docs/research.md)

## 01 / Put five dispatch policies on the same streets

[![Knoten dispatch view showing courier movement and policy results](docs/dispatch.png)](https://karanzaveri.github.io/knoten/#dispatch)

**Try it in 30 seconds.** Choose **Follow the shift** on the opening screen. Watch 24 couriers handle 140 orders, then switch from **Batched** to **Cost-optimized**. On-time delivery rises from **58.64% to 62.76%**. Scroll down to compare the cost of each rule, then select a row to replay it in the dispatch dashboard.

The map replays one shift. The figures summarize **30 matched modelled shifts** per policy. The €369 improvement compares batching with nearest-courier dispatch, with a paired 95% interval of **€355 to €384**. [Simulation methods](dispatch/README.md)

[![The Berlin dispatch comparison shows shift contribution alongside on-time delivery for three policies](docs/shift-comparison.jpg)](https://karanzaveri.github.io/knoten/)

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

To preview the public edition with precomputed results, run `python build_site.py` followed by `python -m http.server 8080 --bind 127.0.0.1 --directory dist`. Open [the static build](http://127.0.0.1:8080/).

[Regression runs](https://github.com/karanzaveri/knoten/actions/workflows/ci.yml) · [Metric definitions](docs/metrics.md) · [Decision memo and German summary](docs/case.md)

Built by [Karan Zaveri](https://github.com/karanzaveri).
