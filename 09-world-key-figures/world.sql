-- One query per country. Each returns (serie, x, y), the full data behind the chart.
-- SETUP
create view energy  as select * from read_csv('data/owid/energy-data.csv');
create view people  as select * from read_csv('data/world-population-prospects/data/population-indicators.csv');
create view tourism as select * from read_csv('data/tourist-arrivals/data/arrivals.csv') where source = 'demand';
create view rockets as select * from read_csv('data/orbital-launches/data/orbital-launches-by-state.csv');
create view capex   as select * from read_csv('data/bigtech-capex/data/bigtech-capex-annual.csv');
create view mines   as
with p as (select m.commodity, m.country, m.value from read_csv('data/world-mineral-production/data/mineral-statistics.csv') m
           join read_csv('data/world-mineral-production/data/leading-producers.csv') l on l.commodity = m.commodity and l.headline and replace(m.detail, ': rounded', '') = l.detail
           where m.year = 2025 and m.measure = 'Production' and m.value is not null),
     w as (select commodity, max(value) as world from p where country = 'World total' group by 1),
     s as (select commodity, sum(value) as listed from p where country <> 'World total' group by 1)
select p.commodity, p.country, 100 * p.value / greatest(w.world, s.listed) as share
from p join w using (commodity) join s using (commodity) where p.country not in ('World total', 'Other countries');

-- FRA
select country as serie, country as x, nuclear_share_elec as y
from energy
where year = 2025 and population > 1e6 and nuclear_share_elec > 0
order by y desc limit 8;

-- DEU
select unnest(['Renewables', 'Nuclear']) as serie, year as x,
       unnest([renewables_share_elec, nuclear_share_elec]) as y
from energy
where country = 'Germany' and year >= 2000
order by serie desc, x;

-- GBR
select country as serie, year as x, coal_share_elec as y
from energy
where country in ('United Kingdom', 'Germany', 'Poland') and year >= 2000
order by country = 'United Kingdom' desc, serie, x;

-- ESP
select country as serie, year as x, arrivals / 1e6 as y
from tourism
where country in ('Spain', 'Italy', 'Türkiye') and visitor_type = 'overnight' and year >= 2012
order by country = 'Spain' desc, serie, x;

-- ITA
select unnest(['Births', 'Deaths']) as serie, year as x, unnest([births, deaths]) / 1e3 as y
from people
where iso3 = 'ITA' and year between 1960 and 2025
order by serie desc, x;

-- CHE
select location as serie, year as x,
       100.0 * population / first_value(population) over (partition by location order by year) - 100 as y
from people
where iso3 in ('CHE', 'FRA', 'DEU', 'ITA') and year between 2000 and 2025
order by iso3 = 'CHE' desc, serie, x;

-- DNK
select country as serie, country as x, wind_share_elec as y
from energy
where year = 2025 and population > 1e6 and wind_share_elec > 0
order by y desc limit 8;

-- USA
select 'Alphabet, Amazon, Meta, Microsoft' as serie, year as x,
       sum(capex_usd) / 1e9 / (case when year = 2026 then 273 else 365 end) as y   -- 2026 stops at 30 September
from capex
group by year order by year;

-- BRA
select country as serie, country as x, share_of_world_percent as y
from read_csv('data/coffee-production/data/summary.csv')
order by y desc limit 7;

-- CHL
select country as serie, country as x, share as y
from mines where commodity = 'Copper'
order by y desc limit 7;

-- CHN
select 'Solar power in China' as serie, year as x, solar_electricity as y from energy where country = 'China' and year >= 2010
union all
select 'All electricity in France', year, electricity_generation from energy where country = 'France' and year >= 2010
order by serie desc, x;

-- JPN
select country as serie, year as x, arrivals / 1e6 as y
from tourism
where country = 'Japan' and visitor_type = 'all' and year >= 2012
order by x;

-- KOR
select location as serie, year as x, population / 1e6 as y
from people
where iso3 = 'KOR' and year between 1960 and 2100
order by x;

-- IND
select location as serie, location as x, 100.0 * births / (select births from people where location = 'World' and year = 2025) as y
from people
where loc_type = 'Country/Area' and year = 2025
order by y desc limit 7;

-- PAK
select country as serie, year as x, solar_share_elec as y
from energy
where country in ('Pakistan', 'India', 'World') and year >= 2012
order by country = 'Pakistan' desc, serie, x;

-- IDN
select country as serie, country as x, share as y
from mines where commodity = 'Nickel'
order by y desc limit 7;

-- QAT
select country as serie, country as x, share as y
from mines where commodity = 'Helium'
order by y desc limit 6;

-- MAR
select country as serie, country as x,
       100.0 * max(arrivals) filter (year = 2025) / max(arrivals) filter (year = 2019) - 100 as y
from tourism
where country in ('Morocco', 'Japan', 'Türkiye', 'Portugal', 'Spain', 'Italy', 'United States')
  and visitor_type = (case when country = 'Japan' then 'all' else 'overnight' end)
group by country having y is not null order by y desc;

-- CIV
select country as serie, country as x, share_of_world_percent as y
from read_csv('data/cocoa-production/data/summary.csv')
order by y desc limit 7;

-- NGA
select location as serie, year as x, births / 1e6 as y
from people
where location in ('Nigeria', 'Europe') and year between 1960 and 2025
order by location = 'Nigeria' desc, x;

-- COD
select country as serie, country as x, share as y
from mines where commodity = 'Cobalt'
order by y desc limit 7;

-- NZL
select state_name as serie, year as x, successes as y
from rockets
where state_name in ('New Zealand', 'Russia') and year >= 2017
order by state_name = 'New Zealand' desc, x;

-- PRT
select unnest(['Renewables', 'Coal']) as serie, year as x, unnest([renewables_share_elec, coal_share_elec]) as y
from energy
where country = 'Portugal' and year >= 2000
order by serie desc, x;

-- AUS
select country as serie, country as x, share as y
from mines where commodity = 'Lithium'
order by y desc limit 7;
