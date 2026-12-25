select row_id, event_id, order_id, received_at_utc, reason
from {{ ref('int_order_event_validation') }}
where reason is not null
