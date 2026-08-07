# Учёт библиотеки

Flask + PostgreSQL + REST API. Две сущности: Author и Book (один автор — много книг).

## Запуск

1. Создать базу:
```sql
CREATE DATABASE library;
```

2. Установить зависимости:
```bash
pip install -r requirements.txt
```

3. Настроить подключение (переменные окружения, по умолчанию postgres/makar@localhost:5432/library):
```bash
export DB_USER=postgres
export DB_PASSWORD=your_password
export DB_HOST=localhost
export DB_PORT=5432
export DB_NAME=library
```

Или сразу строкой:
```bash
export DATABASE_URL="postgresql+psycopg2://postgres:your_password@localhost:5432/library"
```

4. Запустить:
```bash
python app.py
```

http://127.0.0.1:5000

## Структура

```
app.py               — модели, REST API
static/index.html    — разметка
static/style.css
static/script.js     — запросы к /api и рендер таблиц
```

## API

| | Authors | Books |
|---|---|---|
| Create | POST /api/authors | POST /api/books |
| Read | GET /api/authors, GET /api/authors/<id> | GET /api/books, GET /api/books/<id> |
| Update | PUT /api/authors/<id> | PUT /api/books/<id> |
| Delete | DELETE /api/authors/<id> | DELETE /api/books/<id> |
