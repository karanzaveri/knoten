-- DuckDB reference DDL for the semantic contract.
-- dbt materializes the runnable relations in analytics, with dbt tests checking keys.
create schema if not exists star_contract;

create table star_contract.dim_berlin_zones (
    zone_id varchar primary key, plz varchar not null, bezirk varchar not null,
    ortsteil varchar not null, station_id varchar
);
create table star_contract.dim_customers (
    customer_id varchar primary key, first_observed_order_at_utc timestamp not null
);
create table star_contract.dim_promos (
    promo_id varchar primary key, promo_name varchar not null
);
create table star_contract.fct_orders_unit_economics (
    order_id varchar primary key, placed_at_utc timestamp not null,
    customer_id varchar not null references star_contract.dim_customers(customer_id),
    promo_id varchar references star_contract.dim_promos(promo_id),
    zone_id varchar not null references star_contract.dim_berlin_zones(zone_id),
    route_id varchar not null, revenue_eur decimal(18,2) not null,
    refund_eur decimal(18,2) not null, variable_cost_eur decimal(18,2) not null,
    courier_cost_eur decimal(18,2) not null, voucher_burn_eur decimal(18,2) not null,
    sla_breach_cost decimal(18,2) not null, rain_mm decimal(8,2),
    weather_provenance varchar, delay_minutes integer, traffic_provenance varchar,
    ticket_count bigint not null, classified_ticket_count bigint not null,
    contribution_margin_eur decimal(18,2) not null
);
