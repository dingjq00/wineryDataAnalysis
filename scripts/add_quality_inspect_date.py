from sqlalchemy import create_engine, text
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

DB_URL = "postgresql://admin:password@localhost:5433/winery_db"

def add_column():
    engine = create_engine(DB_URL)
    
    check_sql = text("SELECT column_name FROM information_schema.columns WHERE table_name='quality_inspection' AND column_name='inspect_date'")
    alter_sql = text("ALTER TABLE quality_inspection ADD COLUMN inspect_date DATE")
    
    try:
        with engine.connect() as conn:
            # Check if exists
            result = conn.execute(check_sql).fetchone()
            if result:
                logger.info("Column 'inspect_date' already exists in 'quality_inspection'.")
            else:
                conn.execute(alter_sql)
                # Commit is implicit in connect usually for DDL? depends on isolation level. 
                # For autocommit engine it works. 
                # Let's verify transaction.
                conn.commit()
                logger.info("Successfully added column 'inspect_date' to 'quality_inspection'.")
                
    except Exception as e:
        logger.error(f"Migration failed: {e}")

if __name__ == "__main__":
    add_column()
