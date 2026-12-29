# Weather Analytics Platform

End-to-end система потокового сбора, хранения и аналитической обработки метеорологических данных в реальном времени.

---

## 1. Описание проекта и предметная область

Проект представляет собой распределённую аналитическую платформу для мониторинга климатических показателей сети метеостанций:
- **Предметная область:** погодные станции и непрерывный поток метеоизмерений.
- **Генерация данных:** автономный генератор на Python имитирует реалистичные физические показатели (температура, относительная влажность, атмосферное давление, скорость и порывы ветра, точка росы, УФ-индекс, индекс качества воздуха AQI, категории погодных условий).
- **Математическая модель:** генератор учитывает суточную гармонику (`diurnal_factor`), годовую сезонность (`annual_factor`), географические и высотные особенности станций, а также вносит стохастический шум и управляемые климатические аномалии.
- **Стек:** Python 3.11, ClickHouse, Apache Superset, PostgreSQL, Redis, Jupyter Notebook, Docker Compose.

---

## 2. Архитектура системы

Вся платформа разворачивается в изолированной сети Docker Compose.

![Architecture](docs/screenshots/10_architecture.png)

### Компоненты платформы:
1. **Generator (Python):** непрерывный генератор синтетических событий, реализующий паттерн *Strategy* для расчета метрик, батчевую запись, экспоненциальный retry с джиттером и *graceful shutdown*.
2. **ClickHouse:** колоночная аналитическая СУБД. Хранит справочники станций, детальные факты измерений и автоматически агрегирует данные через Materialized View в почасовую витрину.
3. **Apache Superset:** BI-платформа для визуализации оперативных показателей.
4. **PostgreSQL & Redis:** хранилище метаданных и кэширующий слой для Superset.
5. **Jupyter Notebook:** окружение для ad-hoc анализа, верификации гипотез и валидации аномалий через SQL.

---

## 3. Модель данных

База данных: `weather`

### DIM: Справочник станций (`stations`)
- **Зерно:** одна строка = одна уникальная метеостанция.
- **Поля:**
  - `station_id` (UInt32, PK) — суррогатный ключ станции.
  - `station_code` (String) — мнемонический код (например, `VVO-01`).
  - `name` (String) — наименование площадки.
  - `city` (String), `region` (String) — географическая привязка.
  - `latitude` (Float64), `longitude` (Float64) — координаты.
  - `elevation_m` (Float32) — высота над уровнем моря (м).
  - `sensor_type` (LowCardinality(String)) — тип сенсоров (`ultrasonic`, `mechanical`, `hybrid`).
- **Движок:** `MergeTree()` с `ORDER BY station_id`.

### FACT: Показания станций (`station_readings`)
- **Зерно:** одно комплексное показание конкретной станции в конкретный момент времени.
- **Связь:** `station_id` $\rightarrow$ `stations.station_id`.
- **Ключевые поля:** `reading_id` (UUID), `event_time` (DateTime64(3, 'UTC')), `temperature_c`, `humidity_pct`, `pressure_hpa`, `wind_speed_ms`, `wind_gust_ms`, `dew_point_c`, `uv_index`, `air_quality_index`, `weather_type`, `is_anomaly` (UInt8).
- **Движок:** `MergeTree()`, `PARTITION BY toYYYYMM(event_time)`, `ORDER BY (station_id, event_time)`.

### AGG: Почасовая витрина (`station_readings_hourly`)
- **Движок:** `SummingMergeTree()`. Наполняется в реальном времени через Materialized View `mv_station_readings_hourly`.

---

## 4. Быстрый старт

