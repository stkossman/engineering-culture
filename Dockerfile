FROM python:3.12-slim

WORKDIR /app

# Налаштування контейнера передаються процесу через оточення.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/src \
    APP_HOST=0.0.0.0

# Зміна коду не скидає кеш встановлених залежностей.
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY src/ ./src/

# Процесу достатньо читати код і слухати непривілейований порт.
RUN useradd --uid 10001 --create-home app
USER app

# Точка входу використовує налаштування хоста й порту застосунку.
EXPOSE 8000
CMD ["python", "-m", "app"]
