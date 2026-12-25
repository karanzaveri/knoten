select *
from {{ ref('stg_courier_routes') }}
where delivered_at_utc is null or promised_at_utc is null
   or dispatched_at_utc is null or hour_utc is null
   or delivered_at_utc < dispatched_at_utc or promised_at_utc < dispatched_at_utc
   or sla_rate_eur is null or sla_rate_eur < 0 or sla_cap_eur is null or sla_cap_eur < 0
