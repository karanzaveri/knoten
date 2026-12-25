# Berlin evidence agent

After building the warehouse, run `python -m analyst.engine` from the repository root to regenerate six offline cards. Run `python -m analyst.check` to refresh the evaluation. The Python entry point is `analyst.engine.run(question)`. The agent selects one bounded workflow from English or German vocabulary and returns the canonical question, decision, provenance class, execution steps, chart keys and supporting rows. Check the canonical question before applying the answer. The vocabulary resolver cannot interpret arbitrary time filters or nested comparisons.

| Workflow | Evidence and inference |
|---|---|
| Margin | Aggregate six ledger components, reconcile the total and rank deductions. Repeat subsidy leakage already sits within voucher spend. |
| Delivery | Group by district, normalize costs and calculate the leading share. The sample represents four service areas. |
| Recovery | Sweep recovery from zero to 100% in quarter steps at constant demand. |
| Weather | Compare late shares for hourly DWD precipitation above zero versus dry observations. Separate missing hours. The order generator creates delays independently of observed rain, so a difference can occur without a causal effect. |
| Voucher | Retain all mature assigned customers, check 50/50 allocation and compute the offer-minus-control mean with a normal 95% interval from independent sample variances. |
| Hub | Hold Mitte open, solve one and two sites with the cost objective, and check lower-volume sensitivity using the cached Berlin graph. |

Five fixed SQL templates read aggregate rows only from analytics.operations or analytics.experiment using a read-only DuckDB connection. The facility workflow reads the bundled model. Query text is server-owned. Evidence comes from the Berlin replay, a separate voucher simulation or explicit planning assumptions.

The authored regression set includes six English and six German questions, one expected numerical anchor per answer and six unsupported or ambiguous requests. All 12 anchors, intent labels and evidence-shape checks passed. All six negative cases abstained. Median latency was 54.67 ms across mixed cold and cached calls, including a 2.25 s first hub solve. See evaluation.json for individual timings. This checks fixture consistency. No independent human quality study was conducted.

Optional CLI routing requires KNOTEN_ANALYST_MODEL and OPENAI_API_KEY. Run `python -m analyst.model "Which Berlin location should we consider?"` only with approved, non-sensitive text. It sends a truncated question and the public workflow descriptions to the Responses API. Only a fixed topic can be selected. The CLI has separate credentials and is disabled by default. No live model calls or external charges were incurred in evaluation.
