# Документация по развёртыванию приложения

## Обзор

Данная документация содержит информацию о развертывании веб-приложения с бэкендом на Django и фронтендом на Vue.js на сервере.

## Начальная настройка сервера

1. Обновление списка пакетов и установка необходимых зависимостей:
   ```bash
   sudo apt update
   sudo apt install python3-venv python3-dev libpq-dev postgresql postgresql-contrib nginx curl

2. Создание каталогов для проекта:
   ```bash
   sudo mkdir -p /var/www/{api,web}

3. Настройка окружения Python:
   ```bash
   sudo mkdir -p /var/www/environments
   sudo python3 -m venv /var/www/environments/my_env

4. Активация виртуального окружения и установка зависимостей:
   ```bash
   source /var/www/environments/my_env/bin/activate
   pip install django gunicorn psycopg2-binary djangorestframework django-cors-headers requests Pillow djoser djangorestframework-simplejwt


## Настройка базы данных PostgreSQL

- Выполните следующие команды для создания базы данных и пользователя:
  ```bash
  sudo -u postgres psql

- Затем в интерактивном режиме PostgreSQL создайте базу данных и пользователя (замените yourdbname, youruser, и yourpassword на вашу информацию):
  ```bash
  CREATE DATABASE yourdbname;
  CREATE USER youruser WITH PASSWORD 'yourpassword';
  ALTER ROLE youruser SET client_encoding TO 'utf8';
  ALTER ROLE youruser SET default_transaction_isolation TO 'read committed';
  ALTER ROLE youruser SET timezone TO 'UTC';
  GRANT ALL PRIVILEGES ON DATABASE yourdbname TO youruser;
  \q


## Развертывание Django приложения

1. Задайте права на каталоги:
   ```bash
   sudo chown -R ubuntu:ubuntu /var/www/{api,environments}

2. Запуск миграций и создание суперпользователя:
   ```bash
   cd /var/www/api
   ./manage.py migrate
   ./manage.py createsuperuser

3. Настройка и запуск Gunicorn для взаимодействия с Django:
   ```bash
   gunicorn --bind 0.0.0.0:8000 djangular_trivia_api.wsgi

4. Настройка сервиса gunicorn для запуска приложения:
   ```bash
   sudo nano /etc/systemd/system/gunicorn.socket
      [Unit]
      Description=gunicorn socket

      [Socket]
      ListenStream=/run/gunicorn.sock

      [Install]
      WantedBy=sockets.target

   sudo nano /etc/systemd/system/gunicorn.service
      [Unit]
      Description=gunicorn daemon
      Requires=gunicorn.socket
      After=network.target
      
      [Service]
      User=ubuntu
      Group=www-data
      WorkingDirectory=/var/www/api
      ExecStart=/var/www/environments/my_env/bin/gunicorn \
                --access-logfile - \
                --workers 3 \
                --bind unix:/run/gunicorn.sock \
                djangular_trivia_api.wsgi:application
      
      [Install]
      WantedBy=multi-user.target

   sudo systemctl start gunicorn.socket
   sudo systemctl enable gunicorn.socket

5. Проверка статуса gunicorn:
   ```bash
   sudo systemctl status gunicorn.socket
   sudo systemctl status gunicorn.service


## Настройка Nginx

1. Удаление правила для порта 8000 и добавление правила для Nginx:
   ```bash
   sudo ufw delete allow 8000
   sudo ufw allow 'Nginx Full'

2. Настройка файла конфигурации Nginx для вашего приложения (замените global-bridge на название вашего конфигурационного файла):
   ```bash
   sudo nano /etc/nginx/sites-available/global-bridge
        server {
            listen 8000;
            server_name 77.243.80.161;
            client_max_body_size 20M;
        
            location = /favicon.ico { access_log off; log_not_found off; }
        
            location /static/ {
                root /var/www/api;
            }
        
            location / {
                include proxy_params;
                proxy_pass http://unix:/run/gunicorn.sock;
            }
        }


   sudo ln -s /etc/nginx/sites-available/global-bridge /etc/nginx/sites-enabled

3. После всех настроек, необходимо убедиться, что конфигурация Nginx корректна:
   ```bash
   sudo nginx -t

