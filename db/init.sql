CREATE TABLE IF NOT EXISTS readings (
    time        TIMESTAMPTZ     NOT NULL DEFAULT now(),
    pm25        DOUBLE PRECISION,
    pm10        DOUBLE PRECISION,
    co2         DOUBLE PRECISION,
    temperature DOUBLE PRECISION,
    humidity    DOUBLE PRECISION
);

CREATE INDEX IF NOT EXISTS idx_readings_time ON readings (time DESC);