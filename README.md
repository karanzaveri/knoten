[![Knoten — follow a Berlin delivery shift](docs/landing.jpg)](https://karanzaveri.github.io/knoten/)

# Knoten · Berlin last-mile intelligence

**[Replay a shift ↗](https://karanzaveri.github.io/knoten/)**　 /　 [Control tower](https://karanzaveri.github.io/knoten/?tone=night#home)　 /　 [Dispatch](https://karanzaveri.github.io/knoten/#dispatch)　 /　 [Research](https://karanzaveri.github.io/knoten/#research)　 /　 [Run locally](#run-knoten-locally)

## Would you spend €9.23 to get six more orders there on time?

I built Knoten to put a price on that decision. I gave **24 couriers the same 140 orders** on Berlin’s street network, changed the dispatch rule and ran each policy across **30 matched shifts**.

Batching produced the smallest average loss. Switching to cost-optimized dispatch raised the on-time rate from **58.64% to 62.76%**. That works out to roughly six more on-time deliveries per shift for €9.23 less contribution. The catch? Fewer orders got delivered overall.

<a href="https://karanzaveri.github.io/knoten/#dispatch">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/dispatch-night.png">
    <img alt="Berlin courier routes alongside the five dispatch policies. Open the interactive comparison." src="docs/dispatch.png" width="100%">
  </picture>
</a>

[![Five dispatch rules ranked by shift contribution. Batching has the smallest loss, cost-optimized dispatch leads on punctuality and SLA-aware completes the most orders.](docs/scorecard.svg)](https://karanzaveri.github.io/knoten/#dispatch)

> **I’d pilot batching first.** It recovered €369.43 per shift versus nearest dispatch. I’d only switch to cost-optimized matching if it could also hold completed deliveries steady. The current trade costs 3.63 completed orders per shift.

<details>
<summary>Exact figures, definitions and evidence</summary>

| Dispatch rule | Delivered / 140 | On time | Shift contribution |
|:---|---:|---:|---:|
| Nearest available | 89.87 | 25.69% | −€917.64 |
| Earliest feasible | 102.27 | 57.38% | −€586.68 |
| **Batched** | 105.73 | 58.64% | **−€548.22** |
| Cost-optimized | 102.10 | **62.76%** | −€557.45 |
| SLA-aware | **106.03** | 37.76% | −€682.04 |

Delivered is the mean number of completed orders per shift. The on-time rate uses all 140 placed orders as the denominator, including cancellations.

[Paired 95% interval and assumptions](dispatch/README.md) · [Simulation code](dispatch/sim.py) · [Results and trip paths](dispatch/results.json)

[![Contribution and punctuality comparison](docs/shift-comparison.jpg)](https://karanzaveri.github.io/knoten/)

</details>

## Follow one batch through Friedrichshain

[![Courier 18 collects two orders and makes two drops on Berlin’s street network](docs/ride.svg)](https://karanzaveri.github.io/knoten/?tone=night#dispatch)

This accelerated trace follows courier 18 in the first batched replay. The rider reaches the pickup at minute 118.8 and the second customer at minute 149.7. The stops and waits come from the [recorded trip legs](dispatch/results.json). [Berlin Detailnetz and population credits](network/README.md)

## Take the next shift

| [Plan the network ↗](https://karanzaveri.github.io/knoten/#hub) | [Forecast demand ↗](https://karanzaveri.github.io/knoten/?tone=night#forecast) |
|:---|:---|
| [![Mitte and Schöneberg bicycle catchments](docs/hub.png)](https://karanzaveri.github.io/knoten/#hub) | [![Hourly demand and prediction intervals for Berlin](docs/forecast.png)](https://karanzaveri.github.io/knoten/?tone=night#forecast) |
| **Should we open Schöneberg?** The second hub raises 20-minute coverage from 37.86% to 55.05% in the central study. Break-even requires €8.28 per order. [Hub model](network/README.md) | **Can we beat last week?** The chart shows Berlin. Across all five cities, forecast error fell from 19.19% to 15.15% WAPE. The 90% interval covered 91.71% of observations. [Backtests](docs/twin.md) |

<details>
<summary><strong>Three more decisions · vouchers, staffing and incidents</strong></summary>

- **[Should we expand the €3 voucher?](docs/case.md)** Repeat purchase rose 4.35 percentage points in the randomized experiment. Contribution fell €0.92 per eligible customer over 28 days.
- **[Can staffing rescue the evening peak?](docs/twin.md)** Revised shifts raised Berlin Core punctuality from 57.7% to 84.5%. The 10th-percentile outcome lost €1,136 against the usual schedule.
- **[Where did service slip?](https://karanzaveri.github.io/knoten/#assistant)** Berlin Core showed the biggest deterioration in the incident replay. Inspect the evidence and SQL before changing capacity.

[![Knoten operations overview in Nachtschicht](docs/home.png)](https://karanzaveri.github.io/knoten/?tone=night#home)

</details>

## Under the hood

[![Two data pipelines feed a Python API, the local workbench and the public snapshot](docs/architecture.svg)](https://karanzaveri.github.io/knoten/#architecture)

**The Berlin experiment** uses [18,548 street links](network/README.md) and population-weighted stops. The central hub study covers 1,945,847 residents. The [citywide layer](population/README.md) represents 3,896,900.

**The five-city warehouse** covers 24 months, 500,000 customers and 7,685,754 generated orders across Berlin, Hamburg, Munich, Frankfurt and Cologne. It supports forecasts, staffing and commercial analysis. The courier experiment runs separately.

**Public inputs** include Berlin streets, resident blocks, DWD weather and Eurostat indicators. Customer activity, courier shifts and financial outcomes are modelled. GitHub Pages serves a precomputed snapshot. [Sources and licences](market/README.md) · [Deployment](docs/platform.md)

**Independent checks** include the [OR-Library p-median benchmark](docs/research.md), where the solver reproduced the published optimum of 5,819. The [offline analyst](analyst/README.md) passed 12 supported questions and six abstention tests.

## Run Knoten locally

Use Python 3.11 from the repository root.

```bash
python run.py
```

Open [the local workbench](http://127.0.0.1:8530). Use `python run.py --full` for the five-city dataset or `python run.py --workbench` for the Streamlit workbench.

To preview the public edition with precomputed results, run `python build_site.py` followed by `python -m http.server 8080 --bind 127.0.0.1 --directory dist`. Open [the static build](http://127.0.0.1:8080/).

[Regression runs](https://github.com/karanzaveri/knoten/actions/workflows/ci.yml) · [Metric definitions](docs/metrics.md) · [Decision memo and German summary](docs/case.md)

Built by [Karan Zaveri](https://github.com/karanzaveri).
