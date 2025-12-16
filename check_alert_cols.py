import pandas as pd
from sqlalchemy import create_engine, text

db_url = "postgresql://admin:password@localhost:5433/winery_db"
engine = create_engine(db_url)

try:
    with engine.connect() as conn:
        cols = conn.execute(text("SELECT column_name FROM information_schema.columns WHERE table_name = 'alert_details';"))
        print("Columns:", [row[0] for row in cols])
        # Sample data
        sample = pd.read_sql("SELECT * FROM alert_details LIMIT 1", conn)
        print(sample)
except Exception as e:
    print(f"Error: {e}")
