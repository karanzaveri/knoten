with counts as (
    select (select count(*) from {{ source('raw', 'order_events') }}) as received_rows,
           (select count(*) from {{ ref('quarantine_invalid_events') }}) as rejected_rows
)
select *, round(100.0 * (received_rows - rejected_rows) / nullif(received_rows, 0), 2)
    as data_reliability_score
from counts
