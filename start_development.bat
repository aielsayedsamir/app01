@echo off
chcp 65001 >nul
echo ========================================
echo    تشغيل نظام إدارة الأصول - التطوير
echo ========================================
echo.

echo تفعيل البيئة الافتراضية...
call venv\Scripts\activate.bat

echo.
echo بدء تشغيل الخادم...
echo ========================================
echo 🚀 النظام يعمل على:
echo    http://localhost:8000
echo    http://127.0.0.1:8000
echo.
echo للإيقاف: اضغط Ctrl+C
echo ========================================
echo.

python app.py
