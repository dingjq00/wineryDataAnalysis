from src.data.query import get_unique_values, get_alert_details
import os

db_url = "postgresql://admin:password@localhost:5433/winery_db"

print("Testing get_unique_values...")
try:
    workshops = get_unique_values(db_url, "workshop")
    print(f"Unique Workshops: {workshops}")
except Exception as e:
    print(f"Error getting workshops: {e}")

print("\nTesting get_alert_details (All)...")
try:
    df = get_alert_details(db_url)
    print(f"Total rows: {len(df)}")
except Exception as e:
    print(f"Error getting details: {e}")

print("\nTesting get_alert_details (Filter Workshop)...")
if workshops:
    first_shop = workshops[0]
    try:
        df = get_alert_details(db_url, workshop=first_shop)
        print(f"Rows for {first_shop}: {len(df)}")
    except Exception as e:
        print(f"Error filtering: {e}")
