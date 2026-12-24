
from pathlib import Path
import duckdb

# 1. Locate the project folder
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# 2. Define database and dataset paths
DATABASE_PATH = PROJECT_ROOT / "zippto_analysis.duckdb"
ORDERS_PATH = PROJECT_ROOT / "data" / "processed" / "orders_analysis_ready.csv"

STORES_PATH = (
    PROJECT_ROOT
    / "data"
    / "1797833337810-zippto_night_owl_v1.1"
    / "stores.csv"
)

# 3. Check whether files exist
if not ORDERS_PATH.exists():
    raise FileNotFoundError(f"Orders file not found: {ORDERS_PATH}")

if not STORES_PATH.exists():
    raise FileNotFoundError(f"Stores file not found: {STORES_PATH}")

# 4. Connect to DuckDB
con = duckdb.connect(str(DATABASE_PATH))

print("Connected to DuckDB successfully!")

# 5. Load cleaned orders
con.execute("""
    CREATE OR REPLACE TABLE orders AS
    SELECT *
    FROM read_csv_auto(?)
""", [str(ORDERS_PATH)])

print("\nOrders table created successfully!")
print("Total orders:", con.execute(
    "SELECT COUNT(*) FROM orders"
).fetchone()[0])

# 6. Load stores
con.execute("""
    CREATE OR REPLACE TABLE stores AS
    SELECT *
    FROM read_csv_auto(?)
""", [str(STORES_PATH)])

print("\nStores table created successfully!")
print("Total stores:", con.execute(
    "SELECT COUNT(*) FROM stores"
).fetchone()[0])

# 7. Inspect store columns
print("\nStore table columns:")
print(con.execute("DESCRIBE stores").df().to_string(index=False))

# 8. Display sample stores
print("\nFirst 5 stores:")
print(
    con.execute("SELECT * FROM stores LIMIT 5")
    .df()
    .to_string(index=False)
)

# 9. Close connection
con.close()

print("\nDatabase connection closed.")
