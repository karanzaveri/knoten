create schema if not exists raw;
create or replace table raw.zones (zone_id varchar primary key, plz varchar, bezirk varchar, ortsteil varchar, station_id varchar);
create or replace table raw.order_events (
  row_id integer primary key, event_id varchar, order_id varchar, customer_id varchar,
  promo_id varchar, zone_id varchar, plz varchar, placed_at_utc timestamp,
  received_at_utc timestamp, revenue_eur decimal(18,2), variable_cost_eur decimal(18,2),
  voucher_face_eur decimal(18,2), partner_funding_eur decimal(18,2),
  voucher_reversal_eur decimal(18,2), refund_eur decimal(18,2)
);
create or replace table raw.clickstream (click_id varchar primary key, session_id varchar, order_id varchar, event_type varchar, event_at_utc timestamp);
create or replace table raw.courier_routes (
  order_id varchar primary key, route_id varchar, dispatched_at_utc timestamp,
  hour_utc timestamp, promised_at_utc timestamp, delivered_at_utc timestamp,
  courier_cost_eur decimal(18,2), sla_rate_eur decimal(18,2), sla_cap_eur decimal(18,2)
);
create or replace table raw.weather (station_id varchar, hour_utc timestamp, rain_mm decimal(8,2), provenance varchar, primary key(station_id,hour_utc));
create or replace table raw.traffic (zone_id varchar, hour_utc timestamp, delay_minutes integer, provenance varchar, primary key(zone_id,hour_utc));
create or replace table raw.tickets (ticket_id varchar primary key, order_id varchar, language varchar, synthetic_text varchar);
create table if not exists raw.ticket_labels (
  ticket_id varchar primary key, category varchar, model_id varchar, taxonomy_version varchar
);
