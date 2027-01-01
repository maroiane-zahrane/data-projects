-- RFM segmentation frozen on 10 December 2010, then checked against what customers REALLY bought over the next 12 months.
create or replace table sales as
select distinct Invoice, upper(trim(StockCode)) as code, Description, Quantity, InvoiceDate, Price, CustomerID as client, Country as country_name,
       Quantity*Price as amount, Invoice ilike 'C%' as is_refund
from source
where CustomerID is not null and Price > 0 and regexp_matches(upper(trim(StockCode)), '^[0-9]{5}[A-Z]{0,2}$|^DCGS|^PADS$|^SP1002$');

create or replace macro rfm(start_at, end_at) as table
select client, sum(amount) as total_value, count(distinct Invoice) filter (not is_refund) as frequency,
       date_diff('day', max(InvoiceDate) filter (not is_refund)::date, max(end_at)::date) as recency
from sales where InvoiceDate >= start_at and InvoiceDate < end_at group by client having count(*) filter (not is_refund) > 0;

create or replace macro segment(f, r) as case
  when f >= 6 and r <= 60 then '1 Champions' when f >= 3 and r <= 120 then '2 Regulars'
  when f >= 3 then '3 Slipping away' when r <= 120 then '4 Recent buyers' else '5 Dormant' end;
