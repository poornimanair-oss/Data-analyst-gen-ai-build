
from pathlib import Path
import duckdb

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATABASE_PATH = PROJECT_ROOT / "zippto_analysis.duckdb"
SQL_FILE = PROJECT_ROOT / "sql" / "08_night_store_validation.sql"

con = duckdb.connect(str(DATABASE_PATH), read_only=True)

sql_queries = SQL_FILE.read_text(encoding="utf-8")

# Split and execute each SQL statement
statements = [
    statement.strip()
    for statement in sql_queries.split(";")
    if statement.strip()
]

for number, statement in enumerate(statements, start=1):
    print(f"\n{'=' * 50}")
    print(f"QUERY {number}")
    print("=" * 50)

    result = con.execute(statement).df()
    print(result.to_string(index=False))

con.close()
print("\nAll SQL validation queries executed successfully!")
