import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import List

def _load_dotenv(filepath: Path) -> None:
    if not filepath.exists():
        return
    with open(filepath, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip())

_env_path = Path(__file__).resolve().parent.parent / ".env"
_load_dotenv(_env_path)

@dataclass(frozen=True)
class GeneratorConfig:
    batch_size: int = int(os.getenv("GENERATOR_BATCH_SIZE", "50"))
    interval_seconds: float = float(os.getenv("GENERATOR_INTERVAL_SECONDS", "2.0"))
    seed: int = int(os.getenv("GENERATOR_SEED", "42"))
    anomaly_probability: float = float(os.getenv("GENERATOR_ANOMALY_PROBABILITY", "0.03"))
    cities: List[str] = field(
        default_factory=lambda: [
            c.strip()
            for c in os.getenv("GENERATOR_CITIES","Vladivostok,Moscow,Kazan,Sochi,Irkutsk").split(",")
            if c.strip()
        ]
    )

@dataclass(frozen=True)
class ClickHouseConfig:
    host: str = os.getenv("CLICKHOUSE_HOST", "localhost")
    http_port: int = int(os.getenv("CLICKHOUSE_HTTP_PORT", "8123"))
    native_port: int = int(os.getenv("CLICKHOUSE_NATIVE_PORT", "9000"))
    database: str = os.getenv("CLICKHOUSE_DATABASE", "weather")
    user: str = os.getenv("CLICKHOUSE_USER", "default")
    password: str = os.getenv("CLICKHOUSE_PASSWORD", "")

@dataclass(frozen=True)
class RetryConfig:
    max_attempts: int = int(os.getenv("RETRY_MAX_ATTEMPTS", "5"))
    base_delay: float = float(os.getenv("RETRY_BASE_DELAY", "1.0"))
    max_delay: float = float(os.getenv("RETRY_MAX_DELAY", "30.0"))
    backoff_factor: float = float(os.getenv("RETRY_BACKOFF_FACTOR", "2.0"))

@dataclass(frozen=True)
class AppConfig:
    generator: GeneratorConfig = field(default_factory=GeneratorConfig)
    clickhouse: ClickHouseConfig = field(default_factory=ClickHouseConfig)
    retry: RetryConfig = field(default_factory=RetryConfig)
config = AppConfig()