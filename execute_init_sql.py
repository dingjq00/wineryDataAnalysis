
from sqlalchemy import create_engine, text
import os

db_url = "postgresql://admin:password@localhost:5433/winery_db"
engine = create_engine(db_url)

sql_file = "init_distillation_db.sql"

if os.path.exists(sql_file):
    with open(sql_file, "r") as f:
        sql = f.read()
    
    with engine.connect() as conn:
        conn.execute(text(sql))
        conn.commit()
    print("Table created successfully.")
else:
    print(f"File {sql_file} not found.")
