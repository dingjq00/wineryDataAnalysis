from sqlalchemy import create_engine, text
import pandas as pd
import datetime

def get_unique_pot_production_values(db_url, column):
    """
    Get unique values for a column in pot_production_data table.
    """
    engine = create_engine(db_url)
    allowed_cols = ['workshop_name', 'team_name', 'pot_no', 'zaopei_type']
    if column not in allowed_cols:
        return []
    
    query = f"SELECT DISTINCT {column} FROM pot_production_data ORDER BY {column}"
    with engine.connect() as conn:
        result = conn.execute(text(query))
        return [row[0] for row in result if row[0] is not None]

def get_pot_production_data(db_url, workshop=None, team=None, start_date=None, end_date=None, limit=None):
    """
    Query Pot Production data with filters.
    """
    engine = create_engine(db_url)
    
    query = """
        SELECT *
        FROM pot_production_data
        WHERE 1=1
    """
    params = {}
    
    if workshop and workshop != "全部":
        if isinstance(workshop, list):
            if workshop:
                query += " AND workshop_name IN :workshop"
                params['workshop'] = tuple(workshop)
        else:
            query += " AND workshop_name = :workshop"
            params['workshop'] = workshop
        
    if team and team != "全部":
        query += " AND team_name = :team"
        params['team'] = team
        
    if start_date:
        query += " AND production_date >= :start_date"
        params['start_date'] = start_date
        
    if end_date:
        query += " AND production_date <= :end_date"
        params['end_date'] = end_date
        
    query += " ORDER BY production_date DESC, load_start_time DESC"
    
    if limit:
         query += f" LIMIT {limit}"
         
    return pd.read_sql(text(query), engine, params=params)
