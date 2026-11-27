# М’АРТ CMS

Локальная CMS поверх восстановленной публичной версии сайта. События управляются через Django Admin, пользователи получают права через стандартные группы Django.

## Быстрый локальный запуск без Docker

На Windows можно запустить `start-local.ps1`. При первом запуске перед этим создайте администратора командами ниже.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py setup_roles
python manage.py createsuperuser
python manage.py runserver
```

Сайт: http://127.0.0.1:8000/  
Админка: http://127.0.0.1:8000/admin/

## Запуск через Docker

1. Скопировать `.env.example` в `.env` и заменить пароли.
2. Выполнить `docker compose up -d --build`.
3. Создать администратора: `docker compose exec web python manage.py createsuperuser`.

Сайт откроется на http://localhost:8000/.

## Права редакторов

Администратор создаёт пользователя в разделе «Пользователи» и добавляет его в группу «Редакторы событий». Редактор видит и изменяет только собственные события. Управление пользователями доступно только администратору.

## Таймер удаления

У события есть поле «Снять с публикации и удалить». После этого времени событие немедленно перестаёт выводиться на сайте. В Docker отдельный процесс раз в минуту удаляет просроченные записи из базы. Без Docker очистку можно запускать Планировщиком заданий Windows:

```powershell
python manage.py purge_expired_events
```

## Перенос на локальный сервер

Docker-конфигурация использует PostgreSQL и хранит изображения в папке `media`. Перед публичным запуском добавьте домен в `DJANGO_ALLOWED_HOSTS`, HTTPS-адрес в `DJANGO_CSRF_TRUSTED_ORIGINS` и поставьте перед приложением Caddy или Nginx с HTTPS.
