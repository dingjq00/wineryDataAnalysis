from sqlalchemy import create_engine, text

def create_table(db_url):
    engine = create_engine(db_url)
    
    sql = """
    CREATE TABLE IF NOT EXISTS pit_inspection (
        id SERIAL PRIMARY KEY,
        workshop VARCHAR(50),
        team VARCHAR(50),
        pit_no VARCHAR(50),
        type VARCHAR(20),
        layer VARCHAR(50),
        inspect_date DATE,
        total_acidity FLOAT,
        starch FLOAT,
        moisture FLOAT,
        sugar FLOAT,
        alcohol FLOAT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        UNIQUE(workshop, team, pit_no, type, layer, inspect_date)
    );
    """
    
    with engine.begin() as conn:
        conn.execute(text(sql))
        print("Table 'pit_inspection' created successfully.")

if __name__ == "__main__":
    # Default URL, can be overridden
    db_url = "postgresql://admin:password@localhost:5433/winery_db"
    create_table(db_url)
