# E-commerce Sales Analysis in SQL (Olist)

Seven SQL queries on real orders from Olist, a Brazilian online marketplace, with an Excel dashboard on top.

![Dashboard](outputs/dashboard.png)

## Questions and answers

| Question | Answer | Query |
|---|---|---|
| Can the data be trusted? | Sold value and paid value differ by only 0.013% on 96,478 delivered orders. | `01_data_checks.sql` |
| Is the business growing? | Revenue for Jan to Aug 2018 was 141% above Jan to Aug 2017. It peaked in Nov 2017 and was flat to slightly down from June 2018. | `02_monthly_sales.sql` |
| What sells best? | Health and beauty leads with 9.3% of revenue. The top 10 of 74 categories bring in 62%. | `03_top_categories.sql` |
| Do customers come back? | Rarely. Only 3.0% of 93,358 customers ordered more than once, and they brought in 5.5% of revenue. | `04_repeat_customers.sql` |
| Does late delivery hurt reviews? | Orders on time score 4.29 out of 5. Orders more than 7 days late score 1.70, and 79% of them get 1 or 2 stars. | `05_delivery_vs_reviews.sql` |
| Where are the customers? | São Paulo state brings in 38% of revenue. Rio de Janeiro is second, but 12.1% of its orders arrive late against 4.5% in São Paulo. | `06_states.sql` |
| How dependent is Olist on big sellers? | The top 10% of sellers bring in 67% of revenue. | `07_seller_concentration.sql` |

## What I would recommend

1. Fix late delivery first, starting with Rio de Janeiro: it is the second-largest state and has almost three times São Paulo's late rate.
2. Test a second-order offer, because 97% of customers buy only once.
3. Give the top 10% of sellers dedicated support, because losing a few would hurt revenue.

## Limits

- Late delivery and low reviews go together, but this data alone does not prove that one causes the other.
- Olist describes the data as a sample, so the totals are not the company's full sales.
- Repeat purchases can only be counted inside the period covered (Sep 2016 to Aug 2018 for delivered orders).

## How to run

```
pip install -r requirements.txt
python run_analysis.py
```

The script downloads the data from Olist's repository, loads it into a SQLite database, runs every file in `sql/`, and saves the results and the Excel dashboard in `outputs/`.

## SQL used

Joins across 7 tables, common table expressions (`WITH`), window functions (`LAG`, `RANK`, `NTILE`, `ROW_NUMBER`, running totals), `CASE` and date functions.

## Data

[olist/work-at-olist-data](https://github.com/olist/work-at-olist-data), published by Olist under the MIT licence.
