import math
import random
from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime
from generator.generation.seasonality import annual_factor, diurnal_factor

def _clamp(val: float, low: float, high: float) -> float:
    return max(low, min(high, val))

@dataclass(frozen=True, slots=True)
class ClimateProfile:
    mean_annual_temp_c: float
    annual_temp_amplitude_c: float
    daily_temp_amplitude_c: float
    humidity_base_pct: float
    pressure_base_hpa: float
    wind_base_ms: float

@dataclass(frozen=True, slots=True)
class ReadingContext:
    at: datetime
    temperature_c: float = 0.0

class MetricSampler(ABC):
    @abstractmethod
    def sample(self, ctx: ReadingContext, rng: random.Random) -> float:
        pass

class TemperatureSampler(MetricSampler):
    def __init__(self, profile: ClimateProfile):
        self.profile = profile

    def sample(self, ctx: ReadingContext, rng: random.Random) -> float:
        ann = annual_factor(ctx.at) * self.profile.annual_temp_amplitude_c
        diu = diurnal_factor(ctx.at) * self.profile.daily_temp_amplitude_c
        noise = rng.gauss(0, 1.5)
        return round(self.profile.mean_annual_temp_c + ann + diu + noise, 1)

class HumiditySampler(MetricSampler):
    def __init__(self, profile: ClimateProfile):
        self.profile = profile

    def sample(self, ctx: ReadingContext, rng: random.Random) -> float:
        #днем и в тепле относительная влажность падает
        temp_shift = (ctx.temperature_c - self.profile.mean_annual_temp_c) * 1.2
        noise = rng.gauss(0, 4.0)
        hum = self.profile.humidity_base_pct - temp_shift + noise
        return round(_clamp(hum, 10.0, 100.0), 1)

class PressureSampler(MetricSampler):
    def __init__(self, profile: ClimateProfile):
        self.profile = profile

    def sample(self, ctx: ReadingContext, rng: random.Random) -> float:
        noise = rng.gauss(0, 3.0)
        return round(_clamp(self.profile.pressure_base_hpa + noise, 920.0, 1060.0), 1)


class WindSpeedSampler(MetricSampler):
    def __init__(self, profile: ClimateProfile):
        self.profile = profile

    def sample(self, ctx: ReadingContext, rng: random.Random) -> float:
        # ветер
        sigma = 0.4
        mu = math.log(max(self.profile.wind_base_ms, 0.5)) - (sigma ** 2) / 2
        speed = rng.lognormvariate(mu, sigma)
        return round(_clamp(speed, 0.0, 45.0), 1)


class WindGustSampler(MetricSampler):
    def __init__(self, wind_sampler: WindSpeedSampler):
        self.wind_sampler = wind_sampler

    def sample_gust(self, wind_speed: float, rng: random.Random) -> float:
        gust = wind_speed + rng.uniform(1.0, 6.0) + rng.expovariate(0.5)
        return round(_clamp(gust, wind_speed, 65.0), 1)

    def sample(self, ctx: ReadingContext, rng: random.Random) -> float:
        speed = self.wind_sampler.sample(ctx, rng)
        return self.sample_gust(speed, rng)


class DewPointSampler(MetricSampler):
    def sample_dew_point(self, temp_c: float, humidity_pct: float) -> float:
        # рассчет точки росы
        td = temp_c - ((100.0 - humidity_pct) / 5.0)
        return round(td, 1)

    def sample(self, ctx: ReadingContext, rng: random.Random) -> float:
        return self.sample_dew_point(ctx.temperature_c, 70.0)

class UVIndexSampler(MetricSampler):
    def sample(self, ctx: ReadingContext, rng: random.Random) -> float:
        hour = ctx.at.hour + ctx.at.minute / 60.0
        # уф индекс ночью равен нулю
        if hour < 6.0 or hour > 19.0:
            return 0.0
        # максимум в +- час дня
        solar = math.sin(math.pi * (hour - 6.0) / 13.0)
        ann = (annual_factor(ctx.at) + 1.0) / 2.0  # летом выше
        uv = solar * (3.0 + 8.0 * ann) + rng.uniform(-0.3, 0.3)
        return round(_clamp(uv, 0.0, 15.0), 1)

class AirQualityIndexSampler(MetricSampler):
    def sample(self, ctx: ReadingContext, rng: random.Random) -> int:
        # индекс качества воздуха
        hour = ctx.at.hour
        rush_hour = 15.0 if hour in (8, 9, 18, 19) else 0.0
        base = 35.0 + rush_hour + rng.gauss(0, 10.0)
        return int(_clamp(base, 5.0, 500.0))