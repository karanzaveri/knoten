with summary as (
    select customer_id, min(placed_at_utc) as acquired, count(*) as orders,
           sum(contribution_margin_eur) as margin_eur
    from {{ ref('fct_orders_unit_economics') }} group by 1
)
select s.customer_id,s.acquired,s.orders,s.margin_eur,
       case when s.orders=1 then 'Single' when s.margin_eur<0 then 'Loss-making repeat' else 'Repeat' end as segment,
       case when s.acquired + interval '28 days' <= timestamp '2026-10-19 00:00:00'
            then max(case when f.placed_at_utc>s.acquired and f.placed_at_utc<s.acquired + interval '28 days' then 1 else 0 end)
       end as retained_28,
       s.margin_eur / s.orders * 6 as six_order_value_eur
from summary s join {{ ref('fct_orders_unit_economics') }} f using(customer_id)
group by 1,2,3,4
