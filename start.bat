@echo off
chcp 65001 >nul
cd /d "%~dp0"
if not exist .venv ( py -3 -m venv .venv || python -m venv .venv )
call .venv\Scripts\activate.bat
python -m pip install -r requirements.txt || goto :err
python manage.py makemigrations core || goto :err
python manage.py migrate || goto :err
python manage.py seed || goto :err
python manage.py check || goto :err
echo.
echo Сайт:    http://127.0.0.1:8000/
echo Адмінка: http://127.0.0.1:8000/admin/  (створіть адміна: python manage.py createsuperuser)
python manage.py runserver
goto :eof
:err
echo ПОМИЛКА - дивіться повідомлення вище
pause
