
from sqlalchemy import create_engine, text
import pandas as pd

db_url = "postgresql://admin:password@localhost:5433/winery_db"
engine = create_engine(db_url)

try:
    with engine.connect() as conn:
        result = conn.execute(text("SELECT workshop_name FROM workshop_sorting"))
        for row in result:
            print(repr(row[0]))
except Exception as e:
    print(f"Error: {e}")
