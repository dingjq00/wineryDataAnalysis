import os
from sqlalchemy import create_engine, text

# Force IPv4 and Port 5433
db_url = "postgresql://admin:password@localhost:5433/winery_db"
engine = create_engine(db_url)

try:
    with engine.connect() as conn:
        result = conn.execute(text("SELECT count(*) FROM alert_details"))
        count = result.scalar()
        print(f"Row count in alert_details: {count}")
        
        result = conn.execute(text("SELECT * FROM alert_details LIMIT 3"))
        print("\nSample data:")
        for row in result:
            print(row)
except Exception as e:
    print(f"Error querying DB: {e}")
