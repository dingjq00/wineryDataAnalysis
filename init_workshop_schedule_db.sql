-- Workshop Schedule Table
-- Stores production shift schedule settings for each workshop

CREATE TABLE IF NOT EXISTS workshop_schedule (
    id SERIAL PRIMARY KEY,
    workshop_name VARCHAR(100) NOT NULL,
    shift_number INTEGER NOT NULL CHECK (shift_number BETWEEN 1 AND 6),
    start_date DATE,
    end_date DATE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(workshop_name, shift_number)
);

-- Indexes
CREATE INDEX IF NOT EXISTS idx_workshop_schedule_workshop ON workshop_schedule(workshop_name);
CREATE INDEX IF NOT EXISTS idx_workshop_schedule_dates ON workshop_schedule(start_date, end_date);

-- Comments
COMMENT ON TABLE workshop_schedule IS '车间甑锅生产排次时间设定表';
COMMENT ON COLUMN workshop_schedule.workshop_name IS '车间名称';
COMMENT ON COLUMN workshop_schedule.shift_number IS '排次编号 (1-6)';
COMMENT ON COLUMN workshop_schedule.start_date IS '排次开始日期';
COMMENT ON COLUMN workshop_schedule.end_date IS '排次结束日期';
