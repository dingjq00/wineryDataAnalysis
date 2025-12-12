from src.data.query import get_multi_workshop_stats, get_unique_values
from src.services.ai_analysis import generate_comparison_report
import pandas as pd
import datetime

db_url = "postgresql://admin:password@localhost:5433/winery_db"
api_key = "sk-af713c71bd5e4b86b1e7c2e36be1044a"

print("1. Fetching Workshops...")
try:
    workshops = get_unique_values(db_url, "workshop")
    if len(workshops) < 2:
        print("Not enough workshops for comparison. Found:", workshops)
        exit(0)
    
    selected = workshops[:3]
    print(f"Selected: {selected}")
    
except Exception as e:
    print(f"Error fetching workshops: {e}")
    exit(1)

print("\n2. Fetching Stats...")
try:
    today = datetime.date.today()
    start = today - datetime.timedelta(days=30)
    end = today
    
    stats = get_multi_workshop_stats(db_url, selected, start, end)
    
    print("Summary:")
    print(stats['summary'])
    print("\nTrends (Head):")
    print(stats['trends'].head())
    print("\nTop Causes (Head):")
    print(stats['top_causes'].head())
    
    if stats['summary'].empty:
        print("No stats found.")
        exit(0)
        
except Exception as e:
    print(f"Error fetching stats: {e}")
    exit(1)

print("\n3. Generating AI Report...")
try:
    report = generate_comparison_report(api_key, stats)
    print("\n--- AI Report ---")
    print(report[:500] + "...") # Print first 500 chars
    print("-----------------")
    
except Exception as e:
    print(f"AI Failed: {e}")
