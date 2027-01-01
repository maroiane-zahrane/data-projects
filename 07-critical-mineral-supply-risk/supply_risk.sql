-- One row per critical mineral and country, then a stress test: what if one country stops exporting?
create or replace view raw as
select *, regexp_replace(detail, ': rounded$', '') as stage
from read_csv('data/world-mineral-production/data/mineral-statistics.csv')
where critical_mineral and measure = 'Production' and year = 2025 and value is not null;

create or replace view scope as                       -- one stage per commodity, as ranked by USGS
select commodity, detail as stage
from read_csv('data/world-mineral-production/data/leading-producers.csv') where critical_mineral and headline;

create or replace table share as
with p as (select r.commodity, r.country, r.value from raw r join scope s on r.commodity = s.commodity and r.stage = s.stage),
     w as (select commodity, max(value) as world from p where country = 'World total' group by 1),
     n as (select commodity, sum(value) as listed from p where country <> 'World total' group by 1)
select p.commodity, p.country, p.value, p.value / greatest(w.world, n.listed) as share
from p join w using (commodity) join n using (commodity) where p.country not in ('World total', 'Other countries');

create or replace table mineral_risk as
select commodity,
       arg_max(country, share)                       as leader,
       round(100 * max(share), 0)                    as leader_share,
       round(10000 * sum(share * share))             as hhi,          -- over 2,500 = highly concentrated
       1 - max(share)                                as left_if_leader_stops,
       count(*)                                      as producers
from share group by commodity order by leader_share desc;

create or replace table stress_test as                -- remove each country, count the minerals that lose half their supply
select country,
       count(*) filter (share > 0.50)                as lose_half,
       count(*) filter (share > 0.25)                as lose_a_quarter,
       count(*) filter (share > 0.05)                as supplies,
       string_agg(commodity, ', ' order by share desc) filter (share > 0.50) as which
from share group by country order by lose_half desc, lose_a_quarter desc;
