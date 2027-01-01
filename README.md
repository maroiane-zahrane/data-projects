# Maroiane Zahrane, data analyst

**Power BI dashboards, Excel VBA automation, data quality with SQL and Python.**

Eight problems that every company meets one day, and the solution I built for each, on public data.

<table>
<tr><td width="50%" valign="top"><a href="05-sales-delivery-dashboard"><img src="05-sales-delivery-dashboard/assets/cover.png" alt="Sales and delivery dashboard"></a><br><b><a href="05-sales-delivery-dashboard">Sales and delivery dashboard</a></b><br>62% of customers delivered late leave a bad review, against 9% of those delivered on time.<br><sub>Power BI, DAX, SQL</sub></td><td width="50%" valign="top"><a href="02-automated-financial-reporting"><img src="02-automated-financial-reporting/assets/cover.png" alt="Monthly report in one click"></a><br><b><a href="02-automated-financial-reporting">Monthly report in one click</a></b><br>2 seconds to turn one million rows of sales into a finished Excel report.<br><sub>Excel, VBA, SQL, Reporting</sub></td></tr>
<tr><td width="50%" valign="top"><a href="01-electronic-invoice-fraud"><img src="01-electronic-invoice-fraud/assets/cover.png" alt="Detection of fake invoices"></a><br><b><a href="01-electronic-invoice-fraud">Detection of fake invoices</a></b><br>98% of fake invoices blocked before payment, in a test with 108 fraud attempts.<br><sub>SQL, Python, ERP, Power BI</sub></td><td width="50%" valign="top"><a href="06-rfm-customer-value"><img src="06-rfm-customer-value/assets/cover.png" alt="Winning back customers before they leave"></a><br><b><a href="06-rfm-customer-value">Winning back customers before they leave</a></b><br>£247,000 of yearly purchases about to be lost, from 163 good customers spotted in time to call them back.<br><sub>SQL, Python, CRM, Data marketing</sub></td></tr>
<tr><td width="50%" valign="top"><a href="04-erp-duplicate-detection"><img src="04-erp-duplicate-detection/assets/cover.png" alt="Correction of inflated sales"></a><br><b><a href="04-erp-duplicate-detection">Correction of inflated sales</a></b><br>£380,000 of sales that did not exist, counted twice by mistake in a single month.<br><sub>SQL, Python, ERP, Data quality</sub></td><td width="50%" valign="top"><a href="07-stock-abc-analysis"><img src="07-stock-abc-analysis/assets/cover.png" alt="Products that sell and products that sleep"></a><br><b><a href="07-stock-abc-analysis">Products that sell and products that sleep</a></b><br>1 in 3 products hardly sells. Together, they bring in only 1% of sales.<br><sub>Excel, SQL, ERP, Business analysis</sub></td></tr>
<tr><td width="50%" valign="top"><a href="08-campaign-call-targeting"><img src="08-campaign-call-targeting/assets/cover.png" alt="Who to call first in a sales campaign"></a><br><b><a href="08-campaign-call-targeting">Who to call first in a sales campaign</a></b><br>3 times more sales per call, by starting with the 10% of customers most likely to buy.<br><sub>SQL, Python, CRM, Data marketing</sub></td><td width="50%" valign="top"><a href="03-sensitive-data-masking"><img src="03-sensitive-data-masking/assets/cover.png" alt="Using AI without exposing customers"></a><br><b><a href="03-sensitive-data-masking">Using AI without exposing customers</a></b><br>0 leaks of customer bank details, across 167 documents prepared for an AI.<br><sub>Python, GDPR, Data security</sub></td></tr>
</table>

## 22 countries, 22 key figures

[One SQL query, one dataset and one chart per country](09-world-key-figures), from UN, OECD, FAO, Ember and US Geological Survey data.

## Reproduce everything

```
pip install -r requirements.txt
python download.py
python 01-electronic-invoice-fraud/invoices.py
python 02-automated-financial-reporting/boardroom_report.py
python 02-automated-financial-reporting/prepare.py
python 03-sensitive-data-masking/masking.py
python 04-erp-duplicate-detection/audit.py
python 05-sales-delivery-dashboard/delivery.py
python 06-rfm-customer-value/customers.py
python 07-stock-abc-analysis/stock.py
python 08-campaign-call-targeting/campaign.py
python 09-world-key-figures/world.py
```

## Contact

maroiane.zahrane21@gmail.com, [LinkedIn](https://www.linkedin.com/in/maroiane-zahrane-0806b722b)

<sub>Not affiliated with the organisations named. Data keeps the licence of its source.</sub>
