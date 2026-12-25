with outcomes as (
    select row_id from {{ ref('stg_orders') }}
    union all
    select row_id from {{ ref('quarantine_invalid_events') }}
)
select r.row_id
from {{ source('raw', 'order_events') }} r
left join outcomes o on r.row_id = o.row_id
group by r.row_id
having count(o.row_id) <> 1
