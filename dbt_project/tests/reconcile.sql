select 1 where
(select sum(margin_eur) from {{ ref('districts') }}) <>
(select sum(margin_eur) from {{ ref('customers') }})
or (select count(distinct id) from {{ ref('experiment') }}) <>
(select count(*) from {{ source('raw','assignment') }} where eligible and ends<=date '2026-10-19')
or exists (select order_id from {{ ref('operations') }} group by order_id having count(*)<>1)
or exists (select * from {{ ref('vouchers') }} where voucher_face_eur<>partner_funding_eur+voucher_reversal_eur+voucher_burn_eur)
