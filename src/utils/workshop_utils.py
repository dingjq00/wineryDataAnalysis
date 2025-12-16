import pandas as pd
from sqlalchemy import create_engine, text

def get_sorted_workshops(db_url):
    """
    Fetch unique workshops sorted by 'workshop_sorting' table (display_order).
    Falls back to alphabetical sorting if table doesn't exist or query fails.
    """
    engine = create_engine(db_url)
    try:
        with engine.connect() as conn:
            # Check if table exists (optional, or just try-catch query)
            try:
                query = "SELECT workshop_name FROM workshop_sorting ORDER BY display_order ASC"
                result = conn.execute(text(query))
                workshops = [row[0] for row in result]
                if workshops:
                    return workshops
            except Exception:
                pass
            
            # Fallback
            query_fallback = "SELECT DISTINCT workshop FROM alert_details ORDER BY workshop"
            result_fallback = conn.execute(text(query_fallback))
            workshops = [row[0] for row in result_fallback if row[0]]
                
            return workshops
    except Exception as e:
        print(f"Error fetching sorted workshops: {e}")
        return []
