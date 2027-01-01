-- ABC analysis of a retailer's catalogue over its last 12 months of sales, refunds deducted.
create or replace table sales as
select distinct Invoice, upper(trim(StockCode)) as code, trim(Description) as description, Quantity, InvoiceDate, Price, CustomerID, Quantity * Price as amount
from 'data/retail.parquet' where Price > 0 and regexp_matches(upper(trim(StockCode)), '^[0-9]{5}[A-Z]{0,2}$');

-- Products launched in the last three months are left out, they have not had time to sell.
create or replace table product as
select code, mode(description) as description, sum(Quantity)::int as units, round(sum(amount), 2) as sales, count(distinct Invoice) as orders, max(InvoiceDate)::date as last_sale
from sales where InvoiceDate >= '2010-12-10' and code in (select code from sales group by 1 having min(InvoiceDate) < '2011-09-10')
group by 1 having sum(amount) > 0;

create or replace table abc as
select *, sum(sales) over (order by sales desc, code) / sum(sales) over () as cumulative,
       row_number() over (order by sales desc, code) as rank,
       case when cumulative - sales / sum(sales) over () < 0.80 then 'A'
            when cumulative - sales / sum(sales) over () < 0.99 then 'B'
            else 'C' end as class
from product order by rank;

create or replace view summary as
select class, count(*) as products, sum(sales) as sales, count(*) / sum(count(*)) over () as share_products, sum(sales) / sum(sum(sales)) over () as share_sales, median(orders) as orders
from abc group by 1 order by 1;
