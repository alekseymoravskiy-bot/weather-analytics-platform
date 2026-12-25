import logging
from typing import List
import clickhouse_connect
from generator.config import ClickHouseConfig
from generator.models import Station, StationReading

logger = logging.getLogger(__name__)


class ClickHouseWriter:
    def __init__(self, ch_config: ClickHouseConfig):
        self.config = ch_config
        self._client = None

    def connect(self) -> None:
        """Создает подключение к ClickHouse через HTTP-порт."""
        self._client = clickhouse_connect.get_client(
            host=self.config.host,
            port=self.config.http_port,
            username=self.config.user,
            password=self.config.password,
            database=self.config.database,
        )
        logger.info(f"Connected to ClickHouse at {self.config.host}:{self.config.http_port}")

    def init_schema(self) -> None:
        """Создает необходимые таблицы, если они еще не существуют."""
        logger.info("Initializing ClickHouse schema...")

        # Таблица станций
        self._client.command("""
            CREATE TABLE IF NOT EXISTS stations (
                station_id UInt32,
                station_code LowCardinality(String),
                name String,
                city LowCardinality(String),
                region LowCardinality(String),
                latitude Float64,
                longitude Float64,
                elevation_m Float32,
                sensor_type LowCardinality(String)
            ) ENGINE = ReplacingMergeTree()
            ORDER BY station_id;
        """)

        # Таблица показаний
        self._client.command("""
            CREATE TABLE IF NOT EXISTS station_readings (
                reading_id UUID,
                event_time DateTime('UTC'),
                station_id UInt32,
                temperature_c Float32,
                humidity_pct Float32,
                pressure_hpa Float32,
                wind_speed_ms Float32,
                wind_gust_ms Float32,
                dew_point_c Float32,
                uv_index Float32,
                air_quality_index UInt16,
                weather_type LowCardinality(String),
                is_anomaly UInt8
            ) ENGINE = MergeTree()
            PARTITION BY toYYYYMM(event_time)
            ORDER BY (station_id, event_time);
        """)

    def write_stations(self, stations: List[Station]) -> None:
        """Однократная запись/апдейт справочника станций."""
        if not stations:
            return
        data = [
            [
                s.station_id,
                s.station_code,
                s.name,
                s.city,
                s.region,
                s.latitude,
                s.longitude,
                s.elevation_m,
                s.sensor_type,
            ]
            for s in stations
        ]
        self._client.insert("stations", data)
        logger.info(f"Successfully upserted {len(stations)} stations")

    def write_readings(self, readings: List[StationReading]) -> None:
        """Пакетная запись показаний (батчем)."""
        if not readings:
            return
        data = [
            [
                r.reading_id,
                r.event_time,
                r.station_id,
                r.temperature_c,
                r.humidity_pct,
                r.pressure_hpa,
                r.wind_speed_ms,
                r.wind_gust_ms,
                r.dew_point_c,
                r.uv_index,
                r.air_quality_index,
                r.weather_type,
                1 if r.is_anomaly else 0,
            ]
            for r in readings
        ]
        self._client.insert("station_readings", data)
        logger.info(f"Inserted batch of {len(readings)} readings")