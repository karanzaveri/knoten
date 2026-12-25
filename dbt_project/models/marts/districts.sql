select bezirk, count(*) as orders, sum(contribution_margin_eur) as margin_eur,
       avg(contribution_margin_eur) as per_order, avg(late) as late_rate,
       sum(sla_breach_cost) as sla_eur, sum(refund_eur) as refunds_eur,
       sum(leakage_eur) as leakage_eur
from {{ ref('operations') }} group by 1
