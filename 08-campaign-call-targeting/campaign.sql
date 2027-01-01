-- A bank called its customers to offer a savings account. Who is worth calling first?
-- Half of the calls are used to learn, the other half to check. The length of the call is never used, it is only known afterwards.
create or replace table calls as
select row_number() over () as id, age, job, contact, poutcome as last_campaign, (y = 'yes')::int as sale,
       case when age < 30 then 'under 30' when age >= 60 then '60 and over' else '30 to 59' end as age_group
from read_csv('data/bank/bank-additional-full.csv', delim = ';', header = true);

-- Share of sales per customer profile. Small groups are pulled towards the average, so that luck is not mistaken for a pattern.
create or replace table profile as
select last_campaign, contact, age_group, job, count(*) as calls, sum(sale) as sales,
       (sum(sale) + 20 * (select avg(sale) from calls where id % 2 = 1)) / (count(*) + 20) as score
from calls where id % 2 = 1 group by all;

create or replace table call_list as
select c.*, coalesce(p.score, (select avg(sale) from calls where id % 2 = 1)) as score,
       row_number() over (order by coalesce(p.score, 0.11) desc, c.id) as call_rank, count(*) over () as customers
from calls c left join profile p using (last_campaign, contact, age_group, job) where c.id % 2 = 0;
