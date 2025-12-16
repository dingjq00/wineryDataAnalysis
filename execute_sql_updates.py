
import os
from sqlalchemy import create_engine, text

# Database connection URL
db_url = "postgresql://admin:password@localhost:5433/winery_db"
engine = create_engine(db_url)

sql_file = 'update_workshops.sql'

if not os.path.exists(sql_file):
    print(f"File {sql_file} not found!")
    exit(1)

print(f"Reading SQL from {sql_file}...")
with open(sql_file, 'r') as f:
    sql_content = f.read()

# Split into individual statements
statements = [s.strip() for s in sql_content.split(';') if s.strip()]

print(f"Found {len(statements)} statements to execute.")

try:
    with engine.begin() as conn:  # engine.begin() starts a transaction
        for i, statement in enumerate(statements):
            conn.execute(text(statement))
            if (i + 1) % 10 == 0:
                print(f"Executed {i + 1}/{len(statements)} statements...")
        print("All statements executed successfully. Transaction committed.")
except Exception as e:
    print(f"Error during execution: {e}")
    print("Transaction rolled back.")
