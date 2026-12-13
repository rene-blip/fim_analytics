
import pandas as pd
import re
from pathlib import Path
from validate_data import validate_manual_sales

# 1. Locate the Excel workbook
BASE_DIR = Path(__file__).resolve().parent.parent
file_path = BASE_DIR / "data" / "Flowers_In_Mind_Finance.xlsx"

if not file_path.exists():
    raise FileNotFoundError(f"Excel file not found: {file_path}")

# 2. Read available worksheets
excel = pd.ExcelFile(file_path)

print("Available worksheets:")
print(excel.sheet_names)

# 3. Automatically detect manual sales worksheets
manual_sheets = sorted(
    sheet for sheet in excel.sheet_names
    if re.fullmatch(r"Manual_Sales_\d{4}", sheet)
)

if not manual_sheets:
    raise ValueError("No manual sales worksheets found")

# 4. Inspect and validate manual sales
for sheet in manual_sheets:

    df = pd.read_excel(
        file_path,
        sheet_name=sheet
    )

    print(f"\n--- {sheet} ---")
    print("Total records:", len(df))

    # Apply reusable validation rules
    clean_df = validate_manual_sales(df)

    print("\nMissing values:")
    print(clean_df.isna().sum())

    print("\nTotal recorded revenue (SGD):")
    print(round(clean_df["Recorded_Amount_SGD"].sum(), 2))

# 5. Inspect Shopify datasets
shopify_sheets = [
    "Shopify_Orders",
    "Shopify_Line_Items"
]

for sheet in shopify_sheets:

    df = pd.read_excel(
        file_path,
        sheet_name=sheet
    )

    print(f"\n--- {sheet} ---")
    print("Total records:", len(df))

    print("\nMissing values:")
    print(df.isna().sum())

print("\nData inspection completed!")
