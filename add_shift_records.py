"""
Add new shift records to workshop_schedule table
"""
from sqlalchemy import create_engine, text

db_url = "postgresql://admin:password@localhost:5433/winery_db"
engine = create_engine(db_url)

# New records to insert
new_records = [
    ('三车间', 2, '2025-12-01', '2025-12-15'),
    ('四车间', 2, '2025-12-01', '2025-12-15'),
    ('十车间东', 2, '2025-12-06', '2025-12-15'),
    ('十车间西', 2, '2025-12-07', '2025-12-15'),
    ('五车间', 2, '2025-12-08', '2025-12-15'),
]

print("Adding new shift records...")

with engine.connect() as conn:
    for workshop, shift, start, end in new_records:
        # Use ON CONFLICT to update if record already exists
        conn.execute(text("""
            INSERT INTO workshop_schedule (workshop_name, shift_number, start_date, end_date)
            VALUES (:workshop, :shift, :start, :end)
            ON CONFLICT (workshop_name, shift_number) 
            DO UPDATE SET 
                start_date = EXCLUDED.start_date,
                end_date = EXCLUDED.end_date
        """), {
            "workshop": workshop,
            "shift": shift,
            "start": start,
            "end": end
        })
        print(f"  ✓ {workshop}: Shift {shift} ({start} to {end})")
    
    conn.commit()

# Verify
print("\nVerifying records...")
with engine.connect() as conn:
    result = conn.execute(text("""
        SELECT workshop_name, shift_number, start_date, end_date 
        FROM workshop_schedule 
        WHERE shift_number = 2
        ORDER BY workshop_name
    """))
    
    print("\nAll Shift 2 records in database:")
    for row in result:
        print(f"  {row[0]}: Shift {row[1]}, {row[2]} to {row[3]}")

print("\n✅ Successfully added new records!")
