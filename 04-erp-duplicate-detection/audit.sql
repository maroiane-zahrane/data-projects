-- Audit of a raw sales file, then construction of a golden record per product.
create or replace table raw_rows as
select row_number() over () as id, *, upper(trim(StockCode)) as code,
       nullif(upper(trim(regexp_replace(regexp_replace(Description, '[.,]+', ' ', 'g'), '\s+', ' ', 'g'))), '') as label
from source;

-- R1: strictly identical rows
create or replace table deduplicated as
select * exclude k from (
  select *, row_number() over (partition by Invoice, StockCode, Description, Quantity, InvoiceDate, Price, CustomerID, Country order by id) as k from raw_rows
) where k = 1;

-- R2: a valid product code is 5 digits + suffix, or the DCGS / PADS / SP ranges. The rest is fees, tests, gift vouchers.
create or replace table codes as
select code, regexp_matches(code, '^[0-9]{5}[A-Z]{0,2}$|^DCGS|^PADS$|^SP1002$') as is_product,
       count(distinct StockCode) as spellings, count(*) as row_count,
       sum(Quantity*Price) as sales
from deduplicated group by 1;

-- R3: a label is only credible if it was used to sell (price > 0). The rest is a stock comment typed in the wrong field.
create or replace table labels as
select code, label, count(*) as n, count(*) filter (Price > 0) as n_sold, min(InvoiceDate) as start_at, max(InvoiceDate) as end_at
from deduplicated where label is not null group by 1, 2;

-- Golden record: most frequent sales label, second label kept to measure divergence
create or replace table candidates as
select *, row_number() over (partition by code order by n_sold desc, end_at desc) as rank_no from labels where n_sold > 0;

create or replace table golden_record as
select c.code, a.label as chosen_label, b.label as second_label, a.n_sold as n1, b.n_sold as n2, c.spellings, c.row_count, c.sales,
       (select count(*) from labels l where l.code = c.code) as nb_labels,
       (select count(*) from labels l where l.code = c.code and n_sold = 0) as nb_notes,
       count(*) over (partition by a.label) as codes_same_label
from codes c left join candidates a on a.code = c.code and a.rank_no = 1 left join candidates b on b.code = c.code and b.rank_no = 2
where c.is_product;
