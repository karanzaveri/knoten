with base as (
    select e.*, case
        when e.event_id is null or e.order_id is null then 'missing_event_key'
        when e.placed_at_utc is null or e.received_at_utc is null then 'missing_timestamp'
        when e.received_at_utc < e.placed_at_utc then 'timestamp_sequence'
        when z.zone_id is null then 'invalid_zone_plz'
        when e.voucher_face_eur is null or e.partner_funding_eur is null
          or e.voucher_reversal_eur is null or e.voucher_face_eur < 0
          or e.partner_funding_eur < 0 or e.voucher_reversal_eur < 0
          or e.partner_funding_eur + e.voucher_reversal_eur > e.voucher_face_eur
          then 'invalid_voucher_funding'
    end as validation_error
    from {{ source('raw', 'order_events') }} e
    left join {{ source('raw', 'zones') }} z on e.zone_id = z.zone_id and e.plz = z.plz
), ranked as (
    select *, row_number() over (
        partition by order_id
        order by case when validation_error is null then 0 else 1 end,
                 received_at_utc, row_id
    ) as order_rank
    from base
)
select *, coalesce(validation_error, case when order_rank > 1 then 'duplicate_order_webhook' end) as reason
from ranked
