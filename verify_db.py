import os
from sqlalchemy import create_engine, text

# Force IPv4
db_url = "postgresql://admin:password@localhost:5433/winery_db"
engine = create_engine(db_url)

try:
    with engine.connect() as conn:
        result = conn.execute(text("SELECT count(*) FROM workshop_alerts"))
        count = result.scalar()
        print(f"Row count in workshop_alerts: {count}")
        
        result = conn.execute(text("SELECT * FROM workshop_alerts LIMIT 5"))
        print("Sample data:")
        for row in result:
            print(row)
except Exception as e:
    print(f"Error querying DB: {e}")
