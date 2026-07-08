import pdfplumber
import pandas as pd

# -----------------------------
# Extract data from PDF
# -----------------------------

rows = []

with pdfplumber.open("Dividend_Report_2026.pdf") as pdf:
    for page in pdf.pages:
        tables = page.extract_tables()

        for table in tables:
            if not table:
                continue

            # Skip header and remove total row
            for row in table[1:]:
                # Keep only rows having a valid ISIN
                if row[1] and row[1].startswith("INE"):
                    rows.append(row)


# Create DataFrame
df = pd.DataFrame(rows, columns=[
    "Company Name",
    "ISIN",
    "Ex Date",
    "Number of Shares",
    "Dividend per Share",
    "Net Dividend Amount"
])


print("\nDividend Details:")
print(df)


# Save extracted data
df.to_csv("equity_dividends.csv", index=False)


# -----------------------------
# Clean and convert data
# -----------------------------

# Convert Ex Date to datetime
df["Ex Date"] = pd.to_datetime(
    df["Ex Date"],
    format="%d-%m-%Y"
)


# Clean dividend amount
df["Net Dividend Amount"] = (
    df["Net Dividend Amount"]
    .str.replace("Rs.", "", regex=False)
    .str.replace(",", "", regex=False)
    .str.strip()
    .astype(float)
)


print("\nDividend Amounts:")
print(df["Net Dividend Amount"])


# Total dividend
total_dividend = df["Net Dividend Amount"].sum()

print("\nTotal Dividend:", total_dividend)


# -----------------------------
# Financial Quarter Function
# -----------------------------

def financial_quarter(date):

    month = date.month
    day = date.day

    # Up to 15-Jun
    if month < 6 or (month == 6 and day <= 15):
        return f"Q1 (Up to 15-Jun) {date.year}"

    # 16-Jun to 15-Sep
    elif (
        (month == 6 and day >= 16)
        or month in [7, 8]
        or (month == 9 and day <= 15)
    ):
        return f"Q2 (16-Jun to 15-Sep) {date.year}"

    # 16-Sep to 15-Dec
    elif (
        (month == 9 and day >= 16)
        or month in [10, 11]
        or (month == 12 and day <= 15)
    ):
        return f"Q3 (16-Sep to 15-Dec) {date.year}"

    # 16-Dec to 15-Mar
    elif (
        (month == 12 and day >= 16)
        or month in [1, 2]
        or (month == 3 and day <= 15)
    ):
        financial_year = date.year if month == 12 else date.year - 1
        return f"Q4 (16-Dec to 15-Mar) {financial_year}"

    # 16-Mar to 31-Mar
    else:
        return f"Q5 (16-Mar to 31-Mar) {date.year - 1}"


# Add quarter column
df["Quarter"] = df["Ex Date"].apply(financial_quarter)


print("\nData with Quarter:")
print(df)


# -----------------------------
# Quarterly Summary
# -----------------------------

quarterly = (
    df.groupby("Quarter", sort=False)["Net Dividend Amount"]
    .sum()
    .reset_index()
)


print("\nQuarterly Dividend Summary:")
print(quarterly)


# Save quarterly report
quarterly.to_csv("quarterly_dividend_summary.csv", index=False)