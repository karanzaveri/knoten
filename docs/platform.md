# Knoten | Engineering and release record

## Decision and lineage

The primary interface uses browser-native Canvas, local fonts and plain JavaScript with a read-only Python service. This keeps the map offline and avoids a Node runtime in deployment. Streamlit remains available for the original twelve views, including detailed voucher tests, AI classification and finance reconciliation.

```mermaid
flowchart LR
  WFS[Berlin street and block records] --> Graph[Sparse road graph and cached paths]
  Graph --> MILP[Facility allocation]
  Eurostat --> Snapshot[Five-city profiles]
  Parquet[Monthly order partitions] --> Replay[DuckDB replay]
  Hours[Zone hours] --> Forecast[Three forecast folds]
  Forecast --> Policy[Queues and policy scenarios]
  Events[Berlin fixture] --> DBT[dbt validation and marts]
  DBT --> Answers[Approved bilingual queries]
  Answers --> API
  Policy --> API
  Replay --> API
  MILP --> API
  Snapshot --> UI[Knoten]
  API --> UI
```

The market register includes nine Eurostat extracts and five Berlin or DWD sources. Current coverage uses five German cities, with street routing in central Berlin. The postcode labels refer to representative road points. Catchment hexagons are proportional markers, not continuous isochrones. Route symbols illustrate progress along planned paths. Individual courier GPS traces are unavailable. The operational event feed is an independent replay. The API reports current-city totals from midnight through the selected minute. The incident comparison uses closed outcomes placed from 16:00 to 19:59.

## Read-only HTTP interface

GET /api/health returns status. GET /api/ops accepts city and minute (900–1439 UTC). GET /api/hub selects freely and /api/expansion requires Mitte. Both accept mode median, coverage or cost, k 1–3, minutes 10–40, vehicle bike or car, closure 0 or 1, stress 0–50. GET /api/forecast, /api/twin, /api/commercial, /api/policy, /api/causal and /api/customer accept a city and integer stress 0–50. Stress units appear in each view. GET /api/ask?q=orders selects from four static aggregate queries. Input never becomes SQL. The six-week Berlin ledger stays separate from the five-city replay.

Malformed parameters return JSON errors. Paths are bounded to 512 characters, with up to ten query fields and three concurrent API calculations. Cached analyses use bounded entry counts. Restart after refreshing snapshots. Restrict HTTP access to a TLS proxy with connection, request and IP rate limits. Avoid entering personal information into query strings. The optional model classifier in the workbench requires explicit activation.

## Verification record

- Python network tests reproduced 37.86% and 55.05% coverage for the fixed-site case. The network build includes 18,548 retained links, 69 weighted representatives and eight candidates. See network/README.md for movement assumptions and source licences.
- Both demo and full lab checks exercised low and high stress, forecast bands and interference. Registries in labs record input hashes, training windows and permutation importance.
- The API suite checked eight approved English/German questions, five abstentions, receipt time ordering, status totals, invalid requests and site selection. All eight queries returned the reference ledger values. Median local query time in one run was 60.6 ms. Zero paid inference calls. This small authored benchmark measures intent routing and numerical agreement. No independent human evaluation or semantic retrieval score is claimed.
- Edge exercised 16 custom views, switched facility objectives, applied the road closure, verified the Berlin order count and checked mobile width at 390 px and button text. Full WCAG conformance remains unverified. Run browser_check.py with Playwright and Edge installed and the server running. DEMO_URL overrides the localhost address. Run python test_platform.py, python -m labs.check and python -m network.test_network after the warehouse build.
- The control and twin documents contain separate timing and resource measurements. A bounded replay is appropriate for this demo. For an always-on deployment use a durable event log, partition by market and event date, enforce versioned contracts before accepting writes and propagate corrections through warehouse merges. The current service has no durable consumer offsets or external alert delivery.

## Deployment and cost

Run docker compose up --build on a Docker host for the demo. Port 8501 serves Knoten and port 8080 serves the earlier replay API. The default container runs as UID 10001. The build downloads Python dependencies and generates fixtures. The application serves local files and uses no paid services. CI runs Python checks and the manual packaging job exports the image. Docker engine execution, hosted CI, BigQuery and a public URL remain unverified. Use an approved EU runtime with idle shutdown and a hard replica limit. Start with 2 vCPU and 4 GB RAM and measure the application under load before downsizing.

[Render free service restrictions](https://render.com/docs/free) include idle spin-down and ephemeral storage. A cold start affects the first visit. [Hugging Face Spaces](https://huggingface.co/docs/hub/spaces-overview) documents compute and plan eligibility. A static host alone cannot execute the solver. No account or infrastructure was provisioned.

## Portfolio and interview notes

**Portfolio card** — Knoten · German last-mile intelligence. I combined five-city market data, a Berlin road graph and an order replay to evaluate dispatch incidents and expansion economics. Link the portfolio card to the deployed root with #hub or #home after publication.

**CV wording** — Built a five-market analytics platform over 7.69 million simulated orders, evaluated hourly forecasts across 5,040 held-out observations and optimized Berlin hub allocation over 18,548 public road links. Quantified a modeled 17.19 percentage-point accessibility gain and an €8.28 break-even threshold.

**Kurzfassung** — Bei festem Standort Mitte erreicht ein zweiter Standort in Schöneberg im Modell 55,05 % der berücksichtigten Bevölkerung innerhalb von 20 Minuten. Der tägliche Fehlbetrag sinkt auf rund 269 €. Vor der Anmietung würde ich prüfen, ob der Deckungsbeitrag vor Netzkosten mindestens 8,28 € je Bestellung erreicht.

Interview topics include the distinction between coverage and realized demand, the effect of fixing an incumbent hub, shared courier interference and comparing service rates under different promises. The location and commercial optimizers have separate objectives and assumptions. A common end-to-end solver, externally validated fleet speeds, live traffic, national-level postcode routing and cross-border coverage remain extensions.

## Sources and attribution

Data-specific publisher, version, licence and extraction details are in the interactive catalogue, market/README.md, network/README.md and docs/status.md. Inter and Lucide licence texts ship in web/font.txt and web/icons.txt. No project-wide software licence has been selected on the author's behalf.

Method references include [Abadie on donor feasibility](https://www.aeaweb.org/articles?id=10.1257%2Fjel.20191450), [Bojinov et al. on switchbacks](https://arxiv.org/abs/2009.00148) and [OSMnx routing implementations](https://github.com/gboeing/osmnx/blob/main/osmnx/routing.py). The offline network uses SciPy sparse paths on municipal road records. None of these references independently validates the operational coefficients.
