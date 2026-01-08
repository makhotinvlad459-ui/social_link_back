FROM python:3.11-slim

WORKDIR /app

# Установка Poetry
RUN pip install poetry==1.6.1

# Копирование зависимостей
COPY pyproject.toml ./

# Установка зависимостей
RUN poetry config virtualenvs.create false \
    && poetry install --no-dev --no-interaction --no-ansi

# Копирование кода приложения
COPY . .

# Создание директории для загрузок
RUN mkdir -p uploads

# Запуск приложения
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]