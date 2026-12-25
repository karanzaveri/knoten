# What the Berlin coverage figure measures

The 69 planning points represent 1,945,847 residents in a central study window, or 49.93% of Berlin’s main-residence register. Applying the planner’s 20-minute percentage to all Berlin residents would overstate the area studied.

| Stage | Residents | Removed at this stage |
|---|---:|---:|
| Main residence register, 31 December 2024 | 3,897,145 | |
| All 26,426 published blocks and sub-blocks | 3,896,900 | 245 |
| 7,482 features returned by the geographic query | 2,039,384 | 1,857,516 |
| Populated polygons with centroid inside the window | 1,945,847 | 93,537 |
| 69 population-weighted points | 1,945,847 | 0 |

The official reference is the Berlin register of residents at their primary home. The same date’s census-based population update reports 3,685,265 under a different system. The Environmental Atlas describes confidentiality adjustments for small counts and register limitations. Its published block sum differs by 245 people, 0.0063% of the register total. The available documentation does not isolate a cause for that residual. We keep it explicit and do not scale up block counts. [Berlin-Brandenburg statistical report, p. 6](https://download.statistik-berlin-brandenburg.de/767e1e451c46feaf/b113bc178e46/SB_A01-05-00_2024h02_BE.pdf#page=6) · [Environmental Atlas 06.06, p. 3](https://www.berlin.de/umweltatlas/_assets/nutzung/einwohnerdichte/2024/de-texte/k606_2024.pdf#page=3)

The WFS bounding-box request returns intersecting features, including edge polygons with centroids outside. The routing pipeline accepts whole polygons by EPSG:4326 centroid in [13.30, 13.53) longitude and [52.46, 52.57) latitude. Its grid uses 0.025° longitude and 1/60° latitude bins. The audit reconstructs all bin weights from the citywide records, validates that the bounded query contains every selected feature and compares the complete sorted weight vector against network/map.json. Extending service conclusions to the outer districts would require a wider connected graph, additional candidates and a new capacity analysis.

## Reproduce

Run `python population/reconcile.py` from the repository root to verify the compressed snapshot against the published audit and planning points. Run `python population/reconcile.py --build` with the project environment to build from data/density_city.json and data/density.json, downloading absent layers. The snapshot pins the 2024 release and feature count. Investigate any revision before replacing the audit.

The compressed JSON rows contain WFS feature ID, ew2024, longitude and latitude of the calculated centroid and bounded-query membership. Original service URLs and reference dates are in [audit.json](audit.json). Attribution for the spatial extract and transformed centroids is Amt für Statistik Berlin-Brandenburg / Einwohnerdichte 2024 (Umweltatlas), [CC BY 3.0 DE](https://creativecommons.org/licenses/by/3.0/de/). Retrieved 25 December 2026.
