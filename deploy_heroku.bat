@echo off
chcp 65001 >nul
echo ========================================
echo       النشر السريع على Heroku
echo ========================================
echo.

echo [1/8] فحص Heroku CLI...
heroku --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Heroku CLI غير مثبت!
    echo يرجى تثبيته من: https://devcenter.heroku.com/articles/heroku-cli
    pause
    exit /b 1
)
echo ✅ Heroku CLI متوفر

echo.
echo [2/8] تسجيل الدخول إلى Heroku...
heroku auth:whoami >nul 2>&1
if errorlevel 1 (
    echo يرجى تسجيل الدخول...
    heroku login
)
echo ✅ تم تسجيل الدخول

echo.
set /p APP_NAME="[3/8] أدخل اسم التطبيق (أو اتركه فارغاً للاسم التلقائي): "

echo.
echo [4/8] إنشاء تطبيق Heroku...
if "%APP_NAME%"=="" (
    heroku create
) else (
    heroku create %APP_NAME%
)

echo.
echo [5/8] إضافة قاعدة بيانات PostgreSQL...
heroku addons:create heroku-postgresql:mini

echo.
echo [6/8] تهيئة Git repository...
if not exist ".git" (
    git init
    git add .
    git commit -m "Initial deployment to Heroku"
)

echo.
echo [7/8] رفع الكود إلى Heroku...
git push heroku main

echo.
echo [8/8] تهيئة قاعدة البيانات...
heroku run python -c "from app import app, db; app.app_context().push(); db.create_all(); print('Database initialized successfully')"

echo.
echo ========================================
echo ✅ تم النشر بنجاح!
echo.
echo للوصول للتطبيق:
heroku open
echo.
echo لعرض السجلات:
echo heroku logs --tail
echo.
echo بيانات الدخول الافتراضية:
echo   المدير: admin / admin123
echo   فني الدعم: support / support123
echo ========================================
pause
