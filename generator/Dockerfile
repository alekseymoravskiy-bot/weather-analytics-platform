FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
# копируем код генератора в подпапку /generator (чтобы сохранялись пути импортов)
COPY . ./generator
ENV PYTHONPATH=/app
CMD ["python", "-m", "generator.main"]