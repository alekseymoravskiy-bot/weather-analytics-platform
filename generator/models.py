from dataclasses import dataclass
from datetime import datetime
#dim станции
@dataclass(frozen=True, slots=True)
class Station:
    station_id: int               # PK
    station_code: str             # Код станции
    name: str                     # Название станции
    city: str                     # Город
    region: str                   # Регион
    latitude: float               # Широта
    longitude: float              # Долгота
    elevation_m: float            # Высота над уровнем моря (метры)
    sensor_type: str              # ultrasonic / mechanical / hybrid
# факт- показания станций
@dataclass(frozen=True, slots=True)
class StationReading:
    reading_id: str               # PK / UUID записи
    event_time: datetime          # Метка времени измерения
    station_id: int               # FK -> Station.station_id
    temperature_c: float          # Температура (°C)
    humidity_pct: float           # Влажность (%)
    pressure_hpa: float           # Атмосферное давление (гПа)
    wind_speed_ms: float          # Скорость ветра (м/с)
    wind_gust_ms: float           # Порыв ветра (м/с)
    dew_point_c: float            # Точка росы (°C)
    uv_index: float               # уф-индекс
    air_quality_index: int        # Индекс качества воздуха
    weather_type: str             # clear / cloudy / fog / rain / snow / storm
    is_anomaly: bool              # Флаг аномалии (True / False)