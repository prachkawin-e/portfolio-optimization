from pathlib import Path
import camelot
import pandas as pd

# Define project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Define PDF path
PDF_PATH = BASE_DIR / "data" / "SET50_SET100_H2_2026_revise.pdf"

# Read PDF
tables = camelot.read_pdf(
    str(PDF_PATH),
    pages="1-2",
    flavor="stream"
)

# Combine tables
df = pd.concat(
    [table.df for table in tables],
    ignore_index=True
)

# Clean data
df.columns = [
    "no",
    "ticker",
    "company_name",
    "sector"
]

df["no"] = pd.to_numeric(
    df["no"],
    errors="coerce"
)

df = df[df["no"].between(1, 50)]

df = df[
    ["ticker", "company_name", "sector"]
]

# Reset DataFrame index
df = df.reset_index(drop=True)

# Export CSV
OUTPUT_PATH = BASE_DIR / "data" / "set50_assets.csv"

df.to_csv(
    OUTPUT_PATH,
    index=False,
    encoding="utf-8-sig"
)

print(df)
print(f"Total stocks: {len(df)}")
print(f"Saved to: {OUTPUT_PATH}")

# Validate data
print("Total stocks:", len(df))
print("Unique tickers:", df["ticker"].nunique())
print("Missing values:")
print(df.isnull().sum())

print("Duplicate tickers:")
print(df[df["ticker"].duplicated()])