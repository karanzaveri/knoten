select cast(date_trunc('week',acquired) as date) as cohort, count(*) as customers,
       count(retained_28) as mature, avg(retained_28) as repeat_rate
from {{ ref('customers') }} group by 1
