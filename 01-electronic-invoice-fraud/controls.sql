-- The official validator only checks the format. These controls use what the company knows: its suppliers, its orders and what it has already paid.

-- Supplier master: the bank account we have on file for each supplier
create or replace view supplier_master as
select seller, any_value(iban) as known_iban from approved group by seller having count(distinct iban) = 1;

-- Purchase orders: what was agreed, per invoice reference
create or replace view purchase_order as
select invoice_id, net as ordered_net from approved;

create or replace table verdict as
select i.invoice_id, i.kind, i.fault, i.seller, i.number, i.gross, i.official_ok,
       p.number is not null                                            as c1_already_booked,
       s.known_iban is not null and i.iban is distinct from s.known_iban as c2_bank_account_changed,
       abs(i.net - o.ordered_net) > 0.01 * abs(o.ordered_net)          as c3_differs_from_order,
       abs(i.net + i.vat - i.gross) > 0.02                             as c4_total_wrong,
       c1_already_booked or c2_bank_account_changed
         or coalesce(c3_differs_from_order, false) or coalesce(c4_total_wrong, false) as blocked
from incoming i
left join purchase_order  o using (invoice_id)
left join supplier_master s on s.seller = i.seller
left join approved        p on p.seller = i.seller and p.number = i.number and p.gross = i.gross;

create or replace table score as
select kind, fault, count(*) as n,
       sum((not official_ok)::int)            as stopped_by_validator,
       sum(blocked::int)                      as stopped_by_erp,
       sum((blocked or not official_ok)::int) as stopped_by_either,
       round(sum(gross) filter (blocked and official_ok), 0) as amount_saved
from verdict where kind <> 'clean' group by all;
