import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.dialects.postgresql import insert as pg_insert
import datetime
import os

def load_quality_from_excel(file_path, db_url):
    """
    Read Quality Inspection (Tasting) Excel and upsert into 'quality_inspection' table (Wide Format).
    """
    print(f"Reading file: {file_path}")
    try:
        # Load Excel with openpyxl engine
        df = pd.read_excel(file_path, engine='openpyxl')
        
        # Expected columns: ['车间', '品评编号', '检验项目', '检验值', '单位', '状态', '等级', '评级', '总评']
        required_cols = ['车间', '品评编号', '检验项目', '检验值']
        if not all(col in df.columns for col in required_cols):
            raise ValueError(f"Missing required columns. Found: {df.columns.tolist()}")

        # Pivot Logic
        # Index: workshop, sample_id (品评编号)
        # Columns: '检验项目'
        # Values: '检验值'
        # Aggfunc: 'first' (assuming unique item per sample)
        
        # First, extract metadata (rank, rating, comments, date) from each sample
        # We take the first available non-null value for these
        meta_cols = ['车间', '品评编号']
        # Check for possible date columns
        date_col = next((c for c in ['检验日期', '日期'] if c in df.columns), None)
        
        extra_targets = ['等级', '评级', '总评']
        if date_col:
            extra_targets.append(date_col)
            
        extra_cols = [c for c in extra_targets if c in df.columns]
        
        if extra_cols:
            meta_df = df.groupby(meta_cols)[extra_cols].first().reset_index()
        else:
            meta_df = df[meta_cols].drop_duplicates()
            
        # Pivot the items
        pivot_df = df.pivot_table(
            index=meta_cols,
            columns='检验项目',
            values='检验值',
            aggfunc='first'
        ).reset_index()
        
        # Merge metadata with pivot data
        final_df = pd.merge(meta_df, pivot_df, on=meta_cols, how='left')
        
        # Rename Map for Database
        rename_map = {
            '车间': 'workshop',
            '品评编号': 'sample_id',
            '等级': 'rank',
            '评级': 'rating',
            '总评': 'comments',
            # Date
            '检验日期': 'inspect_date',
            '日期': 'inspect_date',
            # Chemical items
            '甲醇': 'methanol',
            '乙酸乙酯': 'ethyl_acetate',
            '正丙醇': 'n_propanol',
            '仲丁醇': 'sec_butanol',
            '异丁醇': 'isobutanol',
            '正丁醇': 'n_butanol',
            '丁酸乙酯': 'ethyl_butyrate',
            '异戊醇': 'isoamyl_alcohol',
            '乳酸乙酯': 'ethyl_lactate',
            '己酸乙酯': 'ethyl_hexanoate',
            '甜蜜素': 'cyclamate'
        }
        
        final_df = final_df.rename(columns=rename_map)
        
        # Logic to parse Date from sample_id if inspect_date is missing or needs backfill
        def parse_date_from_id(s_id):
            try:
                if not isinstance(s_id, str): return None
                parts = s_id.split('_')
                if len(parts) >= 4:
                    date_part = parts[3]
                    # Format YYMMDDxxx -> YYMMDD
                    if len(date_part) >= 6:
                        date_str = date_part[:6]
                        # Assume 20xx
                        return datetime.datetime.strptime(date_str, "%y%m%d").date()
            except:
                return None
            return None

        # Ensure inspect_date exists
        if 'inspect_date' not in final_df.columns:
            final_df['inspect_date'] = None
            
        # Apply Parsing
        # Prioritize existing date, if null then parse from ID
        # Convert existing to datetime/date first to ensure compatibility
        final_df['inspect_date'] = pd.to_datetime(final_df['inspect_date'], errors='coerce').dt.date
        
        # Calculate derived dates
        derived_dates = final_df['sample_id'].apply(parse_date_from_id)
        
        # Fill NaN
        final_df['inspect_date'] = final_df['inspect_date'].fillna(derived_dates)
        
        # Make sure we don't have NaT or NaN remaining if we want strictness? 
        # But we act gracefully.
        
        # Filter for only columns that exist in DB
        db_cols = [
            'workshop', 'sample_id', 'rank', 'rating', 'comments', 'inspect_date',
            'methanol', 'ethyl_acetate', 'n_propanol', 'sec_butanol', 'isobutanol', 
            'n_butanol', 'ethyl_butyrate', 'isoamyl_alcohol', 'ethyl_lactate', 
            'ethyl_hexanoate', 'cyclamate'
        ]
        
        # Filter dataframe columns to only those in db_cols (if they exist)
        cols_to_use = [c for c in final_df.columns if c in db_cols]
        final_df = final_df[cols_to_use]
        
        print(f"Prepared {len(final_df)} wide-format records.")
        
        # Upsert
        engine = create_engine(db_url)
        with engine.begin() as conn:
            # Create a generic SQL Table object is tricky without reflection just for insertion.
            # Use pandas to_sql to temp table or use sqlalchemy table object.
            # Let's use sqlalchemy Table reflection for robustness.
            from sqlalchemy import MetaData, Table
            metadata = MetaData()
            quality_table = Table('quality_inspection', metadata, autoload_with=engine)
            
            upsert_method(quality_table, conn, None, final_df.to_dict(orient='records'))
            
        return len(final_df)

    except Exception as e:
        print(f"Error processing Quality Data: {e}")
        raise e

def upsert_method(table, conn, keys, data_iter):
    # data_iter is list of dicts
    data = data_iter
    
    # Use Postgres Insert with ON CONFLICT
    stmt = pg_insert(table).values(data)
    
    # Define columns to update on conflict
    # Exclude PK and unique keys
    update_cols = {c.name: c for c in stmt.excluded if c.name not in ['id', 'workshop', 'sample_id', 'created_at']}
    
    stmt = stmt.on_conflict_do_update(
        index_elements=['workshop', 'sample_id'],
        set_=update_cols
    )
    
    conn.execute(stmt)