### Требования
- Установленный [Docker Desktop](https://www.docker.com/products/docker-desktop/) (с поддержкой Docker Compose v2).
- Минимум 4 ГБ свободной оперативной памяти.

### Запуск системы
```bash
# 1) клонировать репозиторий и перейти в корень проекта
git clone https://github.com/alekseymoravskiy-bot/weather-analytics-platform.git
cd weather-analytics-platform

# 2) cоздать конфигурационный файл из шаблона
cp .env.example .env

# 3) запустить сборку и старт всех сервисов
docker compose up --build -d
```

После старта:
1. Docker проверит статус здоровья (`healthcheck`) у ClickHouse, Postgres и Redis.
2. Инициализационные скрипты в ClickHouse автоматически развернут схему и Materialized View.
3. Генератор подключится к базе, запишет справочник станций и запустит непрерывный поток данных.
4. Superset выполнит миграции метаданных и создаст администратора.

### Остановка системы
```bash
# Остановка с сохранением всех данных в volumes
docker compose down

# Полная очистка (включая volumes с данными ClickHouse и Superset)
docker compose down -v
```

---

## 5. Порты и доступы

| Сервис | URL / Порт | Учетные данные (по умолчанию) | Назначение |
| :--- | :--- | :--- | :--- |
| **ClickHouse HTTP** | `http://localhost:8123` | `default` / *(без пароля)* | Web-клиент, REST API |
| **ClickHouse Native**| `localhost:9000` | `default` / *(без пароля)* | Нативный клиент, драйверы |
| **Apache Superset** | `http://localhost:8088` | `admin` / `admin` | BI-дашборды |
| **JupyterLab** | `http://localhost:8888` | токен: `weather` | Аналитический ноутбук |
| **PostgreSQL** | `localhost:5432` | `superset` / `superset` | Метаданные Superset |
| **Redis** | `localhost:6379` | *(без пароля)* | Кэш и очереди задач |

---

## 6. Возможности и архитектурные решения

- [x] **Автономный старт:** генератор и дашборды поднимаются без ручных скриптов.
- [x] **Батчевая запись:** события передаются пакетами через официальный драйвер `clickhouse-connect`.
- [x] **Отказоустойчивость:** экспоненциальный retry с джиттером предотвращает падение генератора при старте БД.
- [x] **Graceful Shutdown:** корректный перехват сигналов `SIGINT` / `SIGTERM` с завершением активной транзакции.
- [x] **Автоматическая инициализация:** скрипты DDL монтируются в `/docker-entrypoint-initdb.d`.
- [x] **Materialized View:** вычисление почасовых витрин на лету внутри СУБД.
- [x] **Персистентность:** именованные volumes (`clickhouse_data`, `superset_db_data`, `superset_home`) гарантируют сохранение данных после перезапуска.

---

## 7. Скриншоты работы платформы

### 7.1. Apache Superset — Realtime Dashboard
# Дашборд содержит:
- временной ряд (в т.ч. на данных Materialized View `station_readings_hourly`);
- разбивку по категориям (bar/pie по городам / типам погоды);
- таблицу топ-N станций;
- KPI / Big Number (например, доля аномалий или средняя температура);
- интерактивный фильтр по городу (или времени).

*Интерактивный дашборд метеоаналитики: временной ряд из Materialized View, распределение измерений по городам, таблица станций и KPI аномалий.*

![Superset Dashboard](docs/screenshots/01_dashboard_overview.png)

*Демонстрация работы интерактивного фильтра по городам:*

![Superset Filter](docs/screenshots/02_dashboard_filter.png)

*Один из чартов построен на данных Materialized View (station_readings_hourly):*

![03_mv_chart.png](docs/screenshots/03_mv_chart.png)

---

### 7.2. Jupyter Notebook — Аналитика и валидация
*Почасовые графики температуры и категориальное распределение показателей (Plotly):*

![Jupyter Plots](docs/screenshots/06_3-6J-first_chart.png)

*Таблица аналитического обнаружения аномалий (порывы ветра, скачки AQI, перепады давления):*

![Jupyter Anomalies](docs/screenshots/08_5-6J-anomalies_table.png)

---

## 8. Структура репозитория

```text
weather-analytics-platform/
├── .env.example              # Шаблон переменных окружения
├── .gitignore                # Исключения Git (скрывает .env, .venv и кэш)
├── README.md                 # Документация проекта
├── docker-compose.yml        # Оркестрация всех сервисов
├── clickhouse/
│   ├── init/                 # Инициализационные SQL-скрипты
│   │   ├── 01_databases.sql
│   │   ├── 02_tables.sql
│   │   └── 03_materialized_views.sql
│   └── users.d/              # Конфигурация аутентификации ClickHouse
├── generator/
│   ├── Dockerfile            # Образ генератора
│   ├── requirements.txt      # Зависимости генератора
│   ├── config.py             # Чтение настроек из env
│   ├── models.py             # Датаклассы Station и StationReading
│   ├── writer.py             # Пакетная запись в ClickHouse
│   ├── main.py               # Точка входа, Retry и главный цикл
│   └── generation/           # Модули математической генерации
│       ├── seasonality.py    # Суточные и годовые циклы
│       ├── metrics.py        # Паттерн Strategy для метрик
│       ├── anomalies.py      # Внедрение аномалий
│       ├── catalog.py        # Справочник городов и климатических профилей
│       └── weather.py        # Сборка финального показания
├── jupyter/
│   ├── Dockerfile            # Образ JupyterLab
│   ├── requirements.txt      # Аналитические библиотеки (pandas, plotly и др.)
│   └── notebooks/
│       └── weather_analysis.ipynb # Аналитический ноутбук
├── superset/
│   ├── Dockerfile            # Образ Apache Superset с драйверами ClickHouse
│   └── docker-entrypoint.sh  # Автоматическая инициализация и миграции
└── docs/
    └── screenshots/          # Скриншоты работающей системы
```

---

## 9. Конфигурация и переменные окружения

Все компоненты платформы строго следуют методологии *12-Factor App*:
- Никакие пароли, хосты и секретные ключи не захардкожены в исходном коде.
- Все параметры считываются из переменных окружения (в локальной разработке — из файла `.env`).
- Файл `.env` включён в `.gitignore` и не попадает в публичный репозиторий.