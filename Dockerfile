FROM python:3.10-slim

# Устанавливаем системные зависимости для аудио
RUN apt-get update && apt-get install -y \
    libsndfile1 \
    ffmpeg \
    && rm -rf /var/lib/apt/lists/*

# Создаем рабочую директорию
WORKDIR /app

# Копируем файл зависимостей
COPY requirements.txt .

# Устанавливаем Python зависимости
RUN pip install --no-cache-dir -r requirements.txt

# Копируем код приложения
COPY frontend/ ./frontend/
COPY backend/ ./backend/

# Создаем директорию для данных
RUN mkdir -p /app/data/audio

# Открываем порт
EXPOSE 8081

# Запускаем приложение
CMD ["python", "frontend/app.py"]
