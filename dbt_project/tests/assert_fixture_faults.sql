{% if var('fixture_assertions', false) %}
with expected as (
    select 'duplicate_order_webhook' as reason union all
    select 'missing_timestamp' union all
    select 'invalid_zone_plz' union all
    select 'invalid_voucher_funding'
), observed as (
    select reason, count(*) as failures from {{ ref('quarantine_invalid_events') }} group by reason
)
select coalesce(e.reason, o.reason) as reason
from expected e full outer join observed o on e.reason = o.reason
where e.reason is null or o.failures is null or o.failures <> 1
{% else %}
select 1 as failure where 1 = 0
{% endif %}
