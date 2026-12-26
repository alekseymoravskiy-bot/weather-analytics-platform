-- Таблица для хранения почасовых агрегатов
CREATE TABLE IF NOT EXISTS weather.station_readings_hourly
(
    hour                DateTime,
    station_id          UInt32,
    readings_count      UInt64,
    avg_temperature_c   Float64,
    min_temperature_c   Float32,
    max_temperature_c   Float32,
    avg_humidity_pct    Float64,
    avg_pressure_hpa    Float64,
    avg_wind_speed_ms   Float64,
    max_wind_gust_ms    Float32,
    anomaly_count       UInt64
)
ENGINE = SummingMergeTree()
PARTITION BY toYYYYMM(hour)
ORDER BY (station_id, hour);

-- Materialized View, которая автоматически наполняет таблицу при вставках
CREATE MATERIALIZED VIEW IF NOT EXISTS weather.mv_station_readings_hourly
TO weather.station_readings_hourly
AS
SELECT
    toStartOfHour(event_time)          AS hour,
    station_id,
    count()                            AS readings_count,
    avg(temperature_c)                 AS avg_temperature_c,
    min(temperature_c)                 AS min_temperature_c,
    max(temperature_c)                 AS max_temperature_c,
    avg(humidity_pct)                  AS avg_humidity_pct,
    avg(pressure_hpa)                  AS avg_pressure_hpa,
    avg(wind_speed_ms)                 AS avg_wind_speed_ms,
    max(wind_gust_ms)                  AS max_wind_gust_ms,
    sum(is_anomaly)                    AS anomaly_count
FROM weather.station_readings
GROUP BY hour, station_id;