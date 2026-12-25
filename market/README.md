# German market comparison

Berlin had the largest resident population in the five-city sample on 1 January 2025, at 3,685,265. Munich had the highest 2024 population density at 4,828.6 residents/km². These figures support different market hypotheses. Berlin offers more potential households overall, while Munich merits investigation of short delivery routes. Route times, local acceptance and basket economics need separate measurement.

## Reproducible extracts

European Commission, Eurostat. Nine German city and regional extracts from the [dissemination service](https://ec.europa.eu/eurostat/web/user-guides/data-browser/api-data-access/api-introduction), retrieved 25 December 2026. Data reused under [Eurostat's acknowledgement policy](https://ec.europa.eu/eurostat/help/copyright-notice). The catalogue records exact query URLs, table titles, publisher revisions and retrieval dates. The snapshots preserve the full German five-city query results, including original flags, in JSON-stat.

From the repository root, `python market/build.py` reproduces both JSON outputs offline. For an intentional refresh, run `python market/fetch.py` and rebuild. Review the diff for retroactive revisions before publishing. The refresh checks publisher, schema, geography and dimensions. Each snapshot replaces its prior copy only after validation. The build looks up the five cities in source order using explicit IDs, checks for positive values, verifies percentage bounds and fails on missing selected values. Original coverage holes remain in the archived files. Catalogue missing counts include all periods and indicators, even those before a series began. The ten selected indicators are complete for each of five cities.

| Output | Reference year | Meaning |
|---|---:|---|
| population, median_age | 2025 | Residents on January 1 and median age in years |
| density | 2024 | Persons per square kilometre in the corresponding NUTS 3 territory |
| households, single_pct, children_pct | 2021 | Private households, one-person share and share with children under 18 |
| income_eur | 2019 | Median annual disposable household income, nominal euros, a historical purchasing-power proxy |
| bike_pct | 2016 | Percentage of work trips by bicycle |
| commuters | 2018 | Inbound commuters |
| jobs | 2024 | Employment by place of work |

The year field denotes population vintage. Do not assign that date to all fields. City and NUTS codes are aligned explicitly for Berlin, Hamburg, Munich, Cologne and Frankfurt am Main. Historical indicators provide aggregate context. They are unsuitable for assigning household attributes or personal offers. In particular, cycling mode share is an older mobility baseline. Indicator TT1079V reported an implausible 1,073,473 km of Berlin cycling infrastructure for 2022 and was excluded. Environment, enterprise and vital statistics extracts remain archived for review.

## Discovery log

These are research leads. Only materialized inputs are included in the interactive source catalogue. Check the original dataset's license and vintage before any new ingestion.

- [Regionaldatenbank Deutschland](https://www.destatis.de/ExterneLinks/DE/genesis-online-regional.html), [Federal Employment Agency commuter atlas](https://statistik.arbeitsagentur.de/DE/Navigation/Statistiken/Interaktive-Statistiken/Pendleratlas/Pendleratlas-Nav.html) and [Zensusatlas 2022 via GovData](https://www.govdata.de/suche/daten/zensusatlas-2022-bundesweite-kleinraumige-daten-100m-raster-der-amtlichen-statistik-zu-bevolker669e2) offer candidate local refinements. Eurostat supplied a consistent five-market schema.
- [Berlin counters](https://daten.berlin.de/datensaetze/radzahldaten-in-berlin), [traffic detection](https://daten.berlin.de/datensaetze/verkehrsdetektion-berlin), [EU catalogue mirror](https://data.europa.eu/data/datasets/3ba6ed3c-644a-4c4d-9838-cde959b00737), [Mobilithek](https://mobilithek.info/) and [VBB GTFS](https://mobilitydatabase.org/feeds/gtfs/mdb-3234) cover different modes and sensor locations. Historical courier travel times would require independent measurements.
- [BKG VG250](https://sg.geodatenzentrum.de/web_public/gdz/dokumentation/deu/vg250.pdf), [Copernicus Urban Atlas](https://land.copernicus.eu/en/products/urban-atlas?tab=datasets) and [GHS-POP](https://human-settlement.emergency.copernicus.eu/ghs_pop2023.php) provide different boundary, land-use and modeled density products. Avoid silently mixing reference years and grid resolutions.
- [CLLIB on Zenodo](https://zenodo.org/records/17303876), [LaDe delivery records](https://huggingface.co/datasets/Cainiao-AI/LaDe/tree/main/delivery), [MIT routing challenge](https://routingchallenge.mit.edu/) and [AWS's solution repository](https://github.com/aws-samples/amazon-sagemaker-amazon-routing-challenge-sol) are potential operations research comparisons. Their objectives and study geographies need alignment before benchmark claims.
- [Statistics Austria regional divisions](https://www.statistik.at/en/services/tools/regional-international-data/regional-information/regional-divisions) and [Swiss open data](https://opendata.swiss/en/) are potential DACH extensions. National boundary codes, currency and statistical definitions require harmonization before comparison.
