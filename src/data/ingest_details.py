import pandas as pd
import sys
from sqlalchemy import create_engine
import os

def parse_and_load_details(file_path, db_url):
    log_file = open("ingestion.log", "w")
    sys.stdout = log_file
    sys.stderr = log_file
    print(f"Reading file: {file_path}")
    
    # Read Sheet 2 and Sheet 3
    # Sheet index 1 and 2
    try:
        df1 = pd.read_excel(file_path, sheet_name=1)
        print(f"Sheet 2 loaded: {len(df1)} rows")
        
        df2 = pd.read_excel(file_path, sheet_name=2)
        print(f"Sheet 3 loaded: {len(df2)} rows")
        
        # Combine them
        combined_df = pd.concat([df1, df2], ignore_index=True)
        print(f"Total combined rows: {len(combined_df)}")
        print("Columns before rename:", combined_df.columns.tolist())
        
        # Rename columns to be database friendly
        # Current: ['序号', '车间', '预警等级', '工序', '预警类型', '预警详情', '预警值', '开始时间', '结束时间', '持续时长\n(min)', '责任人', '处理人', '处理时间', '处理方式', '原因分析']
        
        rename_map = {
            '序号': 'id',
            '车间': 'workshop',
            '预警等级': 'alert_level',
            '工序': 'process_step',
            '预警类型': 'alert_type',
            '预警详情': 'alert_detail',
            '预警值': 'alert_value',
            '开始时间': 'start_time',
            '结束时间': 'end_time',
            '持续时长\n(min)': 'duration_min',
            '责任人': 'responsible_person',
            '处理人': 'handled_by',
            '处理时间': 'handle_time',
            '处理方式': 'handle_method',
            '原因分析': 'root_cause'
        }
        
        combined_df = combined_df.rename(columns=rename_map)
        print("Columns after rename:", combined_df.columns.tolist())
        
        # Drop the original 'id' (序号) if we want the DB to generate its own, 
        # but here it might be useful to keep if it has business meaning. 
        # Ideally, we let DB handle PK.
        
        # Clean up data
        # Ensure datetimes are parsed
        for col in ['start_time', 'end_time', 'handle_time']:
            combined_df[col] = pd.to_datetime(combined_df[col], errors='coerce')
            
        print("Sample data:")
        print(combined_df.head())
        
        # Load to DB
        print(f"Connecting to DB...")
        engine = create_engine(db_url)
        
        table_name = 'alert_details'
        combined_df.to_sql(table_name, engine, if_exists='replace', index=False)
        print(f"Successfully loaded data into table '{table_name}'.")
        
    except Exception as e:
        print(f"Error processing file: {e}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python ingest_details.py <file_path>")
        sys.exit(1)
        
    file_path = sys.argv[1]
    
    db_url = os.getenv("DATABASE_URL")
    if not db_url:
        print("Error: DATABASE_URL environment variable not set.")
        sys.exit(1)
        
    parse_and_load_details(file_path, db_url)
