select order_id, route_id, dispatched_at_utc, hour_utc, promised_at_utc,
       delivered_at_utc, courier_cost_eur, sla_rate_eur, sla_cap_eur
from {{ source('raw', 'courier_routes') }}
