from src.data.query import get_alert_causes, get_unique_values
from src.services.ai_analysis import analyze_root_causes
import pandas as pd

# DB and Key
db_url = "postgresql://admin:password@localhost:5433/winery_db"
api_key = "sk-af713c71bd5e4b86b1e7c2e36be1044a"

print("1. Fetching Workshops...")
try:
    workshops = get_unique_values(db_url, "workshop")
    if not workshops:
        print("No workshops found.")
        exit(1)
    
    selected_workshop = workshops[2] # Pick one, e.g. "六车间"
    print(f"Selected Workshop: {selected_workshop}")
    
except Exception as e:
    print(f"Error fetching workshops: {e}")
    exit(1)

print("\n2. Fetching Alert Logs...")
try:
    logs_df = get_alert_causes(db_url, selected_workshop, limit=10) # Limit to 10 for quick test
    print(f"Fetched {len(logs_df)} logs.")
    if logs_df.empty:
        print("No logs found for this workshop.")
        exit(0)
    print("Sample Log:", logs_df.iloc[0]['alert_content'])
    
except Exception as e:
    print(f"Error fetching logs: {e}")
    exit(1)

print("\n3. Calling Gemini AI...")
try:
    result = analyze_root_causes(api_key, logs_df)
    print("\n--- AI Analysis Result ---")
    print(result)
    print("--------------------------")
    
except Exception as e:
    print(f"AI Analysis Failed: {e}")
