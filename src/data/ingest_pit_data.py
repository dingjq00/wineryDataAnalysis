import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.dialects.postgresql import insert as pg_insert

def load_pit_inspection_from_excel(file_path, db_url):
    """
    Load Pit Inspection Excel (Long Format) -> DB (Wide Format).
    """
    try:
        df = pd.read_excel(file_path)
    except Exception as e:
        return 0, f"Reading Excel failed: {e}"

    # 1. Clean & Rename Columns
    # Expected: ['车间', '班组', '窖池', '出入池', '层级', '检验项目', '检验值', '单位', '标准', '实际检验日期']
    # DB requires: workshop, team, pit_no, type, layer, inspect_date, then metrics...
    
    # Map header to English
    rename_map = {
        '车间': 'workshop',
        '班组': 'team',
        '窖池': 'pit_no',
        '出入池': 'type',
        '层级': 'layer',
        '实际检验日期': 'inspect_date',
        '检验项目': 'item',
        '检验值': 'value'
    }
    
    # Verify required columns exist
    missing = [c for c in rename_map.keys() if c not in df.columns]
    if missing:
        return 0, f"Missing columns: {missing}"

    df = df.rename(columns=rename_map)
    
    # ensure date format
    df['inspect_date'] = pd.to_datetime(df['inspect_date']).dt.date

    # 2. Pivot
    # Keys for Unique Row
    index_cols = ['workshop', 'team', 'pit_no', 'type', 'layer', 'inspect_date']
    
    # Check for duplicates before pivot? 
    # Pivot will aggregate if duplicates exist. Let's assume take 'last' or 'mean' if numerical?
    # Usually lab data is one entry. 'first' is safe.
    
    pivot_df = df.pivot_table(
        index=index_cols, 
        columns='item', 
        values='value', 
        aggfunc='first' # or 'mean' if user prefers average of duplicates
    ).reset_index()

    # 3. Rename Metric Columns to DB Schema
    # Map Chinese Item names -> DB Columns
    # Existing Items: 淀粉, 酸度, 含水率, 糖分, 酒精度
    # DB Columns: total_acidity, starch, moisture, sugar, alcohol
    metric_map = {
        '酸度': 'total_acidity',
        '淀粉': 'starch',
        '含水率': 'moisture',
        '糖分': 'sugar',
        '酒精度': 'alcohol'
    }
    
    # Rename pivot columns
    pivot_df = pivot_df.rename(columns=metric_map)

    # 4. Insert into DB (Upsert/Ignore)
    engine = create_engine(db_url)
    
    from sqlalchemy import Table, MetaData
    metadata = MetaData()
    # Reflect table to get constraints (or define manually if reflection fails/slow)
    try:
        pit_table = Table('pit_inspection', metadata, autoload_with=engine)
    except:
        return 0, "Table 'pit_inspection' not found or DB error."

    def upsert_method(table, conn, keys, data_iter):
        data = [dict(zip(keys, row)) for row in data_iter]
        # table is a pandas.io.sql.SQLTable, table.table is the SQLAlchemy Table
        stmt = pg_insert(table.table).values(data)
        stmt = stmt.on_conflict_do_nothing(
            index_elements=['workshop', 'team', 'pit_no', 'type', 'layer', 'inspect_date']
        )
        conn.execute(stmt)

    try:
        # Filter only columns that exist in DB to avoid errors if excel has extra items
        valid_cols = [c.name for c in pit_table.columns if c.name != 'id' and c.name != 'created_at']
        # Intersect pivot_df columns
        cols_to_insert = [c for c in pivot_df.columns if c in valid_cols]
        
        final_df = pivot_df[cols_to_insert]
        
        row_count = len(final_df)
        if row_count == 0:
             return 0, "No valid data to insert after processing."

        final_df.to_sql(
            'pit_inspection',
            engine,
            if_exists='append',
            index=False,
            method=upsert_method
        )
        return row_count, None
    except Exception as e:
        return 0, f"DB Insertion failed: {e}"
