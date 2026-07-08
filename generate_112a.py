#!/usr/bin/env python3

"""
Generate Schedule 112A CSV for Income Tax Portal.

Reads every CSV inside

    gains/

and generates

    schedule112a_output.csv

Supports

- Stocks
- Mutual Funds

Automatically generates AE / BE records according to
Income Tax Department CSV specifications.
"""

from pathlib import Path
from decimal import Decimal, ROUND_HALF_UP
from datetime import datetime
import csv
import re
import sys

###############################################################################
# CONFIG
###############################################################################

GAINS_FOLDER = Path("gains")

OUTPUT_FILE = "schedule112a_output.csv"

CUTOFF_DATE = datetime(2018, 1, 31)

###############################################################################
# OUTPUT HEADERS
###############################################################################

OUTPUT_HEADERS = [
    "Share/Unit acquired (On or before / after 31st Jan 2018)(1a)",
    "ISIN Code(2)",
    "Name of the Share/Unit(3)",
    "No. of Shares/Units(4)",
    "Sale-price per Share/Unit(5)",
    "Full Value of Consideration If shares/units are acquired on or before 31st January, 2018 (Total Sale Value) (4*5) or  If  shares/units are acquired after 31st January, 2018 - Please enter Full Value of Consideration (6) = 4 * 5",
    "Cost of acquisition without indexation (higher of 8 or 9)(7)",
    "Cost of acquisition(8)",
    "If the long term capital asset was acquired before 01.02.2018, Lower of 6 & 11(9)",
    "Fair Market Value per share/unit as on 31st January,2018(10)",
    "Total Fair Market Value as on 31st January, 2018 of capital asset as per section 55(2)(ac)- (4*10)(11)",
    "Expenditure wholly and exclusively in connection with transfer(12)",
    "Total deductions(13) = 7 + 12",
    "Balance(14) = 6 - 13",
]

###############################################################################
# HELPERS
###############################################################################


def round_rupee(value):
    """
    Round according to Income Tax rules.
    """

    return int(
        Decimal(str(value)).quantize(
            Decimal("1"),
            rounding=ROUND_HALF_UP,
        )
    )


def clean_name(name):
    """
    Remove all special characters because
    Income Tax CSV rejects them.
    """

    name = re.sub(r"[^A-Za-z0-9 ]", " ", str(name))
    name = re.sub(r"\s+", " ", name)
    return name.strip()


def parse_date(date_string):
    """
    Supports both stock and MF reports.
    """

    date_string = str(date_string).strip()

    formats = [
        "%d-%m-%Y",
        "%Y-%m-%d",
        "%d/%m/%Y",
        "%Y/%m/%d",
    ]

    for fmt in formats:
        try:
            return datetime.strptime(date_string, fmt)
        except ValueError:
            pass

    raise ValueError(f"Unsupported date format: {date_string}")


def is_after_31jan2018(purchase_date):

    return purchase_date > CUTOFF_DATE


###############################################################################
# AE RECORD
###############################################################################


def build_ae_row(
    sale_value,
    acquisition_cost,
):
    """
    Build one AE row according to
    Income Tax specifications.
    """

    sale_value = round_rupee(sale_value)

    acquisition_cost = round_rupee(acquisition_cost)

    transfer_expense = 0

    total_deduction = acquisition_cost

    balance = sale_value - total_deduction

    return {

        OUTPUT_HEADERS[0]: "AE",

        OUTPUT_HEADERS[1]: "INNOTREQUIRD",

        OUTPUT_HEADERS[2]: "CONSOLIDATED",

        OUTPUT_HEADERS[3]: "",

        OUTPUT_HEADERS[4]: "",

        OUTPUT_HEADERS[5]: sale_value,

        OUTPUT_HEADERS[6]: acquisition_cost,

        OUTPUT_HEADERS[7]: acquisition_cost,

        OUTPUT_HEADERS[8]: "",

        OUTPUT_HEADERS[9]: "",

        OUTPUT_HEADERS[10]: "",

        OUTPUT_HEADERS[11]: transfer_expense,

        OUTPUT_HEADERS[12]: total_deduction,

        OUTPUT_HEADERS[13]: balance,
    }


