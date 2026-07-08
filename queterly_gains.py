import pandas as pd
import glob
import os

folder = "gains"

files = glob.glob(os.path.join(folder, "*.csv"))

all_data = []


def financial_quarter(date):
    month = date.month
    day = date.day

    # (i) Up to 15-Jun
    if month < 6 or (month == 6 and day <= 15):
        return "Q1 (Up to 15-Jun)"

    # (ii) 16-Jun to 15-Sep
    elif (month == 6 and day >= 16) or month in [7, 8] or (month == 9 and day <= 15):
        return "Q2 (16-Jun to 15-Sep)"

    # (iii) 16-Sep to 15-Dec
    elif (month == 9 and day >= 16) or month in [10, 11] or (month == 12 and day <= 15):
        return "Q3 (16-Sep to 15-Dec)"

    # (iv) 16-Dec to 15-Mar
    elif (month == 12 and day >= 16) or month in [1, 2] or (month == 3 and day <= 15):
        return "Q4 (16-Dec to 15-Mar)"

    # (v) 16-Mar to 31-Mar
    else:
        return "Q5 (16-Mar to 31-Mar)"


for file in files:

    df = pd.read_csv(file)

    # -------------------------
    # Mutual Fund Report
    # -------------------------
    if "Redeem Date" in df.columns:

        temp = pd.DataFrame()

        temp["Date"] = pd.to_datetime(df["Redeem Date"])

        temp["Short Term"] = pd.to_numeric(
            df["Short Term-Capital Gain"], errors="coerce"
        ).fillna(0)

        temp["Long Term"] = pd.to_numeric(
            df["Long Term-Capital Gain"], errors="coerce"
        ).fillna(0)

        all_data.append(temp)

    # -------------------------
    # Stock Report
    # -------------------------
    elif "Sell date" in df.columns:

        temp = pd.DataFrame()

        temp["Date"] = pd.to_datetime(
            df["Sell date"],
            dayfirst=True
        )

        temp["Short Term"] = 0

        temp["Long Term"] = pd.to_numeric(
            df["Realised P&L"],
            errors="coerce"
        ).fillna(0)

        all_data.append(temp)

# Combine everything
result = pd.concat(all_data, ignore_index=True)

# Assign quarter
result["Quarter"] = result["Date"].apply(financial_quarter)

summary = (
    result.groupby("Quarter")[["Short Term", "Long Term"]]
    .sum()
    .reset_index()
)

quarter_order = [
    "Q1 (Up to 15-Jun)",
    "Q2 (16-Jun to 15-Sep)",
    "Q3 (16-Sep to 15-Dec)",
    "Q4 (16-Dec to 15-Mar)",
    "Q5 (16-Mar to 31-Mar)"
]

summary["Quarter"] = pd.Categorical(
    summary["Quarter"],
    categories=quarter_order,
    ordered=True
)

summary = summary.sort_values("Quarter")

print(summary)

summary.to_csv("quarterly_capital_gain_summary.csv", index=False)

print("\nSaved as quarterly_capital_gain_summary.csv")