import pandas as pd
from sqlalchemy import create_engine, text

db_url = "postgresql://admin:password@localhost:5433/winery_db"
engine = create_engine(db_url)

try:
    with engine.connect() as conn:
        # Check if table exists
        result = conn.execute(text("SELECT to_regclass('public.workshop_sorting');"))
        if result.scalar():
            print("Table 'workshop_sorting' exists.")
            # Get columns
            cols = conn.execute(text("SELECT column_name FROM information_schema.columns WHERE table_name = 'workshop_sorting';"))
            print("Columns:", [row[0] for row in cols])
            # Show sample
            sample = pd.read_sql("SELECT * FROM workshop_sorting LIMIT 5", conn)
            print(sample)
        else:
            print("Table 'workshop_sorting' does NOT exist.")
except Exception as e:
    print(f"Error: {e}")
