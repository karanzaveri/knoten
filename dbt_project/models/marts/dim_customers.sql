select customer_id, min(placed_at_utc) as first_observed_order_at_utc
from {{ ref('stg_orders') }}
group by customer_id
