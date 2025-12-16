
CREATE TABLE IF NOT EXISTS distillation_data (
    id SERIAL PRIMARY KEY,
    workshop TEXT,
    unit TEXT,
    team TEXT,
    shift TEXT,
    pit_no INTEGER,
    pit_1 INTEGER,
    pit_2 INTEGER,
    pot_no INTEGER,
    pot_order INTEGER,
    pot_start_time TIMESTAMP,
    production_date DATE,
    load_duration FLOAT,
    load_layers INTEGER,
    load_height INTEGER,
    level1_duration FLOAT,
    level2_duration FLOAT,
    level3_duration FLOAT,
    tail_duration FLOAT,
    efficiency FLOAT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT unique_distillation_record UNIQUE (workshop, pot_start_time, pot_no)
);

CREATE INDEX IF NOT EXISTS idx_distillation_workshop ON distillation_data(workshop);
CREATE INDEX IF NOT EXISTS idx_distillation_date ON distillation_data(production_date);
