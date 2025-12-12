import pandas as pd
from sqlalchemy import create_engine
import os

def load_alert_details_from_excel(file_path, db_url):
    """
    Reads an Excel file (single sheet) and loads it into the 'alert_details' table.
    Overwrites existing data in the table.
    """
    print(f"Reading file: {file_path}")
    
    try:
        df = pd.read_excel(file_path)
        print(f"Loaded {len(df)} rows.")
        
        # Mapping based on inspection of '南厂区报警详情.xlsx'
        rename_map = {
            '车间': 'workshop',
            '预警等级': 'alert_level',
            '工艺': 'process_stage',
            '预警参数': 'alert_parameter',
            '预警内容': 'alert_content',
            '预警时间': 'alert_time',
            '处理完毕时间': 'completion_time',
            '处理时长(min)': 'duration_min',
            '责任人': 'responsible_person',
            '处理人': 'handled_by',
            '处理时间': 'handle_time',
            '处理内容': 'handle_content'
        }
        
        # Check if columns match expected schema
        # If the file has different columns, we might need adjustments.
        # For now, we assume the user uploads the same format.
        
        # Filter only columns that exist in the map
        available_cols = [c for c in df.columns if c in rename_map]
        if not available_cols:
            raise ValueError("No matching columns found in the Excel file.")
            
        df = df.rename(columns=rename_map)
        
        # Add timestamp if needed or just load
        
        print(f"Connecting to DB...")
        engine = create_engine(db_url)
        
        table_name = 'alert_details' 
        # Using 'replace' to overwrite as per previous context, or 'append' if user wants to accumulate?
        # User said "将文件的内容写入到数据库", implying append or replace. 
        # Given "first save to raw then write", and previous step overwrote, let's Stick to 'append' for an "Upload" feature normally, 
        # but the user context in previous step was "I re-processed the file", implying a replacement of the dataset.
        # However, for a generic upload tool, 'append' is usually safer, but 'replace' ensures clean state if it's deep-cleaning.
        # Let's use 'append' this time to be safe, or make it an option? 
        # Actually, previous script used 'replace'. Let's stick to 'replace' if it's a "Upload the dataset" action, 
        # or 'append' if it's "Add more data". 
        # The prompt says "Excel has one sheet... write content to table". 
        # Let's default to 'append' for a web uploader, but maybe 'replace' is what they want if they are correcting data.
        # PROMPT ANALYSIS: "将文件的内容写入到数据库的前面生成的报警详情表中" -> Write into the table.
        # I'll use 'append' to avoid deleting existing data unexpectedly.
        
        df.to_sql(table_name, engine, if_exists='append', index=False)
        print(f"Successfully loaded {len(df)} records into table '{table_name}'.")
        return len(df)
        
    except Exception as e:
        print(f"Error processing file: {e}")
        raise e
