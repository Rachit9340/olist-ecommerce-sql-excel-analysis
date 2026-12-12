# Olist E-Commerce: Delivery Performance, Customer Satisfaction & Growth (SQL + Excel)

## Business problem
Olist, a Brazilian online marketplace, grew rapidly in 2017-2018. Leadership wants to know **where growth is at risk**: does late delivery damage customer satisfaction, which regions and categories are weak, and are customers coming back?

![Dashboard summary](images/dashboard.jpg)

## Data
Real data: *Brazilian E-Commerce Public Dataset by Olist* (Kaggle, CC BY-NC-SA 4.0, for non-commercial use): about 100K orders, 2016-2018, 8 linked tables. Download from https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce and place the CSVs in `data/raw/` (not included in this repo because of size). Analysis window: Jan 2017 - Aug 2018 (full months), delivered orders only. Revenue = item price (freight excluded), in BRL.

## Repo structure
| Path | Contents |
|---|---|
| `sql/` | schema + indexes, data-quality checks and views, 11 analysis queries |
| `data/results/` | CSV output of each query |
| `images/dashboard.jpg` | one-page visual summary of the key results |
| `excel/Olist_Ecommerce_Analysis.xlsx` | formula-driven KPI, trend, state, delivery, payment sheets with charts |
| `make_dashboard_image.py` | script that renders the summary image from the query results |

## Method
1. **Validate (SQL):** checks found 775 orders with no items, 610 products with no category, 8 delivered orders with no delivery date and 555 orders with multiple reviews. These were handled in the model (see the model rules below).
2. **Model:** views `v_orders` and `v_items` keep delivered orders in the analysis window, average multiple reviews per order, and translate category names to English.
3. **Analyse:** CTEs, window functions (LAG, ROW_NUMBER, NTILE), Pareto, delivery-vs-review analysis and customer segmentation.
4. **Report:** Excel formulas reproduce the SQL totals exactly (96,203 orders, BRL 13.18M), and a summary image presents the key results.

## Key findings
- Revenue grew from BRL 0.11M (Jan 2017) to about BRL 0.9M a month in 2018, with a November 2017 peak (BRL 0.99M).
- **Late delivery is the biggest driver of bad reviews.** Orders arriving on time average 4.28 stars (9% rated 1-2). Orders 4-7 days late average 2.28 (62% rated 1-2), and 8+ days late average 1.72 (78%).
- Only 8% of orders are late, but delivery times and lateness vary a lot by region: São Paulo averages 8.7 days and 5.9% late, versus Bahia at 19.3 days and 14% late and Rio de Janeiro at 15.3 days and 13.5% late.
- **Retention is very low:** only 3.0% of customers ordered more than once. Customers whose first order was late repeated less (2.44% vs 3.05%).
- Revenue is highly concentrated in sellers: the top 20% of sellers generate 82% of revenue.
- Health & beauty, watches & gifts and bed/bath/table are the top categories; office furniture has the lowest reviews (3.51).
- 75.5% of orders are paid by credit card; boleto is 19.9%.

## Recommendations
1. Prioritise fixing delivery reliability in Rio de Janeiro and Bahia (high revenue, high late rate, lower reviews). Set more realistic delivery estimates there.
2. Add proactive communication or compensation for orders at risk of being more than 3 days late, since reviews fall sharply beyond that point.
3. Launch a post-purchase retention programme (follow-up offers, loyalty): 97% of customers never return.
4. Reduce dependency on top sellers with seller-quality monitoring, and review office furniture and bed/bath/table for product or packaging issues.

## Limitations
Observational data (late delivery correlates with, but may not be the only cause of, low reviews). No cost or margin data, so profitability can't be analysed. Customers are identified by `customer_unique_id`.

## How to reproduce
1. Download the CSVs from Kaggle into `data/raw/`.
2. `pip install pandas openpyxl matplotlib`
3. `python load_db.py` (creates the SQLite database), `python run_sql.py` (runs checks and all 11 queries), `python build_excel.py`, `python make_dashboard_image.py`.

Data credit: Olist and André Sionek (Kaggle), licence CC BY-NC-SA 4.0. This is an independent portfolio project.
