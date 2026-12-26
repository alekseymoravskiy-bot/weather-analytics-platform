-- Таблица измерений
CREATE TABLE IF NOT EXISTS weather.stations
(
    station_id      UInt32,
    station_code    String,
    name            String,
    city            String,
    region          String,
    latitude        Float64,
    longitude       Float64,
    elevation_m     Float32,
    sensor_type     LowCardinality(String)   -- ultrasonic / mechanical / hybrid
)
ENGINE = MergeTree()
ORDER BY station_id;

-- Таблица фактов
CREATE TABLE IF NOT EXISTS weather.station_readings
(
    reading_id          UUID,
    event_time          DateTime64(3, 'UTC'),
    station_id          UInt32,
    temperature_c       Float32,
    humidity_pct        Float32,
    pressure_hpa        Float32,
    wind_speed_ms       Float32,
    wind_gust_ms        Float32,
    dew_point_c         Float32,
    uv_index            Float32,
    air_quality_index   UInt16,
    weather_type        LowCardinality(String),  -- clear/cloudy/fog/rain/snow/storm
    is_anomaly          UInt8
)
ENGINE = MergeTree()
PARTITION BY toYYYYMM(event_time)
ORDER BY (station_id, event_time)
SETTINGS index_granularity = 8192;