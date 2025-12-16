
from sqlalchemy import create_engine, text

db_url = "postgresql://admin:password@localhost:5433/winery_db"
engine = create_engine(db_url)

old_name = '南厂浓香酿酒十一车间'
new_name = '十一车间'
table = 'workshop_sorting'
col = 'workshop_name'

sql_delete = f"DELETE FROM {table} WHERE {col} = '{old_name}' AND EXISTS (SELECT 1 FROM {table} WHERE {col} = '{new_name}');"
sql_update = f"UPDATE {table} SET {col} = '{new_name}' WHERE {col} = '{old_name}';"

print("Testing DELETE logic...")
try:
    with engine.begin() as conn:
        # Check existence before
        res = conn.execute(text(f"SELECT count(*) FROM {table} WHERE {col} = '{old_name}'"))
        print(f"Count old before: {res.scalar()}")
        res = conn.execute(text(f"SELECT count(*) FROM {table} WHERE {col} = '{new_name}'"))
        print(f"Count new before: {res.scalar()}")
        
        print(f"Executing: {sql_delete}")
        result = conn.execute(text(sql_delete))
        print(f"Deleted rows: {result.rowcount}")
        
        print(f"Executing: {sql_update}")
        result = conn.execute(text(sql_update))
        print(f"Updated rows: {result.rowcount}")
        
        # Rollback specifically for test to not change DB
        raise Exception("Force rollback for test")
except Exception as e:
    print(f"Result: {e}")
