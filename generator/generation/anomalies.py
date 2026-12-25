import random
from dataclasses import replace
from generator.models import StationReading

class AnomalyPolicy:
    def __init__(self, anomaly_probability: float = 0.03):
        self.anomaly_probability = anomaly_probability

    def apply(self, reading: StationReading, rng: random.Random) -> StationReading:
        if rng.random() > self.anomaly_probability:
            return reading
        # случайный тип аномалии
        anomaly_type = rng.choice([
            "heatwave",
            "flash_freeze",
            "pressure_drop",
            "extreme_wind",
            "toxic_smog",
        ])

        temp = reading.temperature_c
        hum = reading.humidity_pct
        press = reading.pressure_hpa
        wind = reading.wind_speed_ms
        gust = reading.wind_gust_ms
        aqi = reading.air_quality_index

        if anomaly_type == "heatwave":
            temp += rng.uniform(12.0, 18.0)
            hum = max(10.0, hum - 30.0)
        elif anomaly_type == "flash_freeze":
            temp -= rng.uniform(15.0, 22.0)
        elif anomaly_type == "pressure_drop":
            press -= rng.uniform(35.0, 50.0)  # резкий циклон / типа того
        elif anomaly_type == "extreme_wind":
            wind += rng.uniform(20.0, 30.0)
            gust = wind + rng.uniform(10.0, 20.0)
        elif anomaly_type == "toxic_smog":
            aqi = rng.randint(300, 480)

        return replace(
            reading,
            temperature_c=round(temp, 1),
            humidity_pct=round(hum, 1),
            pressure_hpa=round(press, 1),
            wind_speed_ms=round(wind, 1),
            wind_gust_ms=round(gust, 1),
            air_quality_index=aqi,
            is_anomaly=True,
        )