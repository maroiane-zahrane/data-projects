-- One row per delivered order, with its amount, its delay against the promised date and the customer's rating.
create or replace table orders as
with review as (select order_id, min(review_score) as rating from read_csv_auto('data/olist/datasets/olist_order_reviews_dataset.csv') group by 1),
     item as (select order_id, sum(price) as sales from read_csv_auto('data/olist/datasets/olist_order_items_dataset.csv') group by 1)
select o.order_purchase_timestamp::date as ordered, c.customer_state as state, round(i.sales, 2) as sales,
       date_diff('day', o.order_purchase_timestamp::date, o.order_delivered_customer_date::date) as days_to_deliver,
       greatest(date_diff('day', o.order_estimated_delivery_date::date, o.order_delivered_customer_date::date), 0) as days_late, r.rating
from read_csv_auto('data/olist/datasets/olist_orders_dataset.csv') o
join read_csv_auto('data/olist/datasets/olist_customers_dataset.csv') c using (customer_id)
join item i using (order_id) left join review r using (order_id)
where o.order_status = 'delivered' and o.order_delivered_customer_date is not null;

-- A negative review is a rating of 1 or 2 stars out of 5.
create or replace view late_or_not as
select days_late > 0 as late, count(*) as orders, count(rating) as rated, avg((rating <= 2)::int) as negative, avg(rating) as rating
from orders group by 1;

create or replace view by_delay as
select least(days_late, 15) as days_late, count(rating) as rated, avg((rating <= 2)::int) as negative from orders group by 1 order by 1;

create or replace view by_state as
select state, count(*) as orders, sum(sales) as sales, avg((days_late > 0)::int) as late, avg((rating <= 2)::int) as negative
from orders group by 1 order by orders desc;

create or replace view by_month as
select date_trunc('month', ordered)::date as month, count(*) as orders, sum(sales) as sales, avg((days_late > 0)::int) as late, avg((rating <= 2)::int) as negative
from orders where ordered >= '2017-01-01' group by 1 order by 1;

create or replace view total as
select count(*) as orders, sum(sales) as sales, avg((days_late > 0)::int) as late, avg((rating <= 2)::int) as negative,
       sum((rating <= 2)::int) as negatives, sum((rating <= 2 and days_late > 0)::int) as negatives_late
from orders;

-- Bad reviews that on-time delivery would avoid: late orders are given the share of bad reviews seen on time.
create or replace view avoidable as
with share as (select avg((rating <= 2)::int) filter (days_late = 0) as on_time from orders)
select count(*) filter (rating <= 2) as negatives,
       count(*) filter (rating <= 2 and days_late > 0) as negatives_late,
       round(count(rating) filter (days_late > 0) * any_value(on_time)) as expected_if_on_time,
       (count(*) filter (rating <= 2 and days_late > 0) - count(rating) filter (days_late > 0) * any_value(on_time))
         / count(*) filter (rating <= 2) as avoidable_share
from orders, share;
