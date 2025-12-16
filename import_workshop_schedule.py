"""
Import workshop schedule data from Excel to PostgreSQL
"""
import pandas as pd
from sqlalchemy import create_engine, text
import re
from datetime import datetime

# Database connection
db_url = "postgresql://admin:password@localhost:5433/winery_db"
engine = create_engine(db_url)

# Read Excel file
excel_path = "data/raw/各车间转排时间.xlsx"
df = pd.read_excel(excel_path)

print(f"Read {len(df)} workshops from Excel")
print(f"Columns: {df.columns.tolist()}")

# Prepare data for insertion
records = []

def parse_date(date_str):
    """Parse date string in format '2025.9.10' to datetime.date"""
    if pd.isna(date_str):
        return None
    if isinstance(date_str, str):
        # Handle format like '2025.9.10'
        parts = date_str.split('.')
        if len(parts) == 3:
            year, month, day = int(parts[0]), int(parts[1]), int(parts[2])
            return datetime(year, month, day).date()
    return None

# Iterate through each workshop
for idx, row in df.iterrows():
    workshop = row['车间']
    
    # Process each shift (6 shifts max)
    for shift_num in range(1, 7):
        # Column names vary slightly
        if shift_num == 1:
            start_col = '第一排次开始时间'
            end_col = '第一排结束时间'
        else:
            start_col = f'第{["", "二", "三", "四", "五", "六"][shift_num-1]}排开始时间'
            end_col = f'第{["", "二", "三", "四", "五", "六"][shift_num-1]}排次结束时间'
        
        if start_col in row.index and end_col in row.index:
            start_date = parse_date(row[start_col])
            end_date = parse_date(row[end_col])
            
            # Only add if at least one date is present
            if start_date is not None or end_date is not None:
                records.append({
                    'workshop_name': workshop,
                    'shift_number': shift_num,
                    'start_date': start_date,
                    'end_date': end_date
                })

# Create DataFrame for database insertion
schedule_df = pd.DataFrame(records)

print(f"\nPrepared {len(schedule_df)} schedule records")
print("\nSample records:")
print(schedule_df.head(20))

# Insert into database
# Delete existing data first
with engine.connect() as conn:
    conn.execute(text("DELETE FROM workshop_schedule"))
    conn.commit()
    print("\nDeleted existing records")

# Insert new data
schedule_df.to_sql('workshop_schedule', engine, if_exists='append', index=False)
print(f"\nInserted {len(schedule_df)} records into workshop_schedule table")

# Verify
with engine.connect() as conn:
    result = conn.execute(text("SELECT COUNT(*) FROM workshop_schedule"))
    count = result.fetchone()[0]
    print(f"\nVerification: Total records in table: {count}")
    
    result = conn.execute(text("""
        SELECT workshop_name, shift_number, start_date, end_date 
        FROM workshop_schedule 
        ORDER BY workshop_name, shift_number 
        LIMIT 10
    """))
    print("\nSample records from database:")
    for row in result:
        print(f"  {row}")

print("\nImport completed successfully!")

