select a.id, a.arm, a.segment, a.exposed, a.assigned, a.ends,
       count(s.purchased) as orders, coalesce(sum(s.margin),0) as margin,
       case when count(s.purchased)>=2 then 1 else 0 end as repeat_purchase,
       max(case when s.late then 1 else 0 end) as late_customer
from {{ source('raw','assignment') }} a
left join {{ source('raw','trial_sales') }} s
  on a.id=s.id and s.purchased>=a.assigned and s.purchased<a.ends
where a.eligible and a.ends<=date '2026-10-19'
group by 1,2,3,4,5,6
