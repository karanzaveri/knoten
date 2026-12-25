with tickets as (
    select order_id, count(*) as ticket_count, count(category) as classified_ticket_count
    from {{ ref('stg_support_tickets') }}
    group by order_id
), components as (
    select o.order_id, o.placed_at_utc, o.customer_id, o.promo_id, o.zone_id, r.route_id,
           o.revenue_eur, o.refund_eur, o.variable_cost_eur, r.courier_cost_eur,
           o.voucher_face_eur - o.partner_funding_eur - o.voucher_reversal_eur as voucher_burn_eur,
           least(r.sla_cap_eur, r.sla_rate_eur * {{ late_minutes('r.promised_at_utc', 'r.delivered_at_utc') }}) as sla_breach_cost,
           w.rain_mm, w.provenance as weather_provenance, tr.delay_minutes,
           tr.provenance as traffic_provenance, coalesce(t.ticket_count, 0) as ticket_count,
           coalesce(t.classified_ticket_count, 0) as classified_ticket_count
    from {{ ref('stg_orders') }} o
    join {{ ref('stg_courier_routes') }} r on o.order_id = r.order_id
    join {{ ref('dim_berlin_zones') }} z on o.zone_id = z.zone_id
    left join {{ ref('stg_berlin_weather') }} w on z.station_id = w.station_id and r.hour_utc = w.hour_utc
    left join {{ source('raw', 'traffic') }} tr on o.zone_id = tr.zone_id and r.hour_utc = tr.hour_utc
    left join tickets t on o.order_id = t.order_id
)
select *, cast(revenue_eur - refund_eur - variable_cost_eur - courier_cost_eur
               - voucher_burn_eur - sla_breach_cost as decimal(18,2)) as contribution_margin_eur
from components
