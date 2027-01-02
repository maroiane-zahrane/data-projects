# Maroiane Zahrane, data analyst

Nine business problems, solved with Power BI, Excel, SQL and Python. Eight of them use public data, the ERP migration uses an invented product file. Most are easier to browse on [my portfolio](https://maroiane-zahrane.github.io/data-projects/), in English and French.

<table>
<tr><td colspan="2" valign="top"><a href="10-erp-migration-audit"><img src="10-erp-migration-audit/assets/cover.png" alt="Cleaning a product file before an ERP migration"></a><br><b><a href="10-erp-migration-audit">Cleaning a product file before an ERP migration</a></b><br>95 records out of 150 blocked before they could reach the new ERP, with the correction to make for each.<br><sub>Power Query, Excel, Python, ERP, Data quality</sub></td></tr>
<tr><td width="50%" valign="top"><a href="05-sales-delivery-dashboard"><img src="05-sales-delivery-dashboard/assets/cover.png" alt="Sales and delivery dashboard"></a><br><b><a href="05-sales-delivery-dashboard">Sales and delivery dashboard</a></b><br>62% of customers whose parcel is late leave a bad review, against 9% when it arrives on time.<br><sub>Power BI, DAX, SQL</sub></td><td width="50%" valign="top"><a href="02-automated-financial-reporting"><img src="02-automated-financial-reporting/assets/cover.png" alt="Monthly report in one click"></a><br><b><a href="02-automated-financial-reporting">Monthly report in one click</a></b><br>2 seconds to turn one million rows of sales into a finished Excel report.<br><sub>Excel, VBA, SQL, Reporting</sub></td></tr>
<tr><td width="50%" valign="top"><a href="01-electronic-invoice-fraud"><img src="01-electronic-invoice-fraud/assets/cover.png" alt="Fake invoice detection"></a><br><b><a href="01-electronic-invoice-fraud">Fake invoice detection</a></b><br>98% of fake invoices blocked before payment, in a test with 108 fraud attempts.<br><sub>SQL, Python, ERP, Power BI</sub></td><td width="50%" valign="top"><a href="06-rfm-customer-value"><img src="06-rfm-customer-value/assets/cover.png" alt="Customers to win back before they leave"></a><br><b><a href="06-rfm-customer-value">Customers to win back before they leave</a></b><br>£247,000 of yearly purchases at risk, from 163 good customers spotted in time to call them back.<br><sub>SQL, Python, CRM, Data marketing</sub></td></tr>
<tr><td width="50%" valign="top"><a href="04-erp-duplicate-detection"><img src="04-erp-duplicate-detection/assets/cover.png" alt="Correcting inflated sales figures"></a><br><b><a href="04-erp-duplicate-detection">Correcting inflated sales figures</a></b><br>£380,000 of sales that did not exist, counted twice by mistake in a single month.<br><sub>SQL, Python, ERP, Data quality</sub></td><td width="50%" valign="top"><a href="07-stock-abc-analysis"><img src="07-stock-abc-analysis/assets/cover.png" alt="Best sellers and slow movers"></a><br><b><a href="07-stock-abc-analysis">Best sellers and slow movers</a></b><br>1 in 3 products barely sells. Together, they bring in just 1% of sales.<br><sub>Excel, SQL, ERP, Business analysis</sub></td></tr>
<tr><td width="50%" valign="top"><a href="08-campaign-call-targeting"><img src="08-campaign-call-targeting/assets/cover.png" alt="Who to call first in a sales campaign"></a><br><b><a href="08-campaign-call-targeting">Who to call first in a sales campaign</a></b><br>3 times more sales per call, when you start with the 10% of customers most likely to buy.<br><sub>SQL, Python, CRM, Data marketing</sub></td><td width="50%" valign="top"><a href="03-sensitive-data-masking"><img src="03-sensitive-data-masking/assets/cover.png" alt="Using AI without exposing customers"></a><br><b><a href="03-sensitive-data-masking">Using AI without exposing customers</a></b><br>0 leaks of customer bank details, across 167 documents prepared for an AI.<br><sub>Python, GDPR, Data security</sub></td></tr>
</table>

## 24 countries, 24 key figures

[One query and one chart per country](09-world-key-figures), on energy, population, tourism, mining and farming.

## Run the projects

Python 3.11 or later, and Git.

```
pip install -r requirements.txt
python download.py
```

`download.py` gets the public data, about 450 MB. Each project then runs on its own, with the command given in its folder. The sources and their licences are listed there too.

## Contact

maroiane.zahrane21@gmail.com, [LinkedIn](https://www.linkedin.com/in/maroiane-zahrane-0806b722b)
