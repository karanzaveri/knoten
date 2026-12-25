select click_id, session_id, order_id, event_type, event_at_utc from {{ source('raw', 'clickstream') }}
