@echo off
chcp 65001 >nul
echo ========================================
echo    تشغيل نظام إدارة الأصول - الإنتاج
echo ========================================
echo.

echo تفعيل البيئة الافتراضية...
call venv\Scripts\activate.bat

echo.
echo بدء تشغيل الخادم...
echo ========================================
echo 🚀 النظام يعمل على:
echo    http://localhost:5000
echo    http://127.0.0.1:5000
echo.
echo للإيقاف: اضغط Ctrl+C
echo ========================================
echo.

gunicorn --config gunicorn.conf.py wsgi:app
