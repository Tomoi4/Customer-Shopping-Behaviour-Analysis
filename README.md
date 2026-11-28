# Customer Shopping Behaviour Analysis

An analytics portfolio project using synthetic U.S. shopping records. The notebook explores and prepares the data, MySQL answers ten business questions, Power BI contains the tutorial-derived report, and Streamlit provides an independent interactive dashboard.

## Business problem and objectives

Retail analysts need to compare which products, customer groups, and locations account for recorded spending. This project builds a reproducible workflow to reconcile purchase records, define consistent KPIs, and explore differences by product, geography, purchase history, and promotion status.

| Layer | Tools and role |
| --- | --- |
| Preparation | Python, pandas, and JupyterLab for data checks, derived fields, and Matplotlib summaries |
| Database | MySQL 8, SQL, and PyMySQL for transactional reconciliation and analytical queries |
| Interactive reporting | Streamlit and Plotly for KPI cards, charts, applied filters, and local CSV export |
| BI reference | Power BI Desktop report based on the tutorial model |

The source CSV feeds the notebook and Streamlit through shared feature definitions. The reconciliation script loads missing source records into MySQL, where the SQL script calculates business summaries. The historical Power BI report is a separate tutorial-derived artifact.

![Streamlit overview with four baseline KPIs and aggregate revenue charts](docs/screenshots/streamlit-overview.png)

## Run locally

The verified environment is Anaconda Python 3.13.5 with Streamlit 1.45.1, pandas 2.2.3, and Plotly 5.24.1. Notebook and MySQL dependencies are also pinned in [requirements.txt](requirements.txt). From the project directory, use Python 3.13 in a project-specific environment. Install the pinned dependencies once for a fresh environment.

```powershell
python -m pip install -r requirements.txt
python -m streamlit run app.py --server.port 8503
# In a separate terminal for the notebook
python -m jupyterlab
```

Open the app at http://localhost:8503 and open `CSB analysis.ipynb` in JupyterLab. For a new checkout, obtain the [tutorial CSV](https://github.com/amlanmohanty1/customer-trends-data-analysis-SQL-Python-PowerBI/blob/main/customer_shopping_behavior.csv) from its existing source for local use and place it beside `app.py`. The verified SHA-256 is `d1f0b8e906cde9d909361ea28f08b0f33e74659ed4a42cd1d747fd9db2ffa701`.

## Dashboard

Use the section control to open Overview, Customer Analysis, Product Analysis, Geographical Analysis, Promotions, Payment and Shipping, or Data Explorer. The cards always reflect the applied selection.

- Expand a sidebar filter group to choose values. An empty field includes all available values. Region and Category narrow the available State and Item Purchased values, respectively. Changing a parent clears child selections that are no longer available.
- **Apply Filters** updates the dashboard. **Reset Filters** immediately restores the full dataset. The active-filter count counts fields, and the sidebar shows the applied values and whether edits are pending. Applied selections persist while navigating sections in the same session.
- **Geographical Analysis** ranks recorded states by revenue and unique customers. Choose Top 10, Top 20, or All States. Revenue share uses all rows in the applied selection as its denominator.
- **Data Explorer** searches the applied rows across displayed columns and lets you sort using the table headers. The local CSV download contains the rows matching both the applied filters and the Explorer search. Sorting is a display action.
- **Customer and Product Analysis** compare age and purchase-history groups, subscriber share, and item rankings by spend, count, and recorded rating. Product rating comparisons include review counts.
- **Promotions, Payment and Shipping** compare recorded spend, mean purchase amount, and purchase counts by promotion, payment, and delivery attributes.

The native dark theme is set in `.streamlit/config.toml`. Restart Streamlit after changing this configuration.

## Data and metric definitions

The CSV has 3,900 rows, 18 source columns, one recorded purchase per customer ID, and coverage of all 50 U.S. states. The notebook adds region, age group, purchase history, and approximate purchase-frequency days, then removes the duplicate promo flag from its analytical frame. The processed notebook frame has 3,900 rows and 21 columns.

