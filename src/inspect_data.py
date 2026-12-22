from pathlib import Path
import pandas as pd

#To Locate the project and data folders
PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data"

print("=" * 60)
print("          ZIPPTO NIGHT OWL - DATA INSPECTION")
print("=" * 60)

#To find all CSV files inside the data folder
csv_files = list(DATA_DIR.rglob("*.csv"))

if not csv_files:
    raise FileNotFoundError(
        f"No CSV files found inside {DATA_DIR}"
    )

# To inspect each CSV file
for file_path in sorted(csv_files):

    print("\n" + "=" * 60)
    print(f"FILE: {file_path.name}")
    print("=" * 60)

    df = pd.read_csv(file_path, low_memory=False)

    print(f"\nRows: {df.shape[0]:,}")
    print(f"Columns: {df.shape[1]}")

    print("\nColumn names:")
    print(df.columns.tolist())

    print("\nData types:")
    print(df.dtypes.to_string())

    print("\nMissing values:")
    print(df.isna().sum().to_string())

    print("\nFirst 3 records:")
    print(df.head(3).to_string(index=False))

print("\n" + "=" * 60)
print("DATA INSPECTION COMPLETED")
print("=" * 60)