import pandas as pd
import sys
from sqlalchemy import create_engine
import os

def parse_and_load(file_path, db_url):
    print(f"Reading file: {file_path}")
    # Read the full file
    df = pd.read_excel(file_path)
    
    # The file has repeated blocks of (Date, Workshop, Alerts) separated by empty columns
    # We will extract them block by block and concatenate
    
    # Identify the 'Time' like columns
    time_cols = [c for c in df.columns if '时间' in str(c) or 'Date' in str(c)]
    
    normalized_data = []
    
    # We assume the structure is: [Time, Workshop, Count, Empty, Time, Workshop, Count, Empty, ...]
    # Or based on column names: 时间, 车间, 预警总数, ...
    
    # Let's iterate through columns in chunks of 4 (Time, Workshop, Count, Separator)
    # However, the last chunk might not have a separator.
    # Based on inspection: 
    # Group 1: col 0, 1, 2
    # Group 2: col 4, 5, 6
    # Group 3: col 8, 9, 10
    
    # A safer way is to look for the "Time" columns and grab the next 2 columns
    
    for col in df.columns:
        if '时间' in str(col):
            # Find the index of this column
            idx = df.columns.get_loc(col)
            
            # Assuming strictly: Time, Workshop, Count
            if idx + 2 < len(df.columns):
                sub_df = df.iloc[:, idx:idx+3].copy()
                sub_df.columns = ['date', 'workshop', 'alert_count']
                
                # Drop rows where date is NaN (if any)
                sub_df = sub_df.dropna(subset=['date'])
                
                normalized_data.append(sub_df)
    
    if not normalized_data:
        print("No data found to parse.")
        return

    final_df = pd.concat(normalized_data, ignore_index=True)
    
    # Clean up data
    # Ensure date is datetime
    final_df['date'] = pd.to_datetime(final_df['date'], errors='coerce')
    # Ensure numbers
    final_df['alert_count'] = pd.to_numeric(final_df['alert_count'], errors='coerce').fillna(0)
    
    print(f"Parsed {len(final_df)} records.")
    print("Sample:\n", final_df.head())
    
    # Load to DB
    print(f"Connecting to DB...")
    engine = create_engine(db_url)
    
    table_name = 'workshop_alerts'
    final_df.to_sql(table_name, engine, if_exists='replace', index=False)
    print(f"Successfully loaded data into table '{table_name}'.")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python ingest_excel.py <file_path>")
        sys.exit(1)
        
    file_path = sys.argv[1]
    
    db_url = os.getenv("DATABASE_URL")
    if not db_url:
        print("Error: DATABASE_URL environment variable not set.")
        print("Example: postgresql://user:password@localhost:5432/dbname")
        sys.exit(1)
        
    parse_and_load(file_path, db_url)
