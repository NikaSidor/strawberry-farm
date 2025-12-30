# 🍓 Премиум ягоды - Веб-платформа клубничной фермы

Полноценная веб-платформа для клубничной фермы с интернет-магазином, подписками, бронированием экскурсий, CRM для B2B клиентов и блогом.

## 📋 Возможности

### 🛒 Интернет-магазин
- Каталог продуктов с фильтрами и поиском
- Система скидок для оптовых покупателей
- Калькулятор стоимости с учетом объема
- Корзина и оформление заказов
- Отзывы о продуктах

### 📦 Система подписок (Recurring Revenue Model)
- Еженедельные, двухнедельные и месячные планы
- Автоматические регулярные платежи через Stripe
- Управление подписками (пауза, возобновление, отмена)
- Пропуск доставок
- Специальные цены для подписчиков

### 🌾 Онлайн-бронирование экскурсий "U-Pick"
- Интерактивный календарь доступности
- Выбор временных слотов
- Онлайн-оплата бронирований
- Автоматические напоминания
- Управление групповыми бронированиями

### 👔 CRM для B2B клиентов
- Профили B2B клиентов (рестораны, кондитерские)
- История заказов и статистика
- Автоматические персонализированные предложения
- Индивидуальные скидки и условия
- Заметки и коммуникация с клиентами

### 📝 Блог с контентом
- Статьи о выращивании гидропоники
- Рецепты с клубникой
- Галереи фото (поддержка Canon 550D с EXIF данными)
- Видео с YouTube/Vimeo или загрузка файлов
- Теги и категории
- SEO-оптимизация статей

### 🔍 SEO и маркетинг
- Автоматическая генерация sitemap.xml
- Robots.txt
- SEO-метатеги для всех страниц
- Local Business Schema.org разметка
- Google Analytics и Яндекс.Метрика
- Open Graph для социальных сетей

### 🔐 Интеграция с 1С
- Автоматическая синхронизация заказов
- XML обмен данными
- Периодическая синхронизация через Celery

### 💳 Платежная система
- Интеграция Stripe для приема платежей
- Поддержка разовых и регулярных платежей
- Webhook для обработки событий
- История платежей

## 🛠 Технологический стек

### Backend
- **Django 4.2** - основной фреймворк
- **Django REST Framework** - REST API
- **PostgreSQL** - база данных
- **Celery** - фоновые задачи и периодические операции
- **Redis** - кэширование и Celery broker
- **Stripe** - платежная система

### Frontend
- **React 18** с TypeScript
- **Vite** - сборка
- **TailwindCSS** - стилизация
- **React Router** - маршрутизация
- **TanStack Query** - управление состоянием сервера
- **Zustand** - управление клиентским состоянием
- **React Hook Form** - формы
- **Stripe Elements** - платежные формы

### Дополнительные инструменты
- **CKEditor** - WYSIWYG редактор для блога
- **django-taggit** - система тегов
- **Pillow** - обработка изображений
- **reportlab** - генерация PDF
- **drf-yasg** - документация API

## 🚀 Установка и запуск

### Предварительные требования
- Python 3.10+
- Node.js 18+
- PostgreSQL 14+
- Redis 6+

### Установка Backend

```bash
# Клонировать репозиторий
cd strawberry_farm

# Создать виртуальное окружение
python -m venv venv
source venv/bin/activate  # На Windows: venv\Scripts\activate

# Установить зависимости
pip install -r requirements.txt

# Скопировать .env файл
cp .env.example .env
# Отредактировать .env с вашими настройками

# Создать базу данных PostgreSQL
createdb strawberry_farm

# Применить миграции
python manage.py migrate

# Создать суперпользователя
python manage.py createsuperuser

# Собрать статические файлы
python manage.py collectstatic --noinput

# Запустить сервер разработки
python manage.py runserver
```

### Запуск Celery

