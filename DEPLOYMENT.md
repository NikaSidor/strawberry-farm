# 🚀 Руководство по развертыванию

## Развертывание в продакшн

### 1. Подготовка сервера (Ubuntu 22.04)

```bash
# Обновление системы
sudo apt update && sudo apt upgrade -y

# Установка зависимостей
sudo apt install python3.10 python3-pip python3-venv postgresql postgresql-contrib redis-server nginx supervisor -y

# Установка Node.js
curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
sudo apt install -y nodejs
```

### 2. Настройка PostgreSQL

```bash
sudo -u postgres psql

CREATE DATABASE strawberry_farm;
CREATE USER strawberry_user WITH PASSWORD 'strong_password';
GRANT ALL PRIVILEGES ON DATABASE strawberry_farm TO strawberry_user;
\q
```

### 3. Клонирование и настройка проекта

```bash
# Создать пользователя
sudo useradd -m -s /bin/bash strawberry
sudo su - strawberry

# Клонировать проект
git clone https://github.com/your-repo/strawberry_farm.git
cd strawberry_farm

# Создать виртуальное окружение
python3 -m venv venv
source venv/bin/activate

# Установить зависимости
pip install -r requirements.txt
pip install gunicorn

# Настроить .env
nano .env
# Установить DEBUG=False и заполнить все параметры
```

### 4. Сборка frontend

```bash
cd frontend
npm install
npm run build
cd ..
```

### 5. Django setup

```bash
source venv/bin/activate
python manage.py collectstatic --noinput
python manage.py migrate
python manage.py createsuperuser
```

### 6. Настройка Gunicorn

Создать `/etc/supervisor/conf.d/strawberry-gunicorn.conf`:

```ini
[program:strawberry-gunicorn]
command=/home/strawberry/strawberry_farm/venv/bin/gunicorn config.wsgi:application --bind 127.0.0.1:8000 --workers 4
directory=/home/strawberry/strawberry_farm
user=strawberry
autostart=true
autorestart=true
redirect_stderr=true
stdout_logfile=/var/log/strawberry/gunicorn.log
```

### 7. Настройка Celery

Создать `/etc/supervisor/conf.d/strawberry-celery.conf`:

```ini
[program:strawberry-celery-worker]
command=/home/strawberry/strawberry_farm/venv/bin/celery -A config worker -l info
directory=/home/strawberry/strawberry_farm
user=strawberry
autostart=true
autorestart=true
redirect_stderr=true
stdout_logfile=/var/log/strawberry/celery-worker.log

[program:strawberry-celery-beat]
command=/home/strawberry/strawberry_farm/venv/bin/celery -A config beat -l info
directory=/home/strawberry/strawberry_farm
user=strawberry
autostart=true
autorestart=true
redirect_stderr=true
stdout_logfile=/var/log/strawberry/celery-beat.log
```

### 8. Настройка Nginx

Создать `/etc/nginx/sites-available/strawberry`:

```nginx
server {
    listen 80;
    server_name premiumagody.ru www.premiumagody.ru;

    client_max_body_size 100M;

    # Frontend
    location / {
        root /home/strawberry/strawberry_farm/static/frontend;
        try_files $uri $uri/ /index.html;
    }

    # API
    location /api/ {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    # Admin
    location /admin/ {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    # Media files
    location /media/ {
        alias /home/strawberry/strawberry_farm/media/;
    }

    # Static files (Django admin, etc)
    location /static/ {
        alias /home/strawberry/strawberry_farm/staticfiles/;
    }
}
```

Активировать сайт:

```bash
sudo ln -s /etc/nginx/sites-available/strawberry /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

### 9. SSL с Let's Encrypt

```bash
sudo apt install certbot python3-certbot-nginx -y
sudo certbot --nginx -d premiumagody.ru -d www.premiumagody.ru
```

### 10. Запуск сервисов

```bash
# Создать директорию для логов
sudo mkdir -p /var/log/strawberry
sudo chown strawberry:strawberry /var/log/strawberry

# Обновить supervisor
sudo supervisorctl reread
sudo supervisorctl update
sudo supervisorctl start all

# Проверить статус
sudo supervisorctl status
```

## Обновление приложения

```bash
# Перейти в директорию
cd /home/strawberry/strawberry_farm

# Получить последние изменения
git pull

# Активировать venv
source venv/bin/activate

# Обновить зависимости
pip install -r requirements.txt

# Применить миграции
python manage.py migrate

# Собрать статику
python manage.py collectstatic --noinput

# Собрать frontend
cd frontend
npm install
npm run build
cd ..

# Перезапустить сервисы
sudo supervisorctl restart all
```

## Бэкапы

### База данных

```bash
# Создать бэкап
pg_dump -U strawberry_user strawberry_farm > backup_$(date +%Y%m%d_%H%M%S).sql

# Восстановить
psql -U strawberry_user strawberry_farm < backup_file.sql
```

### Медиа файлы

```bash
# Бэкап
tar -czf media_backup_$(date +%Y%m%d_%H%M%S).tar.gz media/

# Восстановление
tar -xzf media_backup_file.tar.gz
```

## Мониторинг

### Логи

```bash
# Gunicorn
tail -f /var/log/strawberry/gunicorn.log

# Celery
tail -f /var/log/strawberry/celery-worker.log
tail -f /var/log/strawberry/celery-beat.log

# Nginx
tail -f /var/log/nginx/access.log
tail -f /var/log/nginx/error.log
```

### Проверка здоровья сервисов

```bash
# Supervisor статус
sudo supervisorctl status

# PostgreSQL
sudo systemctl status postgresql

# Redis
sudo systemctl status redis-server

# Nginx
sudo systemctl status nginx
```

## Автоматические бэкапы

Создать cron задачу:

```bash
crontab -e

# Добавить строку для ежедневного бэкапа в 3:00
0 3 * * * /home/strawberry/strawberry_farm/scripts/backup.sh
```

Создать `/home/strawberry/strawberry_farm/scripts/backup.sh`:

```bash
#!/bin/bash
BACKUP_DIR="/home/strawberry/backups"
DATE=$(date +%Y%m%d_%H%M%S)

# Database backup
pg_dump -U strawberry_user strawberry_farm > $BACKUP_DIR/db_$DATE.sql

# Media backup
tar -czf $BACKUP_DIR/media_$DATE.tar.gz /home/strawberry/strawberry_farm/media/

# Keep only last 7 days
find $BACKUP_DIR -name "db_*.sql" -mtime +7 -delete
find $BACKUP_DIR -name "media_*.tar.gz" -mtime +7 -delete
```

## Масштабирование

Для увеличения производительности:

1. **Увеличить количество Gunicorn workers**: `--workers 8`
2. **Добавить Celery workers**: создать несколько процессов в supervisor
3. **Использовать CDN** для статики и медиа
4. **Настроить Redis кэширование** для часто запрашиваемых данных
5. **PostgreSQL оптимизация**: индексы, connection pooling (pgbouncer)
6. **Load balancer**: Nginx с upstream для нескольких серверов приложения

