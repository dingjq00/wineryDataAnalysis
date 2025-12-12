from src.data.query import get_multi_workshop_stats, get_weekly_stats, get_unique_values
from src.services.ai_analysis import generate_comparison_report_gemini
import pandas as pd
import datetime

db_url = "postgresql://admin:password@localhost:5433/winery_db"
gemini_key = "sk-rN1by65lNFFOYmXoX9Dg5w2v0YCk7YkhA1lFYKUVLODaF3Dj"

print("1. Fetching Stats...")
try:
    workshops = ['三车间', '五车间', '六车间']
    today = datetime.date.today()
    start = today - datetime.timedelta(days=30)
    end = today
    
    stats = get_multi_workshop_stats(db_url, workshops, start, end)
    weekly_stats = get_weekly_stats(db_url, workshops, start, end)
    
except Exception as e:
    print(f"Error fetching stats: {e}")
    exit(1)

print("\n2. Calling Gemini Pro 3 (API)...")
try:
    report = generate_comparison_report_gemini(gemini_key, stats, weekly_stats)
    print("\n--- Gemini Report ---")
    print(report[:500] + "...") 
    print("-----------------")
    
    if "Gemini API Error" in report or "Failed" in report:
        print("API Call likely failed.")
        exit(1)
        
except Exception as e:
    print(f"Gemini Test Failed: {e}")
    exit(1)
