select row_id, event_id, order_id, customer_id, promo_id, zone_id, plz, placed_at_utc,
       revenue_eur, variable_cost_eur, voucher_face_eur, partner_funding_eur,
       voucher_reversal_eur, refund_eur
from {{ ref('int_order_event_validation') }}
where reason is null
