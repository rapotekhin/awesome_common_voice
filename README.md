# 🎤 Common Voice UI

Интерфейс для сбора и оценки голосовых данных, аналогичный Mozilla Common Voice.

## 🚀 Быстрый запуск

openssl req -x509 -out cert.pem -keyout key.pem -newkey rsa:2048 -nodes -sha256  -subj '/CN=localhost' -extensions EXT -config <( printf "[dn]\nCN=localhost\n[req]\ndistinguished_name = dn\n[EXT]\nsubjectAltName=DNS:localhost\nkeyUsage=digitalSignature\nextendedKeyUsage=serverAuth")

sudo cp cert.pem /usr/local/share/ca-certificates/selfsigned.crt
sudo update-ca-certificates

### Запуск через Docker (рекомендуется)

```bash
# Клонируйте репозиторий или перейдите в директорию проекта
cd awesome_common_voice

# Запустите приложение
docker-compose up --build
```

Интерфейс будет доступен по адресу: **http://localhost:8081**

### Запуск без Docker

```bash
# Установите зависимости
pip install -r requirements.txt

# Запустите приложение
cd frontend
python app.py
```

## 📁 Структура данных

После запуска в папке `./data` будут созданы:

- `audio/` - папка с аудиофайлами в формате WAV
- `metadata.csv` - метаданные записей
- `users.csv` - данные пользователей

## 🎯 Функциональность

### 🎤 Говорить
- Получение текста для записи
- Запись аудио с микрофона
- Сохранение записи с привязкой к тексту

### 👂 Послушать  
- Прослушивание записанных аудио
- Оценка качества записей (👍/👎)
- Навигация между записями

### ✍️ Записать
- Добавление новых текстов для записи
- Тексты становятся доступны другим пользователям

### 👥 Пользователи
- Простая регистрация (email + пароль + имя)
- Авторизация
- Разделение ролей (автор текста / записывающий / оценивающий)

## 🔧 Технические детали

### Стек технологий
- **Frontend**: Gradio (Python)
- **Backend**: Python + Pandas
- **Storage**: CSV файлы + WAV аудио
- **Container**: Docker + Docker Compose

### Формат метаданных (metadata.csv)
```csv
"id","filepath","text","datetime_text_creation","datetime_audio_recording","owner","recorder","up_votes","down_votes","duration_seconds"
```

### Правила использования
- Пользователь не может записывать свои собственные тексты
- Пользователь не может оценивать свои записи  
- Все данные сохраняются локально без внешних зависимостей

## 🐳 Docker конфигурация

### Порты
- **8081** - веб-интерфейс Gradio

### Volumes
- `./data:/app/data` - данные приложения (CSV + аудио)

### Переменные окружения
- `PYTHONPATH=/app` - для корректного импорта модулей

## 🔒 Безопасность

⚠️ **Внимание**: Данная реализация предназначена для использования в закрытом контуре. 

- Пароли хранятся в открытом виде
- Нет валидации email
- Нет защиты от CSRF/XSS
- Не используйте в продакшене без дополнительной защиты

## 📝 Логи и отладка

Для просмотра логов Docker:
```bash
docker-compose logs -f voice-ui
```

Для остановки:
```bash
docker-compose down
```

Для полной очистки (включая данные):
```bash
docker-compose down -v
rm -rf ./data
```

## 🛠️ Разработка

### Структура проекта
```
project/
├── frontend/         # UI на Gradio
│   └── app.py       # Главный файл приложения
├── backend/          # Логика работы с данными
│   └── data_manager.py # Управление CSV и аудио
├── data/             # Данные (создается автоматически)
│   ├── audio/        # WAV файлы
│   ├── metadata.csv  # Метаданные записей
│   └── users.csv     # Пользователи
├── Dockerfile        # Конфигурация контейнера
├── docker-compose.yml # Оркестрация
├── requirements.txt  # Python зависимости
└── README.md        # Документация
```

### Добавление новых функций

1. Модификация `backend/data_manager.py` для работы с данными
2. Обновление `frontend/app.py` для UI изменений
3. Пересборка Docker образа: `docker-compose up --build`

## 🐛 Известные ограничения

- Нет ограничений на длину записи
- Нет проверки качества аудио
- Простейшая система пользователей
- Отсутствует пагинация для больших объемов данных

## 📊 Статистика

Приложение автоматически ведет статистику:
- Общее количество текстов
- Количество записанных аудио
- Общее количество оценок

---

**Создано для учебных и исследовательских целей** 🎓
