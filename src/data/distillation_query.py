
from sqlalchemy import create_engine, text
import pandas as pd
import datetime

def get_unique_distillation_values(db_url, column):
    """
    Get unique values for a column in distillation_data table.
    """
    engine = create_engine(db_url)
    allowed_cols = ['workshop', 'team', 'unit', 'pit_no']
    if column not in allowed_cols:
        return []
    
    query = f"SELECT DISTINCT {column} FROM distillation_data ORDER BY {column}"
    with engine.connect() as conn:
        result = conn.execute(text(query))
        return [row[0] for row in result if row[0] is not None]

def get_distillation_data(db_url, workshop=None, team=None, start_date=None, end_date=None, limit=1000):
    """
    Query distillation data with filters.
    """
    engine = create_engine(db_url)
    
    query = """
        SELECT *
        FROM distillation_data
        WHERE 1=1
    """
    params = {}
    
    if workshop and workshop != "全部":
        if isinstance(workshop, list):
            if workshop:
                query += " AND workshop IN :workshop"
                params['workshop'] = tuple(workshop)
        else:
            query += " AND workshop = :workshop"
            params['workshop'] = workshop
        
    if team and team != "全部":
        query += " AND team = :team"
        params['team'] = team
        
    if start_date:
        query += " AND production_date >= :start_date"
        params['start_date'] = start_date
        
    if end_date:
        query += " AND production_date <= :end_date"
        params['end_date'] = end_date
        
    query += " ORDER BY production_date DESC, pot_start_time DESC"
    
    if limit:
         query += f" LIMIT {limit}"
         
    df = pd.read_sql(text(query), engine, params=params)
    
    # Logic for Zaopei Type (糟醅类型)
    # 楂醅: level1_duration > 1 AND level2_duration > 1
    # 面糟: level1_duration < 1 AND level2_duration < 1
    # 水醅: Others
    
    def classify_zaopei(row):
        l1 = row.get('level1_duration', 0)
        l2 = row.get('level2_duration', 0)
        
        # Handle None
        if pd.isna(l1): l1 = 0
        if pd.isna(l2): l2 = 0
            
        if l1 > 1 and l2 > 1:
            return '楂醅'
        elif l1 < 1 and l2 < 1:
            return '面糟'
        else:
            return '水醅'

    if not df.empty:
        df['zaopei_type'] = df.apply(classify_zaopei, axis=1)
        
    return df

def get_distillation_stats(db_url):
    """
    Get basic stats for dashboard.
    """
    engine = create_engine(db_url)
    # Example stats
    return {}
