# Консенсус ТМ — Django-сайт

Запуск: двічі клацніть `start.bat` (створює venv, ставить Django і Pillow, міграції, наповнення бази, `check`, `runserver`).
Адмін-користувач: `python manage.py createsuperuser` (у активованому `.venv`).

- `python manage.py seed` — повторне (безпечне) наповнення: ЖК, партнери, відділи, виробництво, каталог, CompanyInfo.
- `python manage.py import_photos <slug> <папка>` — додати фото до об'єкта.
- Заявки: Адмінка → Заявки.
- `cleanup.bat` — прибирає невикористані файли в Кошик (можна відновити).
