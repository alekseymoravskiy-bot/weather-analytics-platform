import math
from datetime import datetime


def annual_factor(dt: datetime) -> float:
    """
    Годовой цикл [-1.0, 1.0].
    Пик тепла (+1.0) приходится на середину лета.
    Минимум (-1.0) на середину января
    """
    day_of_year = dt.timetuple().tm_yday
    peak_day = 196
    # 2 * pi * (день - пик) / 365.25
    radians = 2 * math.pi * (day_of_year - peak_day) / 365.25
    return math.cos(radians)


def diurnal_factor(dt: datetime) -> float:
    """
    Суточный цикл [-1.0, 1.0].
    Пик тепла (+1.0) приходится на 15 часов
    Минимум (-1.0) около 3-4 утра (перед рассветом)
    """
    hour_of_day = dt.hour + dt.minute / 60.0 + dt.second / 3600.0
    peak_hour = 15.0
    radians = 2 * math.pi * (hour_of_day - peak_hour) / 24.0
    return math.cos(radians)