| Metric | Verified baseline |
| --- | ---: |
| Purchase records | 3,900 |
| Distinct customers | 3,900 |
| Total purchase amount | $233,081.00 |
| Average purchase amount | $59.76 |
| Average recorded review rating | 3.75 |

- Revenue is the sum of recorded purchase amounts in USD. Customer counts use distinct IDs. Purchase counts use rows.
- Retain all 3,900 purchases. Rating averages use the 3,863 recorded ratings. The category-median sensitivity check in the notebook gives 3.750051 versus 3.750065 using recorded ratings. Both round to 3.75.
- State comes from the source. Region follows the [U.S. Census Bureau four-region mapping](https://www.census.gov/data/data-tools/survey-explorer/geo.html). Purchase-history groups use 1, 2–10, and 11+ previous purchases. Fixed age bands are 18–31, 32–44, 45–57, and 58–70.
- The discount and promo flags are identical across this dataset. The app keeps both fields available for filtering and identifies them as the same grouping. Opposing selections return no rows. The promo comparison includes revenue, revenue share and counts.
- The source has season labels without dates, costs, or sales channels. The comparisons describe this synthetic sample.

The source has no duplicate rows or customer IDs. The notebook standardizes column names, checks types and missingness, and separates derived features from source fields. Frequency labels map to approximate days.

## Verified findings

- Clothing accounted for **$104,264.00** in recorded spending. The South led the four regions at **$75,275.00**, and Montana led individual states at **$5,784.00**.
- Fall had the highest recorded spending among the four season labels at **$60,018.00**.
- Flagged purchases averaged **$59.28** across **1,677** records. Unflagged purchases averaged **$60.13** across **2,223** records. The comparison is descriptive.

The dataset is synthetic and cross-sectional. The results describe this sample. Purchase-history bands summarize prior purchase counts. The available fields support comparisons of spending and participation by category.

## MySQL

Use MySQL 8 and a database account with the privileges needed for the intended task. Set the variables in [.env.example](.env.example) in the launching process. The example is a reference and is never loaded automatically. Keep credentials out of source and notebook output. The notebook needs read access. Reconciliation also needs insert access.

On a new database, execute the setup section at the top of [customer_shopping_behavior.sql](customer_shopping_behavior.sql). The table definition applies only when the table is absent. Then run the following. The first command previews the missing-row count and rolls back. The second inserts missing rows into InnoDB, verifies all source values within the transaction, and commits. It aborts on conflicting rows or duplicate customer IDs.

```powershell
python reconcile_mysql.py
python reconcile_mysql.py --apply
```

Run the ten analytical queries after reconciliation. The original local table lacked exactly the 37 purchases with blank ratings. Reconciliation added $2,452 in purchase amount and retained those ratings as SQL NULL.

## Power BI Desktop verification

The local PBIX has an embedded model and is excluded from this release while dataset redistribution terms are unresolved. The steps below are for local review with an existing copy.

The local PBIX package references `public customer` and has subscription, gender, category, and shipping slicers. It contains three named KPI measures and visuals using customer-ID counts and summed purchase amounts. Verify the report's own source, cached data, and measure definitions in Desktop before relying on it as an output of the local MySQL workflow.

1. Open the local PBIX in Desktop. Keep the report unsaved during inspection. In **Home → Transform data → Data source settings**, choose **Data sources in current file** and inspect the connector and data source. In Power Query, choose the `public customer` query and inspect **Applied Steps** and **Advanced Editor**. Check where source rows, rating imputations, nulls, age groups, credentials, and local connection values enter the model. Close Power Query without applying changes.
2. In **Model view**, select **Number of Customers**, **Average Purchase Amount**, and **Average Review Rating** under `public customer` and inspect the formula bar. Verify distinct IDs for customers, an arithmetic mean for purchases, and the documented missing-rating treatment. Inspect the type and summarization of `customer_id`, `purchase_amount`, and `review_rating`.
3. In **DAX query view**, run this read-only query. Compare with the baseline table, including row count and rating denominator.

   ```dax
   EVALUATE
   ROW(
     "Purchase rows", COUNTROWS('public customer'),
     "Distinct IDs", DISTINCTCOUNT('public customer'[customer_id]),
     "Revenue", SUM('public customer'[purchase_amount]),
     "Rated rows", COUNT('public customer'[review_rating]),
     "Customer measure", [Number of Customers],
     "Purchase measure", [Average Purchase Amount],
     "Rating measure", [Average Review Rating]
   )
   ```

4. Run the following to check age coverage. If the model uses different names or bands, record the difference before changing anything.

   ```dax
   EVALUATE
   SUMMARIZECOLUMNS(
     'public customer'[age_group],
     "Minimum age", MIN('public customer'[age]),
     "Maximum age", MAX('public customer'[age]),
     "Rows", COUNTROWS('public customer'),
     "Revenue", SUM('public customer'[purchase_amount])
   )
   ```

5. On the report page, clear all four slicers and inspect the Filters pane for page, report, and visual filters. Test each slicer and one combined selection. Check that totals and charts agree with the measures and that count visuals use the intended denominator. Close without saving if you changed selections during review.

## Attribution and source terms

The Python notebook, SQL analysis, and Power BI report build on [Amlan Mohanty's original tutorial repository](https://github.com/amlanmohanty1/customer-trends-data-analysis-SQL-Python-PowerBI) and [YouTube walkthrough](https://www.youtube.com/watch?v=5PrZvPeUw60). The Streamlit app, interactive filters, additional derived groupings, and comparative charts were independently developed for this portfolio. The [upstream MIT notice](LICENSE) preserves `Copyright (c) 2025 Amlan Mohanty` for tutorial-derived material.

The local CSV is byte-identical to the tutorial copy. It matches [Sourav Banerjee's synthetic Customer Shopping Trends Dataset](https://www.kaggle.com/datasets/iamsouravbanerjee/customer-shopping-trends-dataset) updated CSV except for 37 blank ratings. The author describes the data as generated with ChatGPT for learning. Kaggle lists “Other (specified in description),” and the description supplies no explicit data redistribution terms. The software licence and the data terms are tracked separately.

## Screenshot gallery

These captures show aggregate results from the independently developed Streamlit report using the synthetic tutorial data described above.

![Filtered Streamlit overview](docs/screenshots/streamlit-filtered-overview.png)
![Customer analysis by age, gender and subscription](docs/screenshots/streamlit-customer-analysis.png)
![Product rankings by revenue and purchase count](docs/screenshots/streamlit-product-analysis.png)
![Geographical analysis with ranked states colored by region](docs/screenshots/streamlit-geographical-analysis.png)
![Aggregate discount and promo comparisons](docs/screenshots/streamlit-promotions-analysis.png)

### Power BI Desktop

These aggregate screenshots show the tutorial-derived Power BI report. The filtered view selects Accessories and Free Shipping.

![Power BI overview with customer, purchase and rating KPIs](docs/screenshots/power-bi-overview.png)
![Power BI overview filtered to Accessories and Free Shipping](docs/screenshots/power-bi-filtered-overview.png)

## Repository structure

| Path | Purpose |
| --- | --- |
| `app.py`, `shopping_data.py` | Streamlit dashboard and shared feature definitions |
| `CSB analysis.ipynb` | Exploratory analysis, preprocessing, and notebook charts |
| `customer_shopping_behavior.sql`, `reconcile_mysql.py` | MySQL setup, analysis, and reconciliation |
| `requirements.txt`, `.env.example`, `.streamlit/config.toml` | Dependencies, database configuration reference, and dashboard theme |
| `docs/screenshots/` | Reviewed aggregate Streamlit and Power BI screenshots |
| `LICENSE` | Upstream MIT notice for tutorial-derived material |
