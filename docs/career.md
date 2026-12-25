# Knoten career and interview pack

[Open the interview lab](https://karanzaveri.github.io/knoten/#career) · [Six business cases](research.md) · [Engineering record](platform.md)

## Berlin role signals

This is a qualitative sample of employer-posted role descriptions and team material. Vacancy status can change. Interview prompts below are practice questions inferred from responsibilities.

| Employer and role | What to demonstrate | Knoten evidence |
|---|---|---|
| Delivery Hero · Consumer Product Analytics Engineer | Event modelling, dimensional design, SQL, trustworthy self-service | [dbt models](../dbt_project), [event and margin contracts](metrics.md) |
| Delivery Hero · Q-Commerce Store Operations Analyst | Operational performance, large-dataset SQL and stakeholder decisions | [Capacity case](twin.md), [incident replay](control.md) |
| Zalando · Senior Product Analyst | Experiment design, metric sensitivity, variance reduction, SQL and Python | [Voucher ITT](case.md), [causal workbench](../labs/README.md) |
| Zalando · Principal Product Analyst | Tracking, quasi-experiments and complex analytics pipelines | [Engineering record](platform.md), [causal stress cases](../labs/README.md) |
| Wolt · Analytics and Data Science team | Self-service analytics and optimization for delivery operations | [Dispatch policies](../dispatch/README.md), [evidence runner](../analyst/README.md) |

[Delivery Hero consumer product posting](https://careers.deliveryhero.com/job/senior-analytics-engineer-consumer-product-in-berlin-germany-jid-5884) · [Delivery Hero store operations posting](https://careers.deliveryhero.com/job/senior-data-analyst-q-commerce-store-operations-science-in-berlin-germany-jid-938) · [Zalando senior product posting](https://jobs.zalando.com/en/jobs/2725687-Senior-Product-Analyst-%28all-genders%29) · [Zalando principal posting](https://jobs.zalando.com/en/jobs/2724633) · [Wolt team](https://careers.wolt.com/en/teams/analytics-data-science)

Live employer-scale cloud orchestration and managed experimentation platforms are gaps in the portfolio evidence. Present DuckDB and dbt as the verified implementation. For a cloud design discussion, explain compute isolation, partition cost, schema change handling, and how to reconcile output with the local baseline. The employer journeys for other companies are domain-based interview practice.

## CV bullets by target role

- **Analytics engineering** · Built a DuckDB and dbt last-mile analytics platform with tested staging, quarantine and margin marts, alongside a reproducible 7.69M-order, five-city dataset and read-only public demo.
- **Product analytics** · Evaluated a randomized voucher simulation across 8,000 mature assignments. Measured +4.35 pp repeat purchase and −€0.92 contribution per eligible customer over 28 days.
- **Operations research** · Compared five dispatch policies across 30 paired shifts on a Berlin graph with 18,548 retained links, estimating a €369 per-shift contribution improvement for batching versus nearest-first.
- **Applied data science** · Backtested a demand model with rolling time splits, achieving 15.15% WAPE versus 19.19% for the previous-week baseline. Reproduced an independent OR-Library facility-location optimum.

## Portfolio and LinkedIn project entry

**Knoten · German Last-Mile Intelligence**

I built Knoten to work through the operating decisions behind a Berlin delivery network. The public demo lets you replay five dispatch policies on the street graph, investigate a margin or SLA incident, compare hub sites and trace an analytical answer back to its evidence. The engineering work spans DuckDB, dbt, Python, rolling forecast backtests, randomized experiments and constrained optimization. The business cases use reproducible scenarios grounded in public geography and weather.

[Live demo](https://karanzaveri.github.io/knoten/) · [Code](https://github.com/karanzaveri/knoten)

## Launch post draft

What happens if you give the same Berlin delivery shift to five different dispatch policies?

I built Knoten to test that. Across 30 matched simulation shifts, batching improved contribution by €369 per shift over nearest-first. It still lost money, and a different policy achieved the best on-time rate. That trade-off is what I wanted the project to make visible.

You can replay the couriers, inspect the assumptions and explore two other questions I worked through: where to add a hub, and when a voucher drives repeat purchase at the expense of contribution.

[Try Knoten](https://karanzaveri.github.io/knoten/)

## Recruiter outreach drafts

**Product analytics**

Hi [name], I’m exploring product analytics roles in Berlin and wanted to share Knoten, an independent project I built around delivery and marketplace decisions. The voucher case shows why I would stop an offer that increased repeat purchase by 4.35 points while reducing contribution per eligible customer. If that sort of experimentation work is relevant to your team, I’d be glad to talk. [Case and demo](https://karanzaveri.github.io/knoten/#career)

**Analytics engineering**

Hi [name], I’m interested in [role] and built Knoten to demonstrate my approach to event reliability, dimensional modelling and self-service analytics. The strongest walkthrough is the path from a delivery event to an auditable margin result. [Architecture and code](https://github.com/karanzaveri/knoten)

## Interview walkthroughs

**60 seconds**. I built Knoten to answer a straightforward question: what should a Berlin delivery network change before its next peak? I used public street data and reproducible delivery scenarios to compare dispatch policies across the same shifts. Batching improved modeled contribution by €369 per shift against nearest-first, but the operation remained loss-making. The project lets you follow that result back to the replay and then see how the decision changes when the SLA matters more. The same workbench covers voucher incrementality, forecasting and hub expansion.

**Five minutes**

1. 0:00–0:45. Show the business question and open the Berlin dispatch replay.
2. 0:45–2:00. Compare batching with nearest-first and discuss contribution versus SLA.
3. 2:00–3:00. Open the voucher result and explain why the denominator includes non-buyers.
4. 3:00–4:00. Trace one KPI through the warehouse and explain how retries affect it.
5. 4:00–5:00. Discuss what external validation would change your recommendation.

**30-minute technical interview**

| Time | Exhibit | Question to answer |
|---|---|---|
| 0–4 min | README and architecture | What decision does the platform support and which layer computes the result? |
| 4–9 min | dbt and incident review | How do grain, idempotency and event time affect reported margin? |
| 9–15 min | Dispatch and hub workbenches | Which objective and constraints change the recommended policy? |
| 15–20 min | Rolling forecast backtests | When are features available, and how do you check interval calibration? |
| 20–25 min | Voucher and interference labs | What is identified by the assignment design, and which assumption would break it? |
| 25–30 min | Research and source records | Which results transfer to another city and what would you validate first? |

## Technical FAQ

- **What does paired simulation buy you?** Evaluate two policies under the same underlying shift conditions, then estimate the distribution of within-shift differences.
- **Why keep zero-order customers in the voucher estimate?** Excluding them conditions on a post-assignment outcome and changes the estimand.
- **How do you prevent a join from inflating margin?** Declare grain and preaggregate child tables before joining them to the order spine. Assert key uniqueness and independently reconcile totals.
- **How would you validate routes externally?** Compare representative paths and travel-time distributions against independently observed trips, stratified by vehicle, time and zone.
- **Where does the public site compute results?** The public edition loads exported outputs and replays prepared scenarios locally. The Python workbench runs the warehouse queries and supports additional computation.
