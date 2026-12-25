{{ config(materialized='incremental', unique_key='order_id',
          incremental_strategy='merge' if target.type=='bigquery' else 'delete+insert',
          post_hook="delete from {{ this }} where order_id not in (select order_id from {{ ref('fct_orders_unit_economics') }})") }}
select f.*, z.plz,z.bezirk,coalesce(v.leakage_eur,0) as leakage_eur,
       case when r.delivered_at_utc>r.promised_at_utc then 1 else 0 end as late
from {{ ref('fct_orders_unit_economics') }} f
join {{ ref('dim_berlin_zones') }} z using(zone_id)
join {{ ref('stg_courier_routes') }} r on f.order_id=r.order_id
left join {{ ref('vouchers') }} v on f.order_id=v.order_id
{% if is_incremental() %}
except distinct
select * from {{ this }}
{% endif %}
