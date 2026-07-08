# Capital Gains Schedule 112A CSV Generator

This project generates a **Schedule 112A import CSV** for the Income Tax Portal from your broker/AMC capital gains reports.

It supports:

- ✅ Stocks
- ✅ Mutual Funds
- ✅ Multiple CSV files
- ✅ Automatic merge into a single output
- ✅ Generates import-ready CSV

---

# Folder Structure

```
project/
│
├── generate_112a.py
├── requirements.txt
├── README.md
│
├── gains/
│   ├── stocks.csv
│   ├── mutualfund1.csv
│   ├── mutualfund2.csv
│   ├── zerodha.csv
│   └── cams.csv
│
└── output/
    └── schedule112a.csv
```

You can place **any number of CSV files** inside the `gains` folder.

The script automatically reads all of them.

---

# Supported Input Formats

## Mutual Fund

Headers like:

```
Scheme Name
Scheme Code
Purchase Date
Matched Quantity
Purchase Price
Redeem Date
Redeem Price
Long Term-Capital Gain
```

Example

```
Scheme Name,Scheme Code,Purchase Date,Matched Quantity,Purchase Price,RedeemPrice
ICICI Technology,120594,2023-04-05,15.778,145.33,188.62
```

---

## Stock

Headers like

```
Stock name
ISIN
Quantity
Buy date
Buy price
Sell date
Sell price
```

Example

```
Stock name,ISIN,Quantity,Buy date,Buy price,Sell date,Sell price
COAL INDIA LTD,INE522F01014,4,02-06-2021,149.15,09-03-2026,437.20
```

---

# Installation

This project uses **uv**.

Create virtual environment

```bash
uv venv
```

Install packages

```bash
uv sync
```

or

```bash
uv pip install -r requirements.txt
```

---

# Run

Simply execute

```bash
python generate_112a.py
```

or

```bash
uv run generate_112a.py
```

---

# Output

The generated file will be

```
output/schedule112a.csv
```

This CSV can be uploaded to the Income Tax portal under

```
Schedule 112A
→ Import CSV
```

---

# Calculations

For every transaction the script calculates

## Sale Value

```
Quantity × Sell Price
```

Example

```
4 × 437.20

=

1748.80
```

---

## Cost of Acquisition

```
Quantity × Buy Price
```

Example

```
4 × 149.15

=

596.60
```

---

## FMV

For assets purchased **after 31-Jan-2018**

```
Blank
```

For assets purchased **before 31-Jan-2018**

```
Needs Jan 31 2018 FMV
```

The script leaves these fields blank.

---

## Expenditure

```
0
```

---

## Total Deductions

```
Cost + Expenditure
```

---

## Balance

```
Sale Value − Total Deductions
```

---

# Automatically Detected

The script automatically detects whether a CSV is

- Stock
- Mutual Fund

based on its column names.

No configuration is required.

---

# Multiple Files

You can keep

```
gains/

cams1.csv
cams2.csv
groww.csv
zerodha.csv
upstox.csv
icici.csv
```

The script combines all transactions into a single Schedule 112A CSV.

---

# Notes

For assets purchased after **31 January 2018**, the Income Tax Portal requires only:

- Quantity
- Sale Price
- Sale Value
- Cost
- Deductions
- Balance

Grandfathering fields are intentionally left blank.

---

# Requirements

Python 3.11+

Packages

- pandas
- openpyxl

Install using

```bash
uv sync
```

---

# Future Improvements

Planned features include:

- CAMS PDF support
- Zerodha Tax P&L support
- Groww export support
- Upstox export support
- Auto ISIN lookup for Mutual Funds
- Direct Income Tax JSON generation
- Validation report
- Duplicate transaction detection
- Capital gains summary report

---