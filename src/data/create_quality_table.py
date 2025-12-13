from sqlalchemy import create_engine, text

def create_quality_table():
    db_url = "postgresql://admin:password@localhost:5433/winery_db"
    engine = create_engine(db_url)
    
    create_sql = """
    CREATE TABLE IF NOT EXISTS quality_inspection (
        id SERIAL PRIMARY KEY,
        workshop VARCHAR(50),
        sample_id VARCHAR(50),
        rank VARCHAR(50),
        rating VARCHAR(50),
        comments TEXT,
        
        methanol FLOAT,
        ethyl_acetate FLOAT,
        n_propanol FLOAT,
        sec_butanol FLOAT,
        isobutanol FLOAT,
        n_butanol FLOAT,
        ethyl_butyrate FLOAT,
        isoamyl_alcohol FLOAT,
        ethyl_lactate FLOAT,
        ethyl_hexanoate FLOAT,
        cyclamate FLOAT,
        
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        
        UNIQUE(workshop, sample_id)
    );
    """
    
    with engine.begin() as conn:
        conn.execute(text(create_sql))
        print("Table 'quality_inspection' created successfully.")

if __name__ == "__main__":
    create_quality_table()
