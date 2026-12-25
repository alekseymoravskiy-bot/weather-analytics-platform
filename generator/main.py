import logging
import random
import signal
import sys
import time
from datetime import datetime, timezone
from typing import Callable, TypeVar
from generator.config import config
from generator.generation.catalog import StationCatalog
from generator.generation.weather import WeatherReadingGenerator
from generator.writer import ClickHouseWriter

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("weather_generator")
T = TypeVar("T")

def retry_with_backoff(operation: Callable[[], T], operation_name: str) -> T:
    """Выполняет операцию с экспоненциальным backoff и джиттером."""
    r_cfg = config.retry
    attempt = 1
    current_delay = r_cfg.base_delay

    while attempt <= r_cfg.max_attempts:
        try:
            return operation()
        except Exception as e:
            if attempt == r_cfg.max_attempts:
                logger.error(f"Failed {operation_name} after {attempt} attempts: {e}")
                raise

            jitter = random.uniform(0.8, 1.2)
            sleep_time = min(current_delay * jitter, r_cfg.max_delay)
            logger.warning(
                f"Attempt {attempt}/{r_cfg.max_attempts} for '{operation_name}' failed: {e}. "
                f"Retrying in {sleep_time:.2f}s..."
            )
            time.sleep(sleep_time)
            current_delay *= r_cfg.backoff_factor
            attempt += 1

class Application:
    def __init__(self):
        self._stopped = False
        signal.signal(signal.SIGINT, self._handle_shutdown)
        signal.signal(signal.SIGTERM, self._handle_shutdown)

    def _handle_shutdown(self, signum, frame):
        logger.info(f"Shutdown signal received ({signum}). Finishing up current cycle...")
        self._stopped = True

    def run(self):
        logger.info("Starting Weather Analytics Data Generator...")
        logger.info(
            f"Config: Batch size = {config.generator.batch_size}, "
            f"Interval = {config.generator.interval_seconds}s, "
            f"Cities = {config.generator.cities}"
        )

        catalog = StationCatalog(config.generator.cities)
        stations = catalog.get_stations()
        reading_gen = WeatherReadingGenerator(
            catalog=catalog,
            anomaly_probability=config.generator.anomaly_probability,
            seed=config.generator.seed,
        )

        writer = ClickHouseWriter(config.clickhouse)

        # 1.Подключение и инициализация таблиц с retry
        retry_with_backoff(writer.connect, "ClickHouse Connect")
        retry_with_backoff(writer.init_schema, "Init Schema")

        # 2.однократная запись станций
        retry_with_backoff(
            lambda: writer.write_stations(stations),
            "Insert Stations Catalog"
        )

        # 3.Главный цикл генерации
        logger.info("Entering continuous streaming loop...")
        while not self._stopped:
            now = datetime.now(timezone.utc)
            batch = []

            # Формируем батч заданного размера, распределяя показания по станциям
            for _ in range(config.generator.batch_size):
                station = random.choice(stations)
                reading = reading_gen.generate_reading(station, now)
                batch.append(reading)

            # Пакетная запись с retry-политикой
            retry_with_backoff(
                lambda: writer.write_readings(batch),
                f"Write batch of {len(batch)} readings"
            )

            # Ожидание до следующего тика с проверкой флага остановки
            elapsed = 0.0
            step = 0.2
            while elapsed < config.generator.interval_seconds and not self._stopped:
                time.sleep(step)
                elapsed += step

        logger.info("Generator stopped gracefully. Goodbye!")

if __name__ == "__main__":
    app = Application()
    app.run()