from typing import Dict, List, Optional

from generator.generation.metrics import ClimateProfile
from generator.models import Station


CITY_PROFILES: Dict[str, Dict] = {
    "Vladivostok": {
        "station_code": "VVO-01",
        "name": "Владивосток-Маяк",
        "region": "Приморский край",
        "latitude": 43.1056,
        "longitude": 131.8735,
        "elevation_m": 25.0,
        "sensor_type": "ultrasonic",
        "climate": ClimateProfile(
            mean_annual_temp_c=5.5,
            annual_temp_amplitude_c=16.0,
            daily_temp_amplitude_c=4.5,
            humidity_base_pct=72.0,
            pressure_base_hpa=1010.0,
            wind_base_ms=6.8,
        ),
    },
    "Moscow": {
        "station_code": "MOW-01",
        "name": "Москва-ВДНХ",
        "region": "Москва",
        "latitude": 55.8304,
        "longitude": 37.6294,
        "elevation_m": 156.0,
        "sensor_type": "hybrid",
        "climate": ClimateProfile(
            mean_annual_temp_c=6.0,
            annual_temp_amplitude_c=15.0,
            daily_temp_amplitude_c=6.0,
            humidity_base_pct=75.0,
            pressure_base_hpa=1005.0,
            wind_base_ms=3.5,
        ),
    },
    "Kazan": {
        "station_code": "KZN-01",
        "name": "Казань-Центр",
        "region": "Республика Татарстан",
        "latitude": 55.7961,
        "longitude": 49.1064,
        "elevation_m": 72.0,
        "sensor_type": "mechanical",
        "climate": ClimateProfile(
            mean_annual_temp_c=4.8,
            annual_temp_amplitude_c=17.0,
            daily_temp_amplitude_c=6.5,
            humidity_base_pct=73.0,
            pressure_base_hpa=1012.0,
            wind_base_ms=4.1,
        ),
    },
    "Sochi": {
        "station_code": "AER-01",
        "name": "Сочи-Ривьера",
        "region": "Краснодарский край",
        "latitude": 43.5855,
        "longitude": 39.7231,
        "elevation_m": 15.0,
        "sensor_type": "ultrasonic",
        "climate": ClimateProfile(
            mean_annual_temp_c=14.5,
            annual_temp_amplitude_c=10.0,
            daily_temp_amplitude_c=5.0,
            humidity_base_pct=76.0,
            pressure_base_hpa=1014.0,
            wind_base_ms=2.8,
        ),
    },
    "Irkutsk": {
        "station_code": "IKT-01",
        "name": "Иркутск-Байкал",
        "region": "Иркутская область",
        "latitude": 52.2896,
        "longitude": 104.2806,
        "elevation_m": 440.0,
        "sensor_type": "hybrid",
        "climate": ClimateProfile(
            mean_annual_temp_c=1.2,
            annual_temp_amplitude_c=22.0,
            daily_temp_amplitude_c=8.0,
            humidity_base_pct=68.0,
            pressure_base_hpa=990.0,
            wind_base_ms=3.2,
        ),
    },
}

GENERIC_PROFILE = ClimateProfile(
    mean_annual_temp_c=7.0,
    annual_temp_amplitude_c=14.0,
    daily_temp_amplitude_c=5.5,
    humidity_base_pct=70.0,
    pressure_base_hpa=1013.0,
    wind_base_ms=3.5,
)
class StationCatalog:
    def __init__(self, requested_cities: List[str]):
        self._stations: List[Station] = []
        self._profiles: Dict[int, ClimateProfile] = {}

        current_id = 1
        for city in requested_cities:
            data = CITY_PROFILES.get(city)
            if data:
                station = Station(
                    station_id=current_id,
                    station_code=data["station_code"],
                    name=data["name"],
                    city=city,
                    region=data["region"],
                    latitude=data["latitude"],
                    longitude=data["longitude"],
                    elevation_m=data["elevation_m"],
                    sensor_type=data["sensor_type"],
                )
                profile = data["climate"]
            else:
                # для неизвестного города
                station = Station(
                    station_id=current_id,
                    station_code=f"{city[:3].upper()}-01",
                    name=f"{city}-Метео",
                    city=city,
                    region="Не указан",
                    latitude=50.0,
                    longitude=40.0,
                    elevation_m=100.0,
                    sensor_type="hybrid",
                )
                profile = GENERIC_PROFILE

            self._stations.append(station)
            self._profiles[current_id] = profile
            current_id += 1

    def get_stations(self) -> List[Station]:
        return self._stations

    def get_profile(self, station_id: int) -> ClimateProfile:
        return self._profiles.get(station_id, GENERIC_PROFILE)