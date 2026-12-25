select cast(date_trunc('week', placed_at_utc) as date) as week_start_utc,
       zone_id, count(*) as fulfilled_orders,
       sum(contribution_margin_eur) as contribution_margin_eur,
       avg(contribution_margin_eur) as contribution_margin_per_order_eur,
       sum(voucher_burn_eur) as voucher_burn_eur,
       sum(voucher_burn_eur) / nullif(sum(revenue_eur), 0) as voucher_burn_rate,
       sum(sla_breach_cost) as sla_breach_cost
from {{ ref('fct_orders_unit_economics') }}
group by 1, 2
