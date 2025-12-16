
import pandas as pd

# Define target tables and their workshop columns
targets = [
    ('alert_details', 'workshop'),
    ('pit_inspection', 'workshop'),
    ('quality_inspection', 'workshop'),
    ('workshop_alerts', 'workshop'),
    ('workshop_sorting', 'workshop_name')
]

try:
    df = pd.read_excel('data/raw/车间名称对应表.xlsx')
    print("Columns:", df.columns)
except Exception as e:
    print(f"Error reading: {e}")
    exit(1)

sqls = []

# Use positional indexing to be safe (col 0 = old, col 1 = new)
# Assuming the file structure observed before
for index, row in df.iterrows():
    old_name = row.iloc[0]
    new_name = row.iloc[1]
    
    # Check for NaN or empty strings
    if pd.isna(old_name) or pd.isna(new_name):
        continue

    # Ensure they are strings
    old_name = str(old_name).strip()
    new_name = str(new_name).strip()

    if old_name != new_name:
        for table, col in targets:
            if table == 'workshop_sorting':
                # Special handling for workshop_sorting to avoid unique constraint violations
                # If new_name already exists, we must delete the row with old_name.
                # If new_name does not exist, we can update old_name to new_name.
                # In SQL:
                # DELETE FROM workshop_sorting WHERE workshop_name = 'old_name' AND EXISTS (SELECT 1 FROM workshop_sorting WHERE workshop_name = 'new_name');
                # UPDATE workshop_sorting SET workshop_name = 'new_name' WHERE workshop_name = 'old_name' AND NOT EXISTS (SELECT 1 FROM workshop_sorting WHERE workshop_name = 'new_name');  <-- This second part is tricky if the DELETE above didn't happen because it didn't exist? No.
                
                # Logic:
                # 1. Try to delete old_name if new_name exists.
                # 2. Try to update old_name to new_name (this will only affect if it wasn't deleted, and implicitly if new_name doesn't exist? No, if new_name doesn't exist, UPDATE works. If new_name exists, UPDATE fails. But we want to DELETE if new_name exists).
                
                # Correct SQL sequence:
                # 1. DELETE FROM workshop_sorting WHERE workshop_name = 'old' AND EXISTS (SELECT 1 FROM workshop_sorting WHERE workshop_name = 'new');
                # 2. UPDATE workshop_sorting SET workshop_name = 'new' WHERE workshop_name = 'old'; 
                # Step 2 might fail if step 1 didn't run? NO.
                # If new exists: Step 1 deletes 'old'. Step 2 finds nothing (0 rows updated), so no error.
                # If new NOT exists: Step 1 does nothing. Step 2 updates 'old' to 'new'.
                
                # However, this assumes we are in a transaction or doing it sequentially.
                # But wait, Step 1 uses `EXISTS (...)` which looks at the table.
                
                sql_delete = f"DELETE FROM {table} WHERE {col} = '{old_name}' AND EXISTS (SELECT 1 FROM {table} WHERE {col} = '{new_name}');"
                sqls.append(sql_delete)
                
                sql_update = f"UPDATE {table} SET {col} = '{new_name}' WHERE {col} = '{old_name}';"
                sqls.append(sql_update)
            else:
                sql = f"UPDATE {table} SET {col} = '{new_name}' WHERE {col} = '{old_name}';"
                sqls.append(sql)

print("Generated SQL statements in update_workshops.sql")