###############################################################################
# BE RECORD
###############################################################################


def build_be_row(
    isin,
    share_name,
    quantity,
    sale_price,
    sale_value,
    acquisition_cost,
    fmv,
):
    """
    Used only when purchase date
    <=31 Jan 2018.
    """

    total_fmv = round_rupee(quantity * fmv)

    sale_value = round_rupee(sale_value)

    lower = min(total_fmv, sale_value)

    acquisition_cost = round_rupee(acquisition_cost)

    cost_without_indexation = max(
        acquisition_cost,
        lower,
    )

    total_deduction = cost_without_indexation

    balance = sale_value - total_deduction

    return {

        OUTPUT_HEADERS[0]: "BE",

        OUTPUT_HEADERS[1]: isin,

        OUTPUT_HEADERS[2]: clean_name(share_name),

        OUTPUT_HEADERS[3]: round(quantity, 4),

        OUTPUT_HEADERS[4]: round(sale_price, 4),

        OUTPUT_HEADERS[5]: sale_value,

        OUTPUT_HEADERS[6]: cost_without_indexation,

        OUTPUT_HEADERS[7]: acquisition_cost,

        OUTPUT_HEADERS[8]: lower,

        OUTPUT_HEADERS[9]: round(fmv, 4),

        OUTPUT_HEADERS[10]: total_fmv,

        OUTPUT_HEADERS[11]: 0,

        OUTPUT_HEADERS[12]: total_deduction,

        OUTPUT_HEADERS[13]: balance,
    }


###############################################################################
# FILE TYPE DETECTION
###############################################################################


def detect_file_type(headers):

    headers = set(headers)

    if "Matched Quantity" in headers:
        return "mutual"

    if "Stock name" in headers:
        return "stock"

    return None

###############################################################################
# MUTUAL FUND PARSER
###############################################################################

def process_mutual_fund_csv(csv_file):
    """
    Reads one mutual fund gains CSV and returns Schedule 112A rows.
    """

    rows = []

    print(f"Reading Mutual Fund file : {csv_file.name}")

    with open(csv_file, newline="", encoding="utf-8-sig") as f:

        reader = csv.DictReader(f)

        for row in reader:

            # Skip blank lines
            if not row.get("Scheme Name"):
                continue

            # Ignore debt section
            if "Debt" in row.get("Scheme Name", ""):
                break

            try:

                purchase_date = parse_date(row["Purchase Date"])

                qty = float(row["Matched Quantity"])

                purchase_price = float(row["Purchase Price"])

                redeem_price = float(row["Redeem Price"])

                sale_value = qty * redeem_price

                acquisition_cost = qty * purchase_price

                # =====================================================
                # AE (Purchased after 31-Jan-2018)
                # =====================================================

                if is_after_31jan2018(purchase_date):

                    rows.append(
                        build_ae_row(
                            sale_value=sale_value,
                            acquisition_cost=acquisition_cost,
                        )
                    )

                # =====================================================
                # BE (Purchased before/on 31-Jan-2018)
                # =====================================================

                else:

                    grandfathered_nav = row.get(
                        "Grandfathered Nav",
                        "",
                    ).strip()

                    if grandfathered_nav == "":
                        print(
                            f"Skipping BE row because Grandfathered NAV missing "
                            f"({row['Scheme Name']})"
                        )
                        continue

                    rows.append(
                        build_be_row(
                            isin="INNOTAVAILAB",
                            share_name=row["Scheme Name"],
                            quantity=qty,
                            sale_price=redeem_price,
                            sale_value=sale_value,
                            acquisition_cost=acquisition_cost,
                            fmv=float(grandfathered_nav),
                        )
                    )

            except Exception as ex:

                print(
                    f"Skipping row in {csv_file.name}: {ex}"
                )

    print(f"  Added {len(rows)} rows")

    return rows


