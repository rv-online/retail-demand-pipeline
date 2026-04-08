create table if not exists fact_orders (
    order_id text primary key,
    order_ts timestamp not null,
    order_date date not null,
    region text not null,
    product text not null,
    units integer not null,
    unit_price numeric(10, 2) not null,
    revenue numeric(12, 2) not null
);

create view if not exists daily_region_revenue as
select
    order_date,
    region,
    sum(revenue) as revenue
from fact_orders
group by 1, 2;
