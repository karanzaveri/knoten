with redeemed as (
    select o.*, row_number() over(partition by customer_id,promo_id order by placed_at_utc, order_id) as redemption
    from {{ ref('stg_orders') }} o where promo_id is not null
)
select r.order_id, r.customer_id, r.promo_id, r.partner_funding_eur, r.voucher_face_eur,
       r.voucher_reversal_eur, f.voucher_burn_eur, r.redemption,
       case when redemption>1 then f.voucher_burn_eur else 0 end as leakage_eur
from redeemed r join {{ ref('fct_orders_unit_economics') }} f using(order_id)
