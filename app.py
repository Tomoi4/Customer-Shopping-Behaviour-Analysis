"""Interactive analysis of the customer shopping sample."""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from shopping_data import AGE_LABELS, AMOUNT, CSV_PATH, HISTORY_LABELS, SEASON_ORDER, STATE_REGION, add_features


st.set_page_config(page_title="Customer Shopping Behaviour Analysis", page_icon="🛍️", layout="wide")

BACKGROUND = "#0F1420"
SIDEBAR = "#111827"
PANEL = "#182233"
TEXT = "#F1F5F9"
MUTED = "#CBD5E1"
GRID = "#344155"
BLUE, INDIGO, TEAL, GOLD, PINK, PURPLE = PALETTE = (
    "#38BDF8", "#818CF8", "#2DD4BF", "#FBBF24", "#F472B6", "#A78BFA"
)
CATEGORY_COLORS = {
    "Clothing": INDIGO, "Accessories": TEAL, "Footwear": "#FB923C", "Outerwear": PINK,
}
GENDER_COLORS = {"Male": "#60A5FA", "Female": "#C084FC"}
REGION_COLORS = {"Northeast": BLUE, "South": "#FB923C", "Midwest": TEAL, "West": PURPLE}
CATEGORY_PALETTES = {
    "Age Group": dict(zip(AGE_LABELS, [BLUE, TEAL, PURPLE, GOLD])),
    "Season": dict(zip(SEASON_ORDER, ["#4ADE80", "#FACC15", "#FB923C", "#60A5FA"])),
    "Region": REGION_COLORS,
    "Category": CATEGORY_COLORS,
    "Gender": GENDER_COLORS,
    "Subscription Status": {"Yes": TEAL, "No": "#94A3B8"},
    "Discount Applied": {"Yes": "#4ADE80", "No": "#60A5FA"},
    "Promo Code Used": {"Yes": GOLD, "No": INDIGO},
    "Payment Method": {
        "Credit Card": "#60A5FA", "Debit Card": TEAL, "Cash": GOLD,
        "PayPal": INDIGO, "Venmo": PINK, "Bank Transfer": "#FB923C",
    },
    "Purchase History": dict(zip(HISTORY_LABELS, [GOLD, PURPLE, BLUE])),
    "Frequency of Purchases": {
        "Weekly": BLUE, "Fortnightly": TEAL, "Bi-Weekly": PINK, "Monthly": GOLD,
        "Quarterly": PURPLE, "Every 3 Months": "#FB923C", "Annually": "#94A3B8",
    },
    "Shipping Type": {
        "Standard": "#94A3B8", "Express": "#FB923C", "2-Day Shipping": BLUE,
        "Free Shipping": TEAL, "Next Day Air": GOLD, "Store Pickup": PURPLE,
    },
}
FILTER_GROUPS = {
    "Customer demographics": ("Gender", "Age Group", "Subscription Status"),
    "Product and season": ("Category", "Item Purchased", "Season"),
    "Geography": ("Region", "Location"),
    "Purchase behaviour": ("Purchase History", "Frequency of Purchases"),
    "Offers and promotions": ("Discount Applied", "Promo Code Used"),
    "Payment and delivery": ("Payment Method", "Shipping Type"),
}
FILTER_LABELS = {"Location": "State", "Frequency of Purchases": "Purchase Frequency"}
FILTER_FIELDS = tuple(field for group in FILTER_GROUPS.values() for field in group)
FILTER_ORDERS = {"Age Group": AGE_LABELS, "Season": SEASON_ORDER, "Purchase History": HISTORY_LABELS}
DEPENDENCIES = {"Location": "Region", "Item Purchased": "Category"}

