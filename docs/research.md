# Six operating decisions | Knoten

[Public product](https://karanzaveri.github.io/knoten/) · [Code](https://github.com/karanzaveri/knoten) · [Methods](platform.md)

I used public Berlin geography and weather to construct a controlled test environment. Each case answers a separate management question. The figures describe model outputs or randomized simulations. None measures results for an employer.

| Operating decision | Evidence | What I would do |
|---|---|---|
| [Hub location](../network/README.md) | Retaining Mitte and adding Schöneberg raises modeled 20-minute coverage by 17.19 points across 1,945,847 represented residents. At €8 per order the plan loses €269/day. | Test volume and lease terms against the €8.28 break-even point. |
| [Voucher incrementality](case.md) | In 8,000 mature assignments, the repeat rate rose 4.35 points and contribution fell €0.92 per eligible customer. The 95% interval was −€1.16 to −€0.69. | Stop the flat offer. Keep zero-order customers in the next randomized holdout. |
| [Courier staffing](twin.md) | Under 10% higher demand, paired scenarios project €2,482 higher mean contribution but €1,136 downside versus usual at the 10th percentile. | Pilot the shift mix with a loss cap. |
| [Dispatch](../dispatch/README.md) | Over 30 matched seeds, batching improved mean contribution by €369.43 versus nearest-first. Cost-aware assignment achieved 62.76% on-time versus 58.64% for batching. | Compare both on unseen shifts, stratified by merchant density. Measure all placed orders and paid overtime. |
| [Forecasts](../labs/README.md) | Over 5,040 zone-hours, weekly persistence scored 19.19% WAPE and the booster 15.15%. Marginal coverage was 91.71% for nominal 90% intervals. | Test more seasons and monitor absolute error during demand shocks. |
| [Incident response](control.md) | At 22:00 UTC, the five-city evening failure share rose 22.6 points versus the previous Monday. Berlin Core concentrated the injected dispatch delay. | Inspect handoff waits before revising prices. Check the same cohort again once all orders close. |

## Independent checks

Run python research.py to fetch [Beasley OR-Library pmed1 and pmedopt](https://people.brunel.ac.uk/~mastjjb/jeb/orlib/pmedinfo.html). Input files stay in memory. The 100-vertex, five-site case uses the last parallel edge, identical Dijkstra and Floyd–Warshall path distances, then a binary opening model with continuous allocation. Greedy opening scored 5,891 against 5,819 for both the solver and published optimum. This checks an uncapacitated benchmark. The Berlin formulation adds population weighting and capacity. Study the public [SciPy MILP interface](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.milp.html), [MIT routing challenge](https://routingchallenge.mit.edu/) and [meal delivery research](https://optimization-online.org/2018/04/6571/) for comparison. Different cost functions and routing units preclude direct fleet accuracy claims.

The [population audit](../population/README.md) reproduces the citywide register comparison and quantifies the 245-person residual. The [analyst benchmark](../analyst/README.md) distinguishes SQL-backed observations, randomized evidence and geographic projections.

## Build and hosting

The local dynamic service exposes GET /api/investigate?q=Next%20hub and the original API. It supports six bounded analytical workflows. To refresh after a full warehouse build run python -m dispatch.sim, python -m analyst.engine, python -m analyst.check, python publish_snapshot.py and python build_site.py. Stop any previous server before launching a refreshed local build.

GitHub Pages serves the static dist directory via the Pages workflow. The public edition uses the full replay in 15-minute increments, three demand shock settings, a 20-minute bicycle catchment with road closure toggle and archived evidence questions. It stores no user credentials or external model keys. Static files are public. Keep personal data and production extracts out of all exports. The full local app offers other vehicle modes, finer replay and solver controls. Test the deployment using python research_browser.py https://karanzaveri.github.io/knoten/ with Playwright and Edge. The hosted pipeline runs on standard Linux runners. Free Pages availability and usage limits are documented by [GitHub](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits).
