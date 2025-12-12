import pandas as pd
import sys
from sqlalchemy import create_engine
import os

def parse_and_load_new_details(file_path, db_url):
    print(f"Reading file: {file_path}")
    
    try:
        df = pd.read_excel(file_path)
        print(f"Loaded {len(df)} rows.")
        
        # Mapping based on inspection
        # '车间', '预警等级', '工艺', '预警参数', '预警内容', '预警时间', '处理完毕时间', '处理时长(min)', '责任人', '处理人', '处理时间', '处理内容'
        
        rename_map = {
            '车间': 'workshop',
            '预警等级': 'alert_level',
            '工艺': 'process_stage',
            '预警参数': 'alert_parameter',
            '预警内容': 'alert_content',
            '预警时间': 'alert_time',  # Note: different from 'start_time' in previous
            '处理完毕时间': 'completion_time',
            '处理时长(min)': 'duration_min',
            '责任人': 'responsible_person',
            '处理人': 'handled_by',
            '处理时间': 'handle_time',
            '处理内容': 'handle_content'
        }
        
        df = df.rename(columns=rename_map)
        
        print("Columns after rename:", df.columns.tolist())
        
        # Load to DB
        print(f"Connecting to DB...")
        engine = create_engine(db_url)
        
        table_name = 'alert_details' 
        # We overwrite the previous table since the user said "previous processing had issues"
        df.to_sql(table_name, engine, if_exists='replace', index=False)
        print(f"Successfully loaded data into table '{table_name}'.")
        
    except Exception as e:
        print(f"Error processing file: {e}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python ingest_new_details.py <file_path>")
        sys.exit(1)
        
    file_path = sys.argv[1]
    
    db_url = os.getenv("DATABASE_URL")
    if not db_url:
        print("Error: DATABASE_URL environment variable not set.")
        sys.exit(1)
        
    parse_and_load_new_details(file_path, db_url)
