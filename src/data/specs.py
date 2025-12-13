import pandas as pd
from sqlalchemy import create_engine, text

def init_specs_table(db_url):
    """
    Initialize the process_specs table with default values if it doesn't exist or is empty.
    """
    engine = create_engine(db_url)
    
    # Create table if not exists
    create_sql = text("""
    CREATE TABLE IF NOT EXISTS process_specs (
        id SERIAL PRIMARY KEY,
        stage TEXT NOT NULL,         -- 'entry' or 'exit'
        metric_label TEXT NOT NULL,  -- Display Name e.g. '酸度'
        metric_col TEXT NOT NULL,    -- Internal Column e.g. 'total_acidity'
        lsl FLOAT,                   -- Lower Spec Limit
        usl FLOAT,                   -- Upper Spec Limit
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        UNIQUE(stage, metric_col)
    );
    """)
    
    with engine.begin() as conn:
        conn.execute(create_sql)
        
        # Check if empty
        count = conn.execute(text("SELECT COUNT(*) FROM process_specs")).scalar()
        if count == 0:
            # Seed Defaults
            defaults = [
                # Entry
                ('entry', '酸度', 'total_acidity', 2.0, 4.5),
                ('entry', '淀粉', 'starch', 58.0, 65.0),
                ('entry', '水分', 'moisture', 53.0, 60.0),
                # Exit
                ('exit', '酸度', 'total_acidity', 3.0, 5.0),
                ('exit', '淀粉', 'starch', 1.0, 3.0),
                ('exit', '水分', 'moisture', 55.0, 65.0),
                ('exit', '还原糖', 'reducing_sugar', 0.5, 2.0),
                ('exit', '酒精度', 'alcohol', 3.0, 6.0)
            ]
            
            insert_sql = text("""
                INSERT INTO process_specs (stage, metric_label, metric_col, lsl, usl)
                VALUES (:stage, :label, :col, :lsl, :usl)
            """)
            
            for stage, label, col, lsl, usl in defaults:
                conn.execute(insert_sql, {
                    "stage": stage, "label": label, "col": col, "lsl": lsl, "usl": usl
                })
            print("Initialized process_specs with default values.")

def get_all_specs(db_url):
    """
    Get all specifications as a DataFrame for editing.
    """
    engine = create_engine(db_url)
    query = text("SELECT * FROM process_specs ORDER BY stage, id")
    try:
        df = pd.read_sql(query, engine)
        return df
    except Exception as e:
        print(f"Error reading specs: {e}")
        return pd.DataFrame()

def update_specs_from_df(db_url, edited_df):
    """
    Update specs based on the edited DataFrame.
    """
    if edited_df.empty:
        return
        
    engine = create_engine(db_url)
    update_sql = text("""
        UPDATE process_specs 
        SET lsl = :lsl, usl = :usl, updated_at = NOW()
        WHERE id = :id
    """)
    
    with engine.begin() as conn:
        for _, row in edited_df.iterrows():
            conn.execute(update_sql, {
                "lsl": row['lsl'],
                "usl": row['usl'],
                "id": row['id']
            })

def get_spec_dict(db_url):
    """
    Return a dictionary mapping metric_col to (lsl, usl) for easy lookup.
    Format:
    {
        'entry_total_acidity': (lsl, usl),
        'exit_total_acidity': (lsl, usl),
        ...
    }
    """
    df = get_all_specs(db_url)
    if df.empty:
        return {}
        
    spec_dict = {}
    for _, row in df.iterrows():
        # Key needs to distinguish entry/exit because 'total_acidity' exists in both
        # We can use a composite key or just prefix.
        # Let's align with the app logic.
        # The app uses mapping like 'entry_acidity' -> 'total_acidity'.
        # Actually in app code:
        # Entry: internal='total_acidity', stage='entry'
        # Exit: internal='total_acidity', stage='exit'
        
        # Let's key by f"{stage}_{metric_col}"
        # e.g. "entry_total_acidity"
        key = f"{row['stage']}_{row['metric_col']}"
        spec_dict[key] = (row['lsl'], row['usl'])
        
    return spec_dict
