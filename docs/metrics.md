# Metric contracts

Use EUR with VAT excluded for the operating margin ledger. The scenario is a first-party commerce operator. Marketplace reporting would use retained commissions and fees as the operator’s revenue and marketplace-specific variable costs.

| Metric | Definition and grain |
| --- | --- |
| contribution_margin_eur | One fulfilled order. Pre-platform-voucher recognized merchandise and fees − revenue refunds − variable non-courier costs − allocated courier cost − platform voucher burn − platform-borne SLA breach cost. Variable non-courier costs include the applicable COGS, pick/pack and payment costs. Refunds in this contract exclude voucher reversals and SLA compensation. Total contribution margin sums orders over the agreed recognition window. |
| voucher_burn_rate | Sum of (voucher face value − confirmed partner funding − platform voucher reversals) ÷ sum of pre-voucher, pre-refund recognized revenue over all included orders. Return NULL when the denominator is zero. Keep value as a ratio and format as a percentage. Use a ratio of sums for reporting. |
| sla_breach_cost | For each fulfilled order, min(contract cap, rate per late minute × max(0, ceil((delivered UTC − promised UTC) in seconds ÷ 60))). The fixture contract has no grace period. A production ledger adds chargeable exclusions, carrier reimbursements, policy version and actual settlement reconciliation. |
| data_reliability_score | 100 × (received webhook rows − distinct quarantined webhook rows) ÷ received webhook rows for the same ingestion scope. Includes retry rows in the denominator, each rejected row deducted once. NULL for empty scope. This is the order-webhook acceptance score. Track freshness, source coverage and reconciliation independently. |

Example. €25 recognized revenue, €2 refund, €10 non-courier variable cost, €5 courier cost, €4 voucher face, €1 partner funding, €0 reversal and 7 late minutes at €0.25 with a €4 cap yield €3 voucher burn, €1.75 SLA cost and €3.25 contribution margin. Voucher burn divided by €25 yields 12%.

Track suspected voucher leakage as the platform-funded amount on verified out-of-policy redemptions plus confirmed missing sponsor recoveries, deduplicated at redemption and reason priority. Implement a redemption ledger before using this as an operational metric. Report on-time fulfillment as on-time deliveries divided by eligible fulfilled orders, alongside separate cancellation and unfulfilled promise-breach metrics.
