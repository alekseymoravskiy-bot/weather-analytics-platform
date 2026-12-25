import random
import uuid
from datetime import datetime
from generator.generation.anomalies import AnomalyPolicy
from generator.generation.catalog import StationCatalog
from generator.generation.metrics import (
    AirQualityIndexSampler,
    DewPointSampler,
    HumiditySampler,
    PressureSampler,
    ReadingContext,
    TemperatureSampler,
    UVIndexSampler,
    WindGustSampler,
    WindSpeedSampler,
)
from generator.models import Station, StationReading

def _determine_weather_type(
    temp_c: float,
    hum_pct: float,
    wind_ms: float,
    press_hpa: float,
    rng: random.Random,
) -> str:
    # определение типа погоды по текущим показаниям
    if wind_ms > 16.0 and hum_pct > 80.0:
        return "storm"
    if hum_pct > 92.0 and wind_ms < 2.5:
        return "fog"
    if hum_pct > 80.0:
        return "snow" if temp_c < 0.0 else "rain"
    if hum_pct > 65.0 or press_hpa < 1000.0:
        return "cloudy"
    return "clear"

class WeatherReadingGenerator:
    def __init__(
        self,
        catalog: StationCatalog,
        anomaly_probability: float = 0.03,
        seed: int = 42,
    ):
        self.catalog = catalog
        self.rng = random.Random(seed)
        self.anomaly_policy = AnomalyPolicy(anomaly_probability)
        self.dew_point_sampler = DewPointSampler()

    def generate_reading(self, station: Station, event_time: datetime) -> StationReading:
        profile = self.catalog.get_profile(station.station_id)

        # 1.Сэмплируем температуру
        temp_sampler = TemperatureSampler(profile)
        ctx = ReadingContext(at=event_time)
        temp_c = temp_sampler.sample(ctx, self.rng)

        # 2.Создаем контекст с реальной температурой
        ctx = ReadingContext(at=event_time, temperature_c=temp_c)

        # 3.Сэмплируем остальные показатели
        hum_pct = HumiditySampler(profile).sample(ctx, self.rng)
        press_hpa = PressureSampler(profile).sample(ctx, self.rng)
        wind_speed_sampler = WindSpeedSampler(profile)
        wind_speed = wind_speed_sampler.sample(ctx, self.rng)
        wind_gust = WindGustSampler(wind_speed_sampler).sample_gust(wind_speed, self.rng)
        dew_point = self.dew_point_sampler.sample_dew_point(temp_c, hum_pct)
        uv = UVIndexSampler().sample(ctx, self.rng)
        aqi = AirQualityIndexSampler().sample(ctx, self.rng)

        # 4.Определяем тип погоды
        weather_type = _determine_weather_type(temp_c, hum_pct, wind_speed, press_hpa, self.rng)

        # 5.Собираем объект
        reading = StationReading(
            reading_id=str(uuid.uuid4()),
            event_time=event_time,
            station_id=station.station_id,
            temperature_c=temp_c,
            humidity_pct=hum_pct,
            pressure_hpa=press_hpa,
            wind_speed_ms=wind_speed,
            wind_gust_ms=wind_gust,
            dew_point_c=dew_point,
            uv_index=uv,
            air_quality_index=aqi,
            weather_type=weather_type,
            is_anomaly=False,
        )

        # 6.Пропускаем через проверку аномалий
        return self.anomaly_policy.apply(reading, self.rng)