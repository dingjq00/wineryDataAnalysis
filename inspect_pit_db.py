from sqlalchemy import create_engine, text
import pandas as pd

db_url = "postgresql://admin:password@localhost:5433/winery_db"
engine = create_engine(db_url)

sql = "SELECT * FROM pit_inspection LIMIT 5"
df = pd.read_sql(text(sql), engine)

print("--- Data Sample ---")
print(df.to_string())
print("\n--- Data Types ---")
print(df.dtypes)
print("\n--- Columns ---")
print(df.columns.tolist())
