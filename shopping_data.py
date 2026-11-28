"""Shared source-data definitions for the notebook and dashboard."""

from pathlib import Path

import pandas as pd


CSV_PATH = Path(__file__).with_name("customer_shopping_behavior.csv")
AMOUNT = "Purchase Amount (USD)"
REGION_STATES = {
    "Northeast": "Connecticut|Maine|Massachusetts|New Hampshire|Rhode Island|Vermont|New Jersey|New York|Pennsylvania",
    "Midwest": "Illinois|Indiana|Michigan|Ohio|Wisconsin|Iowa|Kansas|Minnesota|Missouri|Nebraska|North Dakota|South Dakota",
    "South": "Delaware|Florida|Georgia|Maryland|North Carolina|South Carolina|Virginia|West Virginia|Alabama|Kentucky|Mississippi|Tennessee|Arkansas|Louisiana|Oklahoma|Texas",
    "West": "Arizona|Colorado|Idaho|Montana|Nevada|New Mexico|Utah|Wyoming|Alaska|California|Hawaii|Oregon|Washington",
}
STATE_REGION = {
    state: region
    for region, states in REGION_STATES.items()
    for state in states.split("|")
}
HISTORY_LABELS = ["1 prior purchase", "2–10 prior purchases", "11+ prior purchases"]
AGE_LABELS = ["18–31", "32–44", "45–57", "58–70"]
SEASON_ORDER = ["Spring", "Summer", "Fall", "Winter"]


def add_features(raw):
    """Add source-based groupings while keeping missing ratings as missing."""
    data = raw.copy()
    data["Region"] = data["Location"].map(STATE_REGION)
    data["Age Group"] = pd.cut(data["Age"], [17, 31, 44, 57, 70], labels=AGE_LABELS)
    data["Purchase History"] = pd.cut(
        data["Previous Purchases"], [0, 1, 10, float("inf")], labels=HISTORY_LABELS
    )
    data["Purchase Frequency Days"] = data["Frequency of Purchases"].map({
        "Weekly": 7, "Fortnightly": 14, "Bi-Weekly": 14, "Monthly": 30,
        "Quarterly": 90, "Every 3 Months": 90, "Annually": 365,
    })
    return data
