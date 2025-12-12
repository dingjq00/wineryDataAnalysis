from src.data.query import get_multi_workshop_stats, get_weekly_stats, get_unique_values
from src.services.ai_analysis import generate_comparison_report_v2
import pandas as pd
import datetime

db_url = "postgresql://admin:password@localhost:5433/winery_db"
api_key = "sk-af713c71bd5e4b86b1e7c2e36be1044a"

print("1. Fetching Workshops...")
try:
    workshops = get_unique_values(db_url, "workshop")
    selected = workshops[:3] if len(workshops) >= 3 else workshops
    print(f"Selected: {selected}")
except Exception as e:
    print(f"Error fetching workshops: {e}")
    exit(1)

print("\n2. Fetching V2 Stats...")
try:
    today = datetime.date.today()
    start = today - datetime.timedelta(days=30)
    end = today
    
    # Standard stats
    stats = get_multi_workshop_stats(db_url, selected, start, end)
    
    # Weekly stats
    weekly_stats = get_weekly_stats(db_url, selected, start, end)
    
    print("\nWeekly Counts (Head):")
    print(weekly_stats['counts'].head())
    print("\nWeekly Growth (Head):")
    print(weekly_stats['growth'].head())
    
    if weekly_stats['counts'].empty:
        print("No weekly stats found.")
        exit(0)
        
except Exception as e:
    print(f"Error fetching V2 stats: {e}")
    exit(1)

print("\n3. Generating AI Report V2...")
try:
    report = generate_comparison_report_v2(api_key, stats, weekly_stats)
    print("\n--- AI Report V2 ---")
    print(report[:800] + "...") 
    print("-----------------")
    
except Exception as e:
    print(f"AI Failed: {e}")
