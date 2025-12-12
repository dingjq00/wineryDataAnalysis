from src.data.query import get_workshop_stats, get_unique_values
import pandas as pd

db_url = "postgresql://admin:password@localhost:5433/winery_db"

print("Checking Workshops...")
workshops = get_unique_values(db_url, "workshop")
if not workshops:
    print("No workshops found.")
    exit(1)

test_workshop = workshops[2]
print(f"Testing stats for: {test_workshop}")

try:
    stats = get_workshop_stats(db_url, test_workshop)
    print(f"Total Alerts: {stats['total']}")
    print(f"Alert Types:\n{stats['by_type'].head()}")
    print(f"Alert Trend:\n{stats['trend'].head()}")
except Exception as e:
    print(f"Error: {e}")
