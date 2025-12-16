from pathlib import Path
import os
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent

RAW_PATH = BASE_DIR / "data" / "raw" / "used_cars_raw.csv"
CLEAN_PATH = BASE_DIR / "data" / "processed" / "used_cars_clean.csv"


def main():
    """Clean the raw used car dataset and write a processed CSV.

        Reads:
            data/raw/used_cars_raw.csv

        Writes:
            data/processed/used_cars_clean.csv

        Cleaning includes:
            - trimming whitespace
            - coercing numeric columns (price/year/odometer)
            - filtering unrealistic values
            - normalizing text columns
            - dropping duplicates by url (if present)
        """

    print("[INFO] starting data cleaning...")
    print("[INFO] loading raw data from", RAW_PATH)
    df = pd.read_csv(RAW_PATH)
    print("[INFO] raw shape:", df.shape)
    print(df.head())  # 看前 5 行

    str_cols = df.select_dtypes(include=["object"]).columns
    df[str_cols] = df[str_cols].apply(lambda s: s.str.strip())

    for col in ["price", "year", "odometer"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.dropna(subset=["price"])

    mask_price = (df["price"] >= 500) & (df["price"] <= 200000)
    df = df.loc[mask_price]

    if "year" in df.columns:
        mask_year = df["year"].isna() | (
            (df["year"] >= 1980) & (df["year"] <= 2026)
        )
        df = df.loc[mask_year]

    if "odometer" in df.columns:
        mask_odo = df["odometer"].isna() | (
            (df["odometer"] >= 0) & (df["odometer"] <= 500000)
        )
        df = df.loc[mask_odo]

    for col in ["city", "manufacturer", "fuel"]:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip().str.lower()

    if "url" in df.columns:
        df = df.drop_duplicates(subset="url")

    sort_cols = [c for c in ["city", "year", "price"] if c in df.columns]
    if sort_cols:
        df = df.sort_values(by=sort_cols)

    os.makedirs(os.path.dirname(CLEAN_PATH), exist_ok=True)
    df.to_csv(CLEAN_PATH, index=False)
    print("[INFO] saved cleaned data to", CLEAN_PATH)


if __name__ == "__main__":
    main()
