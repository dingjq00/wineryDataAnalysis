
from sqlalchemy import create_engine, text
import pandas as pd

db_url = "postgresql://admin:password@localhost:5433/winery_db"
engine = create_engine(db_url)

try:
    with engine.connect() as conn:
        print("--- workshop_sorting content ---")
        df = pd.read_sql("SELECT * FROM workshop_sorting", conn)
        print(df.to_string())
except Exception as e:
    print(f"Error: {e}")
