FROM apache/superset:3.1.0
USER root
# Устанавливаем официальный драйвер clickhuose и драйвер postgres
RUN pip install --no-cache-dir clickhouse-connect psycopg2-binary
COPY docker-entrypoint.sh /docker-entrypoint.sh
# Предотвращаем ошибку Windows-окончаний строк и даем права на запуск
RUN sed -i 's/\r$//' /docker-entrypoint.sh && chmod +x /docker-entrypoint.sh
USER superset
ENTRYPOINT ["/docker-entrypoint.sh"]