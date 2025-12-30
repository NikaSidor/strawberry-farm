# 🚀 Быстрый старт

## Минимальная настройка для запуска проекта

### 1. Backend

```bash
# Перейти в директорию проекта
cd strawberry_farm

# Создать виртуальное окружение
python -m venv venv
source venv/bin/activate

# Установить зависимости
pip install -r requirements.txt

# Создать .env файл
cat > .env << EOL
SECRET_KEY=your-secret-key-change-in-production
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
DB_NAME=strawberry_farm
DB_USER=postgres
DB_PASSWORD=postgres
DB_HOST=localhost
DB_PORT=5432
REDIS_URL=redis://localhost:6379/0
EOL

# Создать БД
createdb strawberry_farm

# Применить миграции
python manage.py migrate

# Создать суперпользователя
python manage.py createsuperuser

# Запустить сервер
python manage.py runserver
```

### 2. Celery (в отдельных терминалах)

```bash
# Terminal 1 - Worker
celery -A config worker -l info

# Terminal 2 - Beat
celery -A config beat -l info
```

### 3. Frontend

```bash
cd frontend

# Создать .env файл
echo "VITE_API_URL=http://localhost:8000/api" > .env

# Установить зависимости
npm install

# Запустить dev сервер
npm run dev
```

### 4. Доступ к приложению

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000/api
- **Admin панель**: http://localhost:8000/admin
- **API документация**: http://localhost:8000/api/swagger/

## Тестовые данные

После запуска можно создать тестовые данные через админ-панель:

1. Создайте категории продуктов
2. Добавьте продукты
3. Создайте планы подписки
4. Добавьте экскурсии и временные слоты
5. Создайте несколько постов в блоге

## Настройка Stripe (опционально)

Для тестирования платежей:

1. Зарегистрируйтесь на https://stripe.com
2. Получите тестовые ключи
3. Добавьте в .env:
```
STRIPE_PUBLIC_KEY=pk_test_xxxxx
STRIPE_SECRET_KEY=sk_test_xxxxx
STRIPE_WEBHOOK_SECRET=whsec_xxxxx
```

## Минимальные требования

- Python 3.10+
- PostgreSQL 14+
- Redis 6+
- Node.js 18+
- npm или yarn

## Решение проблем

### Ошибка подключения к БД
Убедитесь что PostgreSQL запущен и доступен

### Ошибка Redis
Убедитесь что Redis запущен:
```bash
redis-server
```

### Ошибки миграций
Попробуйте:
```bash
python manage.py migrate --run-syncdb
```

### Frontend не видит API
Проверьте CORS настройки в `config/settings.py`