4. Если вы получили сообщение об успешной проверке конфигурации, как показано ниже:
   ```bash
   nginx: configuration file /etc/nginx/nginx.conf test is successful

5. Тогда можно безопасно перезагрузить сервис Nginx:
   ```bash
   sudo systemctl reload nginx


## Начальная настройка базы данных

Для начальной настройки вашей базы данных, выполните следующие SQL-запросы для создания начальных данных:

    ```sql
    INSERT INTO trivia_priority (id, name, description) VALUES (1, 'Низкий', 'Н');
    INSERT INTO trivia_priority (id, name, description) VALUES (2, 'Средний', 'С');
    INSERT INTO trivia_priority (id, name, description) VALUES (3, 'Высокий', 'В');
    INSERT INTO trivia_priority (id, name, description) VALUES (4, 'Горячая заявка 🔥', '🔥');
    
    INSERT INTO trivia_category (id, name) VALUES (1, 'Городская');
    INSERT INTO trivia_category (id, name) VALUES (2, 'Межгород');
    INSERT INTO trivia_category (id, name) VALUES (3, 'Международные');
    
    INSERT INTO trivia_offerstatus (id, name, style) VALUES (1, 'Заявка отменена (комментарий от менеджера)', 'basic');
    INSERT INTO trivia_offerstatus (id, name, style) VALUES (2, 'Добавлена цена, но не загружены документы', 'danger');
    INSERT INTO trivia_offerstatus (id, name, style) VALUES (3, 'Добавлена цена, загружены документы диспетчером', 'warning');
    INSERT INTO trivia_offerstatus (id, name, style) VALUES (4, 'Добавлена цена, загружены документы и подтверждены руководителем', 'success');
    INSERT INTO trivia_offerstatus (id, name, style) VALUES (5, 'Поставленные машины', 'success-bg');


## Развертывание Vue.js приложения

После того как вы собрали ваше приложение с помощью `npm run build`, файлы для продакшена будут находиться в папке `dist`. Вам необходимо загрузить эти файлы на ваш сервер. Вот инструкции по развертыванию:

1. Подключитесь к вашему серверу через FTP или любой другой сервис, который вы используете для передачи файлов.
2. Загрузите содержимое папки `dist` в директорию `/var/www/web` на вашем сервере.

3. Убедитесь, что у вас есть права на запись в директорию и что владелец директории правильный:
   ```bash
   sudo chmod u+w /var/www/web
   sudo chown ubuntu:ubuntu /var/www/web/

4. Отредактируйте конфигурационный файл Nginx для вашего сайта:
   ```bash
   sudo nano /etc/nginx/sites-available/global-bridge-web
        server {
            listen 80;
            server_name gb.globalbridge.kz 77.243.80.161;
        
            location = /favicon.ico { access_log off; log_not_found off; }
        
            location /static/ {
                root /var/www/web;
            }
        
            location / {
                root /var/www/web;
                try_files $uri $uri/ /index.html;
            }
        }

5. Создайте символическую ссылку, чтобы активировать конфигурацию:
   ```bash
   sudo ln -s /etc/nginx/sites-available/global-bridge-web /etc/nginx/sites-enabled/


6. После всех настроек, необходимо убедиться, что конфигурация Nginx корректна:
   ```bash
   sudo nginx -t

7. Если вы получили сообщение об успешной проверке конфигурации, как показано ниже:
   ```bash
   nginx: configuration file /etc/nginx/nginx.conf test is successful

8. Тогда можно безопасно перезагрузить сервис Nginx:
   ```bash
   sudo systemctl reload nginx


## Дополнительная информация и руководства

Для более детальной информации о настройке Django с Postgres, Nginx и Gunicorn на Ubuntu 22.04, вы можете обратиться к следующему руководству на DigitalOcean:

[Настройка Django с Postgres, Nginx и Gunicorn на Ubuntu 22.04](https://www.digitalocean.com/community/tutorials/how-to-set-up-django-with-postgres-nginx-and-gunicorn-on-ubuntu-22-04)