st.markdown(
    f"""
    <style>
    [data-testid="stAppViewContainer"], [data-testid="stHeader"] {{background: {BACKGROUND}; color: {TEXT};}}
    [data-testid="stSidebar"] {{background: {SIDEBAR}; color: {TEXT};}}
    [data-testid="stAppViewContainer"] h1, [data-testid="stAppViewContainer"] h2,
    [data-testid="stAppViewContainer"] h3, [data-testid="stAppViewContainer"] p,
    [data-testid="stSidebar"] p, [data-testid="stMetricValue"] {{color: {TEXT};}}
    [data-testid="stAppViewContainer"] .stCaption p, [data-testid="stSidebar"] .stCaption p {{color: {MUTED};}}
    [data-testid="stMetric"] {{
        background: {PANEL}; border: 1px solid {GRID}; border-left: 4px solid {BLUE};
        border-radius: 10px; padding: .65rem .85rem;
    }}
    [data-testid="stPlotlyChart"] {{
        background: {PANEL}; border: 1px solid {GRID}; border-radius: 10px;
        overflow: hidden;
    }}
    [data-testid="stSidebar"] [data-testid="stExpander"] details {{
        border-color: {GRID}; background: {PANEL};
    }}
    [data-testid="stSidebar"] [data-testid="stExpander"] summary svg {{fill: {TEXT};}}
    [data-testid="stSidebar"] [data-baseweb="select"] > div {{
        background: {BACKGROUND}; color: {TEXT}; border-color: {GRID};
    }}
    [data-testid="stSidebar"] [data-baseweb="tag"] {{background: #28547B; color: {TEXT};}}
    [data-testid="stSidebar"] input {{color: {TEXT};}}
    [data-testid="stSidebar"] button[kind="secondary"] {{background: {PANEL}; color: {TEXT}; border-color: {GRID};}}
    [data-testid="stMainBlockContainer"] {{padding-top: 2.5rem;}}
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data
def load_data(path, modified):
    return add_features(pd.read_csv(path))


def draft_key(field):
    return f"draft_{field}"


def filter_options(data, field, draft):
    parent = DEPENDENCIES.get(field)
    if parent and draft.get(parent):
        data = data[data[parent].isin(draft[parent])]
    options = set(data[field].dropna().unique())
    order = FILTER_ORDERS.get(field, sorted(options))
    return [value for value in order if value in options]


def read_draft():
    return {field: tuple(st.session_state.get(draft_key(field), [])) for field in FILTER_FIELDS}


def filter_data(data, applied):
    for field, values in applied.items():
        if values:
            data = data[data[field].isin(values)]
    return data


def reset_filters():
    for field in FILTER_FIELDS:
        st.session_state[draft_key(field)] = []
    st.session_state.applied_filters = {}


def remember_section():
    st.session_state.selected_section = st.session_state.section


@st.fragment
def filter_panel(data):
    st.header("Filters")
    st.caption("An empty selection includes all available values.")
    for name, fields in FILTER_GROUPS.items():
        with st.expander(name):
            for field in fields:
                key = draft_key(field)
                options = filter_options(data, field, read_draft())
                if field in DEPENDENCIES and key in st.session_state:
                    valid = [value for value in st.session_state[key] if value in options]
                    if valid != st.session_state[key]:
                        st.session_state[key] = valid
                st.multiselect(
                    FILTER_LABELS.get(field, field), options, key=key, placeholder="All"
                )
            if name == "Offers and promotions" and st.session_state.promotion_flags_match:
                st.caption("Both source flags match on every record. Opposing selections return no rows.")

    # Reset runs before widget creation, so both parent and child widgets are cleared safely.
    left, right = st.columns(2)
    if left.button("Apply Filters", type="primary", use_container_width=True):
        st.session_state.applied_filters = {field: values for field, values in read_draft().items() if values}
        st.rerun()
    if right.button("Reset Filters", on_click=reset_filters, use_container_width=True):
        st.rerun()

    applied = st.session_state.applied_filters
    pending = {field: values for field, values in read_draft().items() if values}
    st.write(f"**{len(applied)} active filters**")
    st.caption(
        "Unapplied changes. Select Apply Filters to update results."
        if {k: set(v) for k, v in pending.items()} != {k: set(v) for k, v in applied.items()}
        else "Selections match the applied filters."
    )
    if applied:
        with st.expander("Applied selections"):
            for field, values in applied.items():
                st.text(f"{FILTER_LABELS.get(field, field)}: {', '.join(values)}")


def summarize(data, field):
    summary = data.groupby(field, observed=True).agg(
        Revenue=(AMOUNT, "sum"),
        Customers=("Customer ID", "nunique"),
        Purchases=(AMOUNT, "size"),
        Average=(AMOUNT, "mean"),
        Rating=("Review Rating", "mean"),
        Reviews=("Review Rating", "count"),
        Subscribers=("Subscription Status", lambda values: values.eq("Yes").sum()),
    ).reset_index()
    summary["Revenue share"] = summary.Revenue / summary.Revenue.sum() if summary.Revenue.sum() else 0.0
    summary["Subscription rate"] = summary.Subscribers / summary.Purchases
    return summary


METRIC_FORMATS = {
    "Revenue": ("$,.2f", "Revenue (USD)"),
    "Average": ("$,.2f", "Average purchase (USD)"),
    "Customers": (",d", "Unique customers"),
    "Purchases": (",d", "Purchase records"),
    "Rating": (".2f", "Average recorded rating"),
    "Subscription rate": (".2%", "Subscription rate"),
}
HOVER = {"Customers": ":,d", "Purchases": ":,d", "Revenue": ":$,.2f",
         "Revenue share": ":.2%", "Reviews": ":,d"}


def render_chart(figure, title, height=310, *, legend_title=None):
    figure.update_layout(
        title=dict(text=title, x=0.03, font=dict(size=17)),
        template="plotly_dark", paper_bgcolor=PANEL, plot_bgcolor=PANEL,
        font=dict(color=TEXT, size=12), colorway=PALETTE,
        height=height, margin=dict(l=14, r=22, t=90 if legend_title is not None else 58, b=22),
        legend=dict(orientation="h", y=1.02, x=0, xanchor="left", yanchor="bottom",
                    title_text=legend_title or "", font=dict(color=TEXT, size=11)),
        hoverlabel=dict(bgcolor=SIDEBAR, bordercolor=BLUE, font_color=TEXT),
        uniformtext=dict(minsize=10, mode="hide"),
    )
    figure.update_xaxes(gridcolor=GRID, zerolinecolor=GRID, automargin=True, tickfont_color=MUTED)
    figure.update_yaxes(gridcolor=GRID, zerolinecolor=GRID, automargin=True, tickfont_color=MUTED)
    st.plotly_chart(figure, theme=None, use_container_width=True, config={"displayModeBar": False})


def bars(summary, field, metric, title, *, order=None):
    palette = CATEGORY_PALETTES[field]
    number_format, label = METRIC_FORMATS[metric]
    if summary.empty:
        st.info(f"{title} is unavailable for this selection.")
        return
    hover = {name: fmt for name, fmt in HOVER.items() if name != metric}
    figure = px.bar(
        summary, x=field, y=metric, color=field if palette else None,
        color_discrete_map=palette, color_discrete_sequence=[BLUE],
        category_orders={field: order or list(palette)},
        hover_data=hover, text_auto=number_format, labels={metric: label, **FILTER_LABELS},
    )
    figure.update_layout(showlegend=False)
    figure.update_traces(marker_line_width=0, opacity=1, textposition="outside", cliponaxis=False)
    figure.update_xaxes(title=None)
    figure.update_yaxes(tickformat=number_format, range=[0, summary[metric].max() * 1.18 or 1])
    render_chart(figure, title)


def ranked_bars(summary, field, metric, title, *, color=BLUE):
    number_format, label = METRIC_FORMATS[metric]
    if summary.empty:
        st.info(f"{title} is unavailable for this selection.")
        return
    rows = summary.dropna(subset=[metric]).sort_values([metric, field], ascending=[False, True])
    if rows.empty:
        st.info(f"{title} is unavailable for this selection.")
        return
    figure = go.Figure()
    palette = CATEGORY_PALETTES.get(field)
    if field == "Location":
        regions = rows[field].map(STATE_REGION)
        series = [(region, rows[regions == region], fill) for region, fill in REGION_COLORS.items()]
    else:
        fills = rows[field].map(palette).tolist() if palette else color
        series = [(None, rows, fills)]

    for name, points, fill in series:
        if points.empty:
            continue
        figure.add_bar(
            name=name, showlegend=name is not None,
            x=points[metric].tolist(), y=points[field].tolist(), orientation="h",
            marker=dict(color=fill, opacity=1, line=dict(width=0)),
            text=[usd(value) if "$" in number_format else format(value, number_format)
                  for value in points[metric]],
            textposition="outside", cliponaxis=False,
            customdata=points[["Revenue", "Revenue share", "Customers", "Purchases", "Reviews"]].values.tolist(),
            hovertemplate=(
                f"<b>%{{y}}</b><br>{label}: %{{x:{number_format}}}"
                "<br>Revenue: $%{customdata[0]:,.2f} (%{customdata[1]:.2%} of selection)"
                "<br>Customers: %{customdata[2]:,.0f}<br>Purchases: %{customdata[3]:,.0f}"
                "<br>Recorded reviews: %{customdata[4]:,.0f}"
                + (f"<br>Region: {name}" if name else "") + "<extra></extra>"
            ),
        )
    figure.update_layout(barmode="overlay")
    figure.update_xaxes(title=label, tickformat=number_format, range=[0, rows[metric].max() * 1.24 or 1])
    figure.update_yaxes(categoryorder="array", categoryarray=rows[field].tolist(), autorange="reversed",
                        showgrid=False, dtick=1)
    render_chart(figure, title, height=max(300, (132 if field == "Location" else 100) + 27 * len(rows)),
                 legend_title="Region" if field == "Location" else None)


def performance_table(summary, field):
    st.dataframe(
        summary[[field, "Revenue", "Revenue share", "Customers", "Purchases", "Average", "Rating", "Reviews"]]
        .sort_values("Revenue", ascending=False),
        hide_index=True, use_container_width=True,
        column_config={
            field: FILTER_LABELS.get(field, field),
            "Revenue": st.column_config.NumberColumn("Revenue", format="$%.2f"),
            "Revenue share": st.column_config.ProgressColumn("Revenue share", min_value=0, max_value=1,
                                                            format="percent"),
            "Average": st.column_config.NumberColumn("Average purchase", format="$%.2f"),
            "Rating": st.column_config.NumberColumn("Average recorded rating", format="%.2f"),
            "Reviews": "Recorded reviews",
        },
    )


def leaders(summary, field, metric, formatter):
    available = summary.dropna(subset=[metric])
    if available.empty:
        return "Unavailable"
    best = available[metric].max()
    tied = available[available[metric].round(2) == round(best, 2)]
    names = ", ".join(str(value) for value in tied[field])
    result = f"{names} ({formatter(best)})"
    if metric == "Average":
        sizes = ", ".join(f"{size:,}" for size in tied.Purchases)
        result += f" across {sizes} purchase records" if len(tied) == 1 else f" across {sizes} purchase records respectively"
        if tied.Purchases.min() < 10:
            result += " · small sample"
    return result


def usd(value):
    return f"${value:,.2f}"


def overview(data, groups):
    left, right = st.columns(2)
    with left:
        bars(groups["Gender"], "Gender", "Revenue", "Revenue by gender")
    with right:
        bars(groups["Category"], "Category", "Revenue", "Revenue by category")
    bars(groups["Season"], "Season", "Revenue", "Revenue by season", order=SEASON_ORDER)

    st.subheader("Findings for the applied selection")
    st.markdown(
        f"- **Highest category revenue** · {leaders(groups['Category'], 'Category', 'Revenue', usd)}\n"
        f"- **Highest state revenue** · {leaders(groups['Location'], 'Location', 'Revenue', usd)}\n"
        f"- **Highest region revenue** · {leaders(groups['Region'], 'Region', 'Revenue', usd)}\n"
        f"- **Highest season revenue** · {leaders(groups['Season'], 'Season', 'Revenue', usd)}\n"
        f"- **Highest average purchase by history** · {leaders(groups['Purchase History'], 'Purchase History', 'Average', usd)}\n"
        f"- **Subscription participation** · {data['Subscription Status'].eq('Yes').mean():.2%} "
        f"({data['Subscription Status'].eq('Yes').sum():,} of {len(data):,} records)\n"
        f"- **Most used payment method** · {leaders(groups['Payment Method'], 'Payment Method', 'Purchases', lambda n: f'{n:,} records')}"
    )
    discount = groups["Discount Applied"].set_index("Discount Applied")
    if {"Yes", "No"}.issubset(discount.index):
        yes, no = discount.loc["Yes"], discount.loc["No"]
        difference = yes.Average - no.Average
        st.write(
            f"Discounted purchases averaged {usd(yes.Average)} across {int(yes.Purchases):,} records. "
            f"Purchases without a discount averaged {usd(no.Average)} across {int(no.Purchases):,} records. "
            f"The descriptive difference (discounted minus unflagged) is {usd(difference)}."
        )
    else:
        st.caption("Both discount statuses are needed to compare their average purchase amounts.")


def customer_analysis(data, groups):
    left, right = st.columns(2)
    with left:
        bars(groups["Age Group"], "Age Group", "Revenue", "Revenue by age group", order=AGE_LABELS)
    with right:
        age_gender = data.groupby(["Age Group", "Gender"], observed=True)["Customer ID"].nunique().reset_index(name="Customers")
        figure = px.bar(
            age_gender, x="Age Group", y="Customers", color="Gender", barmode="group", text_auto=",d",
            color_discrete_map=GENDER_COLORS, category_orders={"Age Group": AGE_LABELS, "Gender": list(GENDER_COLORS)},
            labels={"Customers": "Unique customers"},
        )
        figure.update_traces(textposition="outside", cliponaxis=False)
        figure.update_yaxes(tickformat=",d", range=[0, age_gender["Customers"].max() * 1.18])
        render_chart(figure, "Customers by age group and gender", legend_title="Gender")
    left, right = st.columns(2)
    with left:
        bars(groups["Subscription Status"], "Subscription Status", "Customers", "Customers by subscription status")
    with right:
        bars(groups["Age Group"], "Age Group", "Subscription rate", "Subscriber share by age group", order=AGE_LABELS)
    left, right = st.columns(2)
    with left:
        bars(groups["Purchase History"], "Purchase History", "Revenue", "Revenue by purchase history",
             order=HISTORY_LABELS)
    with right:
        bars(groups["Purchase History"], "Purchase History", "Average", "Average purchase by purchase history",
             order=HISTORY_LABELS)
    ranked_bars(groups["Frequency of Purchases"], "Frequency of Purchases", "Purchases", "Purchase records by reported frequency")


def product_analysis(data, groups):
    bars(groups["Category"], "Category", "Purchases", "Purchase records by category")
    products = summarize(data, "Item Purchased")
    left, right = st.columns(2)
    with left:
        ranked_bars(products.nlargest(10, "Revenue"), "Item Purchased", "Revenue", "Top 10 products by revenue")
    with right:
        ranked_bars(products.nlargest(10, "Purchases"), "Item Purchased", "Purchases", "Top 10 products by purchase count", color=TEAL)
    ranked_bars(products.dropna(subset=["Rating"]).nlargest(5, "Rating"),
                "Item Purchased", "Rating", "Top 5 products by average recorded rating", color=GOLD)
    st.caption("Review counts appear in chart hover and in the product comparison. Small review samples can produce unstable rankings.")
    st.subheader("Product performance")
    performance_table(products, "Item Purchased")


def geography(groups):
    left, right = st.columns(2)
    with left:
        bars(groups["Region"], "Region", "Revenue", "Revenue by region")
    with right:
        bars(groups["Region"], "Region", "Average", "Average purchase by region")
    mode = st.radio("State revenue display", ["Top 10", "Top 20", "All States"], horizontal=True, key="state_display")
    states = groups["Location"].sort_values(["Revenue", "Location"], ascending=[False, True])
    limit = {"Top 10": 10, "Top 20": 20, "All States": len(states)}[mode]
    ranked_bars(states.head(limit), "Location", "Revenue", "Revenue by state")
    ranked_bars(states.sort_values(["Customers", "Location"], ascending=[False, True]).head(limit),
                "Location", "Customers", "Unique customers by state")
    st.caption(f"Showing up to {limit:,} states per ranking from {len(states):,} states in the selection.")
    st.subheader("Regional performance")
    performance_table(groups["Region"], "Region")
    with st.expander("Compare all states"):
        performance_table(states, "Location")


def promotions(data, groups):
    left, right = st.columns(2)
    with left:
        bars(groups["Discount Applied"], "Discount Applied", "Revenue", "Revenue by discount status")
    with right:
        bars(groups["Discount Applied"], "Discount Applied", "Average", "Average purchase by discount status")

    promo = summarize(data, "Promo Code Used")
    bars(promo, "Promo Code Used", "Purchases", "Purchase records by promo code usage")
    st.caption("The comparison includes revenue, revenue share and purchase counts. Matching discount and promo flags describe the same groups."
               if st.session_state.promotion_flags_match else "The comparison includes revenue, revenue share and purchase counts.")
    performance_table(promo, "Promo Code Used")

    left, right = st.columns(2)
    with left:
        ranked_bars(groups["Payment Method"], "Payment Method", "Revenue", "Revenue by payment method")
    with right:
        ranked_bars(summarize(data, "Shipping Type"), "Shipping Type", "Purchases", "Purchase records by shipping type")
    comparison = pd.crosstab(
        data["Subscription Status"], data["Discount Applied"], margins=True, margins_name="Total"
    )
    st.subheader("Purchase records by subscription and discount status")
    st.dataframe(comparison, use_container_width=True)


def explorer(data):
    query = st.text_input("Search records", placeholder="Search across displayed fields").strip()
    found = data
    if query:
        matches = data.astype("string").apply(lambda column: column.str.contains(query, case=False, regex=False, na=False))
        found = data[matches.any(axis=1)]
    st.caption(f"{len(found):,} records shown of {len(data):,} filtered records. Select a column heading to sort.")
    st.dataframe(found, hide_index=True, use_container_width=True, column_config={
        AMOUNT: st.column_config.NumberColumn(AMOUNT, format="$%.2f"),
        "Review Rating": st.column_config.NumberColumn("Review Rating", format="%.2f"),
    })
    download = found.to_csv(index=False).encode("utf-8")
    st.download_button(
        "Download displayed records as CSV", download, "shopping_records.csv", "text/csv",
        disabled=found.empty, on_click="ignore",
    )
    st.subheader("Data quality")
    st.write(
        f"{data['Review Rating'].isna().sum():,} missing ratings and {data.duplicated().sum():,} duplicate rows "
        "in the applied selection. Purchase totals retain rows with missing ratings. Rating averages use recorded values."
    )
    st.caption("Region, age group, purchase history and approximate frequency days are derived. The source covers synthetic U.S. shopping records.")


source = load_data(CSV_PATH, CSV_PATH.stat().st_mtime_ns)
if "applied_filters" not in st.session_state:
    st.session_state.applied_filters = {}
st.session_state.promotion_flags_match = source["Discount Applied"].equals(source["Promo Code Used"])
with st.sidebar:
    filter_panel(source)

st.title("Customer Shopping Behaviour Analysis")
sections = ["Overview", "Customer Analysis", "Product Analysis", "Geographical Analysis",
            "Promotions, Payment and Shipping", "Data Explorer"]
if "section" not in st.session_state:
    st.session_state.section = st.session_state.get("selected_section", sections[0])
section = st.radio("Dashboard sections", sections, horizontal=True, key="section",
                   on_change=remember_section, label_visibility="collapsed")

selection = filter_data(source, st.session_state.applied_filters)
st.caption(f"{len(selection):,} of {len(source):,} purchase records ({len(selection) / len(source):.2%}) match the applied filters.")
average_purchase = selection[AMOUNT].mean()
average_rating = selection["Review Rating"].mean()
cards = st.columns(4)
cards[0].metric("Total revenue", usd(selection[AMOUNT].sum()))
cards[1].metric("Unique customers", f"{selection['Customer ID'].nunique():,}")
cards[2].metric("Average purchase amount", usd(average_purchase) if pd.notna(average_purchase) else "N/A")
cards[3].metric("Average review rating", f"{average_rating:.2f}" if pd.notna(average_rating) else "N/A")

if selection.empty:
    st.info("No purchase records match the applied filters. Adjust the selections or use Reset Filters.")
    st.stop()

fields_by_section = {
    "Overview": ("Gender", "Category", "Season", "Region", "Location", "Purchase History", "Payment Method", "Discount Applied"),
    "Customer Analysis": ("Age Group", "Subscription Status", "Purchase History", "Frequency of Purchases"),
    "Product Analysis": ("Category",),
    "Geographical Analysis": ("Region", "Location"),
    "Promotions, Payment and Shipping": ("Discount Applied", "Payment Method"),
    "Data Explorer": (),
}
groups = {field: summarize(selection, field) for field in fields_by_section[section]}
if section == "Overview":
    overview(selection, groups)
elif section == "Customer Analysis":
    customer_analysis(selection, groups)
elif section == "Product Analysis":
    product_analysis(selection, groups)
elif section == "Geographical Analysis":
    geography(groups)
elif section == "Promotions, Payment and Shipping":
    promotions(selection, groups)
else:
    explorer(selection)
