# Weather Analytics Platform

End-to-end система сбора и анализа потоковых данных метеостанций.

## Предметная область
Погодные станции (DIM stations + FACT station_readings).

## Архитектура
Генератор → ClickHouse → Superset / Jupyter

(схема будет добавлена позже)

## Запуск
```bash
cp .env.example .env
docker compose up --build
```

## Порты и доступы

| Сервис | Порт | Логин / пароль |
| :--- | :--- | :--- |
| ClickHouse | 8123 | default / (пусто) |
| Superset | 8088 | admin / admin |
| Jupyter | 8888 | token: weather |

## Скриншоты
(будут добавлены)