```bash
# В отдельном терминале запустить Celery worker
celery -A config worker -l info

# В ещё одном терминале запустить Celery beat (периодические задачи)
celery -A config beat -l info
```

### Установка Frontend

```bash
cd frontend

# Установить зависимости
npm install

# Запустить сервер разработки
npm run dev

# Или собрать для продакшена
npm run build
```

## 📁 Структура проекта

```
strawberry_farm/
├── config/                 # Настройки Django
│   ├── settings.py
│   ├── urls.py
│   ├── celery.py
│   └── wsgi.py
├── apps/                   # Приложения Django
│   ├── users/             # Пользователи и аутентификация
│   ├── products/          # Каталог продуктов
│   ├── subscriptions/     # Подписки
│   ├── orders/            # Заказы и корзина
│   ├── tours/             # Экскурсии
│   ├── crm/               # CRM для B2B
│   ├── blog/              # Блог и контент
│   ├── payments/          # Платежи
│   └── seo/               # SEO настройки
├── frontend/              # React фронтенд
│   ├── src/
│   │   ├── components/    # Компоненты React
│   │   ├── pages/         # Страницы
│   │   ├── lib/           # Утилиты и API клиент
│   │   └── store/         # Zustand stores
│   ├── package.json
│   └── vite.config.ts
├── templates/             # Django шаблоны
├── static/                # Статические файлы
├── media/                 # Загруженные файлы
├── requirements.txt
└── manage.py
```

## 🔑 Основные API эндпоинты

- `/api/products/` - Каталог продуктов
- `/api/subscriptions/` - Подписки
- `/api/orders/` - Заказы
- `/api/tours/` - Экскурсии
- `/api/crm/` - CRM для B2B
- `/api/blog/` - Блог
- `/api/payments/` - Платежи
- `/api/swagger/` - Документация API (Swagger UI)
- `/api/redoc/` - Документация API (ReDoc)

## 🧪 Тестирование

```bash
# Backend тесты
python manage.py test

# Frontend тесты
cd frontend
npm test
```

## 📦 Развертывание в продакшн

### Backend (Gunicorn + Nginx)

```bash
# Установить gunicorn (уже в requirements.txt)
pip install gunicorn

# Запустить с gunicorn
gunicorn config.wsgi:application --bind 0.0.0.0:8000 --workers 4
```

### Frontend

```bash
cd frontend
npm run build
# Файлы будут в ../static/frontend/
```

### Nginx конфигурация

```nginx
server {
    listen 80;
    server_name premiumagody.ru;

    location / {
        root /path/to/strawberry_farm/static/frontend;
        try_files $uri $uri/ /index.html;
    }

    location /api/ {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    location /media/ {
        alias /path/to/strawberry_farm/media/;
    }
}
```

## 🔧 Настройка окружения

### Переменные окружения (.env)

См. `.env.example` для полного списка переменных окружения.

Основные:
- `SECRET_KEY` - Django secret key
- `DEBUG` - режим отладки (False в продакшене)
- `DB_*` - настройки PostgreSQL
- `REDIS_URL` - URL Redis
- `STRIPE_*` - ключи Stripe
- `ONE_C_*` - настройки интеграции с 1С
- `EMAIL_*` - настройки SMTP

## 📊 Celery задачи

- **Регулярные платежи по подпискам** - каждый день в 2:00
- **Напоминания об экскурсиях** - каждый день в 10:00
- **Синхронизация с 1С** - каждые 30 минут
- **Автоматические B2B предложения** - каждый понедельник в 9:00

## 🤝 Вклад в проект

1. Fork проекта
2. Создайте feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit изменения (`git commit -m 'Add some AmazingFeature'`)
4. Push в branch (`git push origin feature/AmazingFeature`)
5. Откройте Pull Request

## 📝 Лицензия

Proprietary - All rights reserved

## 👥 Авторы

Разработано для клубничной фермы "Премиум ягоды"

## 📞 Контакты

- Email: info@premiumagody.ru
- Website: https://premiumagody.ru

