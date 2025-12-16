"""
Workshop Schedule Data Ingestion Module
Handles loading workshop schedule data from Excel files into the database
"""
import pandas as pd
from sqlalchemy import create_engine, text
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


def parse_schedule_date(date_value):
    """
    Parse date from various formats in the Excel file
    Handles: '2025.9.10' format and pandas datetime
    """
    if pd.isna(date_value):
        return None
    
    if isinstance(date_value, str):
        # Handle format like '2025.9.10'
        parts = date_value.split('.')
        if len(parts) == 3:
            try:
                year, month, day = int(parts[0]), int(parts[1]), int(parts[2])
                return datetime(year, month, day).date()
            except (ValueError, IndexError):
                return None
    elif isinstance(date_value, pd.Timestamp):
        return date_value.date()
    elif hasattr(date_value, 'date'):
        return date_value.date()
    
    return None


def load_workshop_schedule_from_excel(db_url, file):
    """
    Load workshop schedule data from an Excel file into the workshop_schedule table
    
    Args:
        db_url: Database connection URL
        file: File-like object or path to Excel file
        
    Returns:
        tuple: (success: bool, message: str, row_count: int)
    """
    try:
        # Read Excel file
        df = pd.read_excel(file)
        logger.info(f"Read {len(df)} workshops from Excel")
        
        # Prepare records for insertion
        records = []
        
        for idx, row in df.iterrows():
            workshop = row.get('车间')
            if pd.isna(workshop):
                continue
                
            # Process each shift (6 shifts max)
            for shift_num in range(1, 7):
                # Determine column names
                if shift_num == 1:
                    start_col = '第一排次开始时间'
                    end_col = '第一排结束时间'
                else:
                    shift_names = ["", "二", "三", "四", "五", "六"]
                    start_col = f'第{shift_names[shift_num-1]}排开始时间'
                    end_col = f'第{shift_names[shift_num-1]}排次结束时间'
                
                # Check if columns exist
                if start_col in row.index and end_col in row.index:
                    start_date = parse_schedule_date(row[start_col])
                    end_date = parse_schedule_date(row[end_col])
                    
                    # Only add if at least one date is present
                    if start_date is not None or end_date is not None:
                        records.append({
                            'workshop_name': workshop,
                            'shift_number': shift_num,
                            'start_date': start_date,
                            'end_date': end_date
                        })
        
        if not records:
            return False, "No valid schedule records found in file", 0
        
        # Create DataFrame
        schedule_df = pd.DataFrame(records)
        logger.info(f"Prepared {len(schedule_df)} schedule records")
        
        # Connect to database
        engine = create_engine(db_url)
        
        # Delete existing data and insert new data
        with engine.connect() as conn:
            # Delete existing records
            conn.execute(text("DELETE FROM workshop_schedule"))
            conn.commit()
            logger.info("Deleted existing schedule records")
        
        # Insert new data
        schedule_df.to_sql('workshop_schedule', engine, if_exists='append', index=False)
        logger.info(f"Inserted {len(schedule_df)} records")
        
        # Verify insertion
        with engine.connect() as conn:
            result = conn.execute(text("SELECT COUNT(*) FROM workshop_schedule"))
            count = result.fetchone()[0]
            
        return True, f"Successfully loaded {count} schedule records", count
        
    except Exception as e:
        logger.error(f"Error loading workshop schedule: {str(e)}")
        return False, f"Error: {str(e)}", 0
