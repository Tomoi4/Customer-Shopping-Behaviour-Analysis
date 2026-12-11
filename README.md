# Customer Shopping Behaviour Analysis

## Project Overview

Customer Shopping Behaviour Analysis is an end-to-end retail analytics project that explores customer purchasing patterns, product performance, geographical spending trends, and promotional effectiveness using transactional shopping data.

This project demonstrates data cleaning, SQL analysis, business intelligence reporting, dashboard development, and customer behaviour analysis through an interactive Streamlit analytics application.

---

## Business Problem

Retail businesses generate large volumes of customer transaction data, but understanding which customer segments, products, and regions contribute most to revenue can be challenging.

Without structured analytics, businesses may struggle to:

- Identify top-performing products
- Understand customer purchasing behaviour
- Compare geographical sales performance
- Evaluate promotional effectiveness
- Track key business KPIs

---

## Solution

This project provides a complete retail analytics workflow that transforms raw transaction data into actionable business insights.

### Customer Analytics
- Customer demographics analysis
- Purchase history segmentation
- Subscriber behaviour analysis
- Spending pattern comparisons

### Product Analytics
- Product category performance
- Revenue contribution analysis
- Product ranking and comparison
- Customer review insights

### Geographical Analytics
- State-level performance analysis
- Regional revenue comparison
- Customer distribution analysis

### Promotion Analytics
- Discount and promotion effectiveness
- Revenue comparison
- Spending behaviour evaluation

### Interactive Dashboard
- Dynamic filtering
- KPI tracking
- Interactive visualisations
- Data exploration and CSV export

---

## Key Outcomes

- Analysed 3,900 customer purchase records.
- Built an interactive analytics dashboard using Streamlit.
- Evaluated customer behaviour across demographics and purchase history groups.
- Compared product category performance and revenue contribution.
- Analysed geographical sales performance across U.S. regions and states.
- Assessed promotional effectiveness using transaction-level data.

---

## Application Screenshots

### Dashboard Overview

The main dashboard provides business KPIs, revenue analysis, customer insights, and sales performance monitoring.

<p align="center">
  <img src="docs/screenshots/streamlit-overview.png" width="1000"/>
</p>

---

### Filtered Dashboard Analysis

Dynamic filtering allows users to analyse customer segments, product categories, and spending behaviour.

<p align="center">
  <img src="docs/screenshots/streamlit-filtered-overview.png" width="1000"/>
</p>

---

### Customer Analysis

Customer demographics, subscription status, purchase history, and spending behaviour analysis.

<p align="center">
  <img src="docs/screenshots/streamlit-customer-analysis.png" width="1000"/>
</p>

---

### Product Analysis

Revenue rankings, purchase volumes, customer preferences, and product performance metrics.

<p align="center">
  <img src="docs/screenshots/streamlit-product-analysis.png" width="1000"/>
</p>

---

### Geographical Analysis

Regional and state-level performance analysis with revenue comparisons.

<p align="center">
  <img src="docs/screenshots/streamlit-geographical-analysis.png" width="1000"/>
</p>

---

### Promotions Analysis

Comparison of promotional and non-promotional purchasing behaviour.

<p align="center">
  <img src="docs/screenshots/streamlit-promotions-analysis.png" width="1000"/>
</p>

---

## Power BI Dashboard

<details>
<summary><strong>View Power BI Screenshots</strong></summary>

### Power BI Overview

<p align="center">
  <img src="docs/screenshots/power-bi-overview.png" width="1000"/>
</p>

### Power BI Filtered Overview

<p align="center">
  <img src="docs/screenshots/power-bi-filtered-overview.png" width="1000"/>
</p>

</details>

---
## Project Architecture

```mermaid
flowchart LR
A[Shopping Dataset]
--> B[Data Cleaning]

B --> C[SQL Analysis]
B --> D[Streamlit Dashboard]
B --> E[Power BI Dashboard]

C --> F[Business Insights]
D --> F
E --> F
```

## Detailed Documentation

For complete technical documentation, methodology, SQL workflow, dashboard implementation, data preparation process, metric definitions, Power BI verification, and repository architecture:

📄 [View Full Project Documentation](docs/PROJECT_REFERENCE.md)ENCE.md)
---

## References

- Customer Shopping Trends Dataset (Kaggle): https://www.kaggle.com/datasets/iamsouravbanerjee/customer-shopping-trends-dataset

- Original SQL, Python and Power BI Tutorial Repository: https://github.com/amlanmohanty1/customer-trends-data-analysis-SQL-Python-PowerBI

- Streamlit Documentation: https://docs.streamlit.io

- MySQL Documentation: https://dev.mysql.com/doc/

- Pandas Documentation: https://pandas.pydata.org/docs/

- Power BI Documentation: https://learn.microsoft.com/power-bi/



