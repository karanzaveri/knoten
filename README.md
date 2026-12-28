# Knoten · Running a delivery hub in Berlin

**Orders are running late. Do you call in more riders, change who takes the next order, or fix a delay at pickup?**

Extra riders cost money. Sending two orders with one rider can save a trip, but the second customer may wait longer. A report showing yesterday’s delays won’t tell you which choice would have worked better.

I built **Knoten** so a hub manager can replay the same shift with a different plan before spending money. A hub is the pickup point where riders collect orders. For each plan, the manager can see **how many customers got their order, how many got it on time and what the shift cost.**

[![Knoten — follow a Berlin delivery shift](docs/landing.jpg)](https://karanzaveri.github.io/knoten/)

[Open the interactive replay ↗](https://karanzaveri.github.io/knoten/) · [View the control tower](https://karanzaveri.github.io/knoten/?tone=night#home)

I used public Berlin streets, population records and weather data. I generated the orders and shifts so I could run the same day again under different rules. The results below are examples of decisions a team could test in its own hubs.

## During the shift · Where should the manager look first?

Nearly one in three evening orders is late or cancelled. Your team wants to bring in extra riders. **Where does the waiting start?**

Knoten tracks when each order was placed, prepared, assigned to a rider and delivered or cancelled. The manager can rewind a full day and compare it with the previous day or the same weekday a week earlier. Incident Review shows which order hours had the most late or cancelled deliveries. The replay counts repeated updates once and shows delayed updates only when they would have reached the team.

[![Operations overview with a Berlin map, recent orders and delivery status](docs/home.png)](https://karanzaveri.github.io/knoten/?tone=night#home)

One example is the dispatch incident on **Monday, 30 November 2026**. Across the five cities, **34% of orders placed between 5 PM and 9 PM with a known outcome at 11 PM were late or cancelled**. Those are Berlin local times. In the replay, which uses UTC, the report is at 22:00. The comparison uses the same hours on 23 November.

The central Berlin service zone accounted for about 720 more late or cancelled orders than expected at the previous week’s rate. Knoten calls this zone “Berlin Core.” It represents central-city demand in the model and does not correspond to the Mitte district alone.

I had deliberately delayed rider assignments in the central Berlin service zone to see if the review would find the right area. It did. On a real shift, the manager would still need to confirm the cause.

**Try a different day.** The public demo includes a Friday, two Sundays (one with observed rain in Berlin) and Christmas Day alongside the Monday incident. The local workbench lets you choose any two dates in the 24-month warehouse. Christmas orders are part of the generated warehouse and use its usual calendar and weather assumptions.

> **Manager’s next move**
>
> If riders are free while prepared orders sit unassigned, check the dispatch process. If everyone is out delivering and the queue keeps growing, test extra cover.

## At dispatch · Should one rider take two orders?

A rider is collecting an order in Friedrichshain. A second order at the same pickup point is nearly ready. The dispatcher has to decide whether to send the rider now or wait and deliver both.

My rule pairs orders when the second will be ready no more than three minutes after the first and the customers live within two kilometres of each other by road. Here’s one trip from the replay.

[![Courier 18 collects two orders in Friedrichshain and makes two deliveries on Berlin streets](docs/ride.svg)](https://karanzaveri.github.io/knoten/?tone=night#dispatch)

**Would this work across a whole shift?** I tested five ways to assign orders across 30 shifts. On each shift, all five rules faced the same 140 orders and 24 riders.

<a href="https://karanzaveri.github.io/knoten/#dispatch">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/dispatch-night.png">
    <img alt="Berlin courier routes alongside the five dispatch policies. Open the interactive comparison." src="docs/dispatch.png" width="100%">
  </picture>
</a>

### What changed when I switched the rule?

- **Send the nearest rider.** This rule ignores preparation time. About 50 of 140 orders went undelivered.
- **Pair nearby orders (batched).** Riders completed about 106 deliveries. The average loss fell by €369 compared with sending the nearest rider. Even this best financial result was a loss of €548 per shift.
- **Balance travel costs and late penalties (cost-optimized).** About six more customers got their orders on time than with pairing. But nearly four fewer got a delivery at all, and the shift lost another €9.23.

The chart shows averages across the 30 shifts. **On time** means delivered within 45 minutes, counting every order placed. **Contribution** is the money left after rider pay, travel costs and penalties for late or unfilled orders.

[![Five dispatch rules ranked by shift contribution. Batching has the smallest loss, cost-optimized dispatch leads on punctuality and SLA-aware completes the most orders.](docs/scorecard.svg)](https://karanzaveri.github.io/knoten/#dispatch)

The two remaining rules help explain the trade-off. **Earliest feasible** picks the rider expected to finish soonest. **SLA-aware** gives priority to orders at risk of missing the promised delivery time. It completed the most orders, yet fewer than four in ten arrived within 45 minutes.

> **What I’d test next**
>
> Try pairing orders at one busy pickup point. Compare similar evenings and track completed deliveries, on-time arrivals and paid overtime together. A higher on-time rate is a poor trade if more customers never receive their order.

## Before the next shift · How many riders should be on duty?

A spare rider at lunchtime does little for a queue that builds at dinner. I forecast orders by hour and area, then tested different four-hour shifts against the same busy and quiet days.

[![Hourly demand forecast for Berlin with a range for uncertainty](docs/forecast.png)](https://karanzaveri.github.io/knoten/?tone=night#forecast)

**Plan for demand.** In Berlin, copying last week’s orders for the same hour missed demand by about 12 orders per area per hour on average. Knoten’s forecast cut that to about 9. A planner can use the expected volume for the schedule and the high end of the range to decide when to arrange backup.

**Test the schedule.** With 10% more demand and 10% more staffing budget in the central Berlin service zone, scheduling 210 four-hour rider shifts instead of 191 lifted on-time delivery from 58% to 85%. Across 200 possible days, the plan improved earnings on average. In roughly one in ten scenarios, it left the team over €1,100 worse off.

**I’d test extra cover during the busiest hours with a spending limit.** This exercise covers a whole area for a day, separate from the 24-rider dispatch test.

## Beyond the shift · Two decisions that need finance at the table

### Should we sign a lease for a second hub?

A second location shortens some journeys, but rent is due even on quiet days. I compared potential sites using bicycle routes and where people live, keeping Mitte open in every comparison.

[![Bicycle delivery coverage from Mitte and Schöneberg](docs/hub.png)](https://karanzaveri.github.io/knoten/#hub)

**Schöneberg was the strongest candidate.** It raised the share of estimated demand within a 20-minute ride from 38% to 55%. At about 973 orders a day, each order would need to bring in €8.28 before network costs to break even. At €8, the two hubs would still lose about €269 a day.

**I’d shortlist Schöneberg and hold off on the lease.** The area manager can check whether enough customers live within reach. Finance can use the €8.28 target to negotiate rent or reject the site.

### Should the growth team repeat a €3 voucher campaign?

A discount can bring people back. It can also go to customers who would have returned at full price.

I randomly assigned 8,000 eligible customers to receive a €3 offer or join a comparison group. I followed both groups for 28 days, including people who never ordered.

**About four more customers in every 100 bought again**, but the offer reduced contribution by €0.92 per eligible customer. I’d stop the blanket offer and test a minimum basket value. Before another launch, I’d also agree with the hub manager how much extra demand the evening team could handle.

## What I built

[![Two data pipelines feed a Python API, the local workbench and the public snapshot](docs/architecture.svg)](https://karanzaveri.github.io/knoten/#architecture)

| Component | What it does for the team |
|:---|:---|
| **Order history and quality checks** | I brought orders, staffing and costs together and checked for missing or repeated records. The team can trace a number on the dashboard back to the events behind it. |
| **Berlin street model** | I connected 18,548 street links so dispatchers can compare actual road distances with straight-line estimates and follow each rider’s route. |
| **Shift replay and planner** | I rebuilt the sequence of events, then let teams change one decision at a time and compare the results under the same conditions. |
| **Evidence explorer** | I connected supported business questions to saved calculations and source records. An analyst can check how an answer was reached and see when the available evidence is insufficient. |

The planning data covers **24 months, 500,000 customers and 7,685,754 generated orders** across Berlin, Hamburg, Munich, Frankfurt and Cologne. The street replay and hub study focus on central Berlin.

I used Python for the simulations, DuckDB and dbt for data preparation and checks, and JavaScript for the interactive maps. The public site runs on saved results. The local version lets you rebuild the data and run further scenarios.

**Methods and source files** · [Dispatch rules](dispatch/README.md) · [Incident review](docs/control.md) · [Forecasts and staffing](docs/twin.md) · [Hub costs](network/README.md) · [Voucher experiment](docs/case.md) · [Population coverage](population/README.md) · [Data licences](market/README.md) · [Evidence checks](analyst/README.md) · [Deployment](docs/platform.md)

## Run Knoten locally

Use Python 3.11 from the repository root.

```bash
python run.py
```

Open [the local workbench](http://127.0.0.1:8530). Use `python run.py --full` for the five-city dataset or `python run.py --workbench` for the Streamlit workbench.

To preview the public edition with precomputed results, run `python build_site.py` followed by `python -m http.server 8080 --bind 127.0.0.1 --directory dist`. Open [the static build](http://127.0.0.1:8080/).

[Regression runs](https://github.com/karanzaveri/knoten/actions/workflows/ci.yml) · [Metric definitions](docs/metrics.md) · [Decision memo and German summary](docs/case.md)

Built by [Karan Zaveri](https://github.com/karanzaveri).