###############################################################################
# READ ALL MUTUAL FUND FILES
###############################################################################

def read_all_mutual_funds():

    output_rows = []

    for file in sorted(GAINS_FOLDER.glob("*.csv")):

        try:

            with open(
                file,
                newline="",
                encoding="utf-8-sig",
            ) as f:

                reader = csv.reader(f)

                headers = next(reader)

                if detect_file_type(headers) != "mutual":
                    continue

            output_rows.extend(
                process_mutual_fund_csv(file)
            )

        except Exception as ex:

            print(f"Error reading {file.name}: {ex}")

    return output_rows    


    ###############################################################################
# STOCK PARSER
###############################################################################

def process_stock_csv(csv_file):
    """
    Reads one stock gains CSV and returns Schedule 112A rows.
    """

    rows = []

    print(f"Reading Stock file : {csv_file.name}")

    with open(csv_file, newline="", encoding="utf-8-sig") as f:

        reader = csv.DictReader(f)

        for row in reader:

            try:

                purchase_date = parse_date(row["Buy date"])

                qty = float(row["Quantity"])

                buy_price = float(row["Buy price"])

                sell_price = float(row["Sell price"])

                buy_value = float(row["Buy value"])

                sell_value = float(row["Sell value"])

                isin = row["ISIN"].strip()

                stock_name = row["Stock name"].strip()

                # ---------------------------------------------------------
                # AE
                # ---------------------------------------------------------

                if is_after_31jan2018(purchase_date):

                    rows.append(
                        build_ae_row(
                            sale_value=sell_value,
                            acquisition_cost=buy_value,
                        )
                    )

                # ---------------------------------------------------------
                # BE
                # ---------------------------------------------------------

                else:

                    print(
                        f"WARNING: {stock_name} purchased before "
                        "31-Jan-2018."
                    )
                    print(
                        "Grandfathered FMV not available."
                    )
                    print(
                        "Skipping this record."
                    )

                    continue

            except Exception as ex:

                print(
                    f"Skipping stock row: {ex}"
                )

    print(f"  Added {len(rows)} rows")

    return rows


###############################################################################
# READ ALL STOCK FILES
###############################################################################

def read_all_stock_files():

    output_rows = []

    for file in sorted(GAINS_FOLDER.glob("*.csv")):

        try:

            with open(
                file,
                newline="",
                encoding="utf-8-sig",
            ) as f:

                reader = csv.reader(f)

                headers = next(reader)

                if detect_file_type(headers) != "stock":
                    continue

            output_rows.extend(
                process_stock_csv(file)
            )

        except Exception as ex:

            print(ex)

    return output_rows

    ###############################################################################
# WRITE OUTPUT
###############################################################################

def write_output(rows):

    if not rows:
        print("No rows generated.")
        return

    with open(
        OUTPUT_FILE,
        "w",
        newline="",
        encoding="utf-8-sig",
    ) as f:

        writer = csv.DictWriter(
            f,
            fieldnames=OUTPUT_HEADERS,
            extrasaction="ignore",
        )

        writer.writeheader()

        writer.writerows(rows)

    print()
    print("=" * 60)
    print(f"Generated : {OUTPUT_FILE}")
    print(f"Rows      : {len(rows)}")
    print("=" * 60)


###############################################################################
# MAIN
###############################################################################

def main():

    if not GAINS_FOLDER.exists():

        print(f"{GAINS_FOLDER} folder not found.")

        sys.exit(1)

    all_rows = []

    print()
    print("Processing Mutual Fund CSVs...")
    print()

    mf_rows = read_all_mutual_funds()

    all_rows.extend(mf_rows)

    print()
    print("Processing Stock CSVs...")
    print()

    stock_rows = read_all_stock_files()

    all_rows.extend(stock_rows)

    write_output(all_rows)


if __name__ == "__main__":
    main()