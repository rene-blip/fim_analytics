
import pandas as pd

VALID_SEGMENTS = {
    "Retail & Gifts",
    "Corporate",
    "Events & Installations",
    "Landscaping"
}

SEGMENT_MAPPING = {
    "retail & gifts": "Retail & Gifts",
    "retail": "Retail & Gifts",
    "corporate": "Corporate",
    "events & installations": "Events & Installations",
    "events": "Events & Installations",
    "landscaping": "Landscaping"
}


def validate_manual_sales(df):
    df = df.copy()
    errors = []
    warnings = []

    # 1. Standardise text fields
    for col in ["Record_ID", "Item_Code", "Notes"]:
        df[col] = (
            df[col]
            .astype("string")
            .str.strip()
            .replace("", pd.NA)
        )

    # 2. Standardise business segments
    segments = (
        df["Segment_Provisional"]
        .astype("string")
        .str.strip()
        .str.lower()
    )

    df["Segment_Provisional"] = segments.map(
        SEGMENT_MAPPING
    )

    invalid_segments = (
        df["Segment_Provisional"].isna()
    )

    if invalid_segments.any():
        errors.append(
            f"{invalid_segments.sum()} invalid segments"
        )

    # 3. Validate Record_ID
    if df["Record_ID"].isna().any():
        errors.append("Missing Record_ID")

    if df["Record_ID"].duplicated().any():
        errors.append("Duplicate Record_ID")

    parts = df["Record_ID"].str.extract(
        r"^FIM-(\d{4})-(\d{4})$"
    )

    id_year = pd.to_numeric(parts[0], errors="coerce")
    id_number = pd.to_numeric(parts[1], errors="coerce")
    record_year = pd.to_numeric(
        df["Year"], errors="coerce"
    )

    if parts.isna().any(axis=1).any():
        errors.append("Invalid Record_ID format")

    if (id_year.ne(record_year) & id_year.notna()).any():
        errors.append("Record_ID year mismatch")

    # Check sequential numbering within each year
    for year in record_year.dropna().unique():
        numbers = sorted(
            id_number[record_year == year]
            .dropna()
            .astype(int)
            .tolist()
        )

        expected = list(range(1, len(numbers) + 1))

        if numbers != expected:
            errors.append(
                f"Invalid ID sequence for {int(year)}"
            )

    # 4. Item_Code OR Notes must exist
    missing_details = (
        df["Item_Code"].isna()
        & df["Notes"].isna()
    )

    if missing_details.any():
        errors.append(
            f"{missing_details.sum()} records missing "
            "both Item_Code and Notes"
        )

    # 5. Validate revenue
    amounts = pd.to_numeric(
        df["Recorded_Amount_SGD"],
        errors="coerce"
    )

    if amounts.isna().any():
        errors.append("Missing or invalid revenue")

    if amounts.lt(0).any():
        errors.append("Negative revenue detected")

    # 6. Validate dates
    months = pd.to_datetime(
        df["Month"].astype("string").str.strip(),
        format="%B",
        errors="coerce"
    ).dt.month

    if months.isna().any():
        errors.append("Invalid or missing month")

    days = pd.to_numeric(df["Day"], errors="coerce")

    if (df["Day"].notna() & days.isna()).any():
        errors.append("Non-numeric day")

    if days.isna().any():
        warnings.append(
            f"{days.isna().sum()} records missing exact day"
        )

    dates = pd.to_datetime(
        pd.DataFrame({
            "year": record_year,
            "month": months,
            "day": days.fillna(1)
        }),
        errors="coerce"
    )

    if dates.isna().any():
        errors.append("Invalid calendar date")

    if (days.notna() & days.mod(1).ne(0)).any():
        errors.append("Day must be a whole number")

    # 7. Validate quantities
    quantities = pd.to_numeric(
        df["Quantity"], errors="coerce"
    )

    if (
        df["Quantity"].notna()
        & quantities.isna()
    ).any():
        errors.append("Non-numeric quantity")

    if quantities.dropna().le(0).any():
        errors.append("Invalid quantity")

    if (
        quantities.dropna().mod(1) != 0
    ).any():
        errors.append("Quantity must be an integer")

    if quantities.isna().any():
        warnings.append(
            f"{quantities.isna().sum()} missing quantities"
        )

    # 8. Report results
    for warning in warnings:
        print("WARNING:", warning)

    if errors:
        for error in errors:
            print("ERROR:", error)

        raise ValueError("Data validation failed")

    print("Data validation passed!")

    return df
