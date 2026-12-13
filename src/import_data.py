
import os
import re
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

from validate_data import validate_manual_sales


# 1. Locate project files and load credentials
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

excel_path = BASE_DIR / "data" / "Flowers_In_Mind_Finance.xlsx"

if not excel_path.exists():
    raise FileNotFoundError(f"Excel file not found: {excel_path}")


# 2. Automatically detect manual sales worksheets
excel = pd.ExcelFile(excel_path)

manual_sheets = sorted(
    sheet for sheet in excel.sheet_names
    if re.fullmatch(r"Manual_Sales_\d{4}", sheet)
)

if not manual_sheets:
    raise ValueError("No manual sales worksheets found")


# 3. Read and validate all available years
dataframes = []

for sheet in manual_sheets:
    df = pd.read_excel(excel_path, sheet_name=sheet)

    # Validate and retain cleaned data
    df = validate_manual_sales(df)

    # Ensure the year matches the worksheet name
    expected_year = int(sheet.rsplit("_", 1)[1])

    if not (df["Year"] == expected_year).all():
        raise ValueError(f"Year mismatch in {sheet}")

    dataframes.append(df)

    print(f"{sheet}: {len(df)} records validated")


# 4. Combine manual sales
sales = pd.concat(dataframes, ignore_index=True)

if sales["Record_ID"].duplicated().any():
    raise ValueError("Duplicate Record_ID across years")

# Rename columns to match PostgreSQL
sales.columns = sales.columns.str.lower()

# Convert numeric fields
sales["day"] = pd.to_numeric(
    sales["day"], errors="coerce"
).astype("Int64")

sales["quantity"] = pd.to_numeric(
    sales["quantity"], errors="coerce"
).astype("Int64")

sales["recorded_amount_sgd"] = pd.to_numeric(
    sales["recorded_amount_sgd"], errors="raise"
)

# Match PostgreSQL table columns
columns = [
    "record_id",
    "year",
    "month",
    "day",
    "customer_or_channel",
    "item_code",
    "notes",
    "recorded_amount_sgd",
    "segment_provisional",
    "record_type",
    "source",
    "quantity"
]

sales = sales[columns]


# 5. Read Shopify datasets
shopify_sheets = {
    "Shopify_Orders": "shopify_orders",
    "Shopify_Line_Items": "shopify_line_items"
}

shopify_data = {}

for sheet_name, table_name in shopify_sheets.items():

    df = pd.read_excel(
        excel_path,
        sheet_name=sheet_name,
        dtype={"Order_ID": "string"}
    )

    df.columns = df.columns.str.lower()

    shopify_data[table_name] = df

    print(f"{sheet_name}: {len(df)} records prepared")


# 6. Connect to PostgreSQL
db_url = URL.create(
    "postgresql+psycopg",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST"),
    port=int(os.getenv("DB_PORT", "5432")),
    database=os.getenv("DB_NAME")
)

engine = create_engine(db_url)


# 7. Import all datasets in one transaction
with engine.begin() as connection:

    # Refresh manual sales
    connection.execute(
        text("DELETE FROM raw.manual_sales")
    )

    sales.to_sql(
        name="manual_sales",
        con=connection,
        schema="raw",
        if_exists="append",
        index=False,
        chunksize=500
    )

    manual_count = connection.execute(
        text("SELECT COUNT(*) FROM raw.manual_sales")
    ).scalar_one()

    if manual_count != len(sales):
        raise ValueError("Manual sales row count mismatch")

    print(f"Manual sales imported: {manual_count}")

    # Refresh Shopify tables
    for table_name, df in shopify_data.items():

        connection.execute(
            text(f"DELETE FROM raw.{table_name}")
        )

        df.to_sql(
            name=table_name,
            con=connection,
            schema="raw",
            if_exists="append",
            index=False,
            chunksize=500
        )

        count = connection.execute(
            text(f"SELECT COUNT(*) FROM raw.{table_name}")
        ).scalar_one()

        if count != len(df):
            raise ValueError(
                f"Row count mismatch: {table_name}"
            )

        print(f"{table_name} imported: {count}")


print("\nAll datasets imported successfully!")
