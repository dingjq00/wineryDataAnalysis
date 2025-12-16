
import pandas as pd
from sqlalchemy import create_engine, text
import os

def load_distillation_data_from_excel(file_path: str, db_url: str):
    """
    Reads distillation data from Excel and inserts into PostgreSQL.
    """
    if not os.path.exists(file_path):
        print(f"File not found: {file_path}")
        return 0

    try:
        # Read Excel
        df = pd.read_excel(file_path)
        
        # Rename columns to match DB schema
        # Excel cols: ['车间', '单元', '班组', '班次', '窖池', '窖池1', '窖池2', '甑锅', '甑序', '甑任务开始时间', '生产日期', '装甑时长', '装甑层数', '装甑高度', '1级酒时长', '2级酒时长', '3级酒时长', '酒尾时长', '装甑效率']
        col_map = {
            '车间': 'workshop',
            '单元': 'unit',
            '班组': 'team',
            '班次': 'shift',
            '窖池': 'pit_no',
            '窖池1': 'pit_1',
            '窖池2': 'pit_2',
            '甑锅': 'pot_no',
            '甑序': 'pot_order',
            '甑任务开始时间': 'pot_start_time',
            '生产日期': 'production_date',
            '装甑时长': 'load_duration',
            '装甑层数': 'load_layers',
            '装甑高度': 'load_height',
            '1级酒时长': 'level1_duration',
            '2级酒时长': 'level2_duration',
            '3级酒时长': 'level3_duration',
            '酒尾时长': 'tail_duration',
            '装甑效率': 'efficiency'
        }
        
        df = df.rename(columns=col_map)
        
        # Keep only relevant columns
        expected_cols = list(col_map.values())
        final_cols = [c for c in expected_cols if c in df.columns]
        df_db = df[final_cols].copy()
        
        # Handle nan for numeric cols
        numeric_cols = ['pit_no', 'pit_1', 'pit_2', 'pot_no', 'pot_order', 'load_layers', 'load_height', 'load_duration', 'level1_duration', 'level2_duration', 'level3_duration', 'tail_duration', 'efficiency']
        for c in numeric_cols:
            if c in df_db.columns:
                df_db[c] = pd.to_numeric(df_db[c], errors='coerce').fillna(0)
        
        # Convert timestamp/date
        if 'pot_start_time' in df_db.columns:
            df_db['pot_start_time'] = pd.to_datetime(df_db['pot_start_time'])
        if 'production_date' in df_db.columns:
            df_db['production_date'] = pd.to_datetime(df_db['production_date'])

        # Insert into DB
        engine = create_engine(db_url)
        with engine.connect() as conn:
            # Use chunks for safety
            chunk_size = 1000
            for i in range(0, len(df_db), chunk_size):
                chunk = df_db.iloc[i:i+chunk_size]
                
                rows_to_insert = []
                for _, row in chunk.iterrows():
                     # Prepare dict
                     row_dict = row.to_dict()
                     # Clean NaTs
                     if pd.isna(row_dict.get('pot_start_time')): row_dict['pot_start_time'] = None
                     if pd.isna(row_dict.get('production_date')): row_dict['production_date'] = None
                     
                     rows_to_insert.append(row_dict)
                
                if not rows_to_insert:
                    continue

                stmt = text("""
                    INSERT INTO distillation_data (
                        workshop, unit, team, shift, pit_no, pit_1, pit_2, pot_no, pot_order, 
                        pot_start_time, production_date, load_duration, load_layers, load_height, 
                        level1_duration, level2_duration, level3_duration, tail_duration, efficiency
                    ) VALUES (
                        :workshop, :unit, :team, :shift, :pit_no, :pit_1, :pit_2, :pot_no, :pot_order, 
                        :pot_start_time, :production_date, :load_duration, :load_layers, :load_height, 
                        :level1_duration, :level2_duration, :level3_duration, :tail_duration, :efficiency
                    )
                    ON CONFLICT (workshop, pot_start_time, pot_no) DO NOTHING
                """)
                
                conn.execute(stmt, rows_to_insert)
                conn.commit()
                
        return len(df_db)

    except Exception as e:
        print(f"Error loading distillation data: {e}")
        return -1

if __name__ == "__main__":
    # Test run
    db = "postgresql://admin:password@localhost:5433/winery_db"
    f = "data/raw/窖池馏酒数据南厂区.xlsx"
    count = load_distillation_data_from_excel(f, db)
    print(f"Processed {count} rows.")
