@echo off
chcp 65001 >nul
title إصلاح سريع - نظام إدارة الأصول التقنية

echo.
echo ================================================================
echo                      إصلاح سريع
echo                 Quick Fix Tool
echo ================================================================
echo.

echo 🔧 إيقاف جميع عمليات Python...
taskkill /F /IM python.exe >nul 2>&1
taskkill /F /IM pythonw.exe >nul 2>&1
echo ✅ تم إيقاف العمليات

echo.
echo 🧹 تنظيف الملفات المؤقتة...
if exist __pycache__ rmdir /s /q __pycache__ >nul 2>&1
if exist *.pyc del /q *.pyc >nul 2>&1
if exist crash_*.json del /q crash_*.json >nul 2>&1
if exist *.log del /q *.log >nul 2>&1
echo ✅ تم تنظيف الملفات المؤقتة

echo.
echo 🗄️ فحص قاعدة البيانات...
if exist instance\dev_it_assets.db (
    echo ✅ قاعدة البيانات موجودة
) else (
    echo ⚠️ قاعدة البيانات غير موجودة - سيتم إنشاؤها
)

echo.
echo 📦 فحص المكتبات...
python -c "import flask, flask_sqlalchemy, flask_login" >nul 2>&1
if errorlevel 1 (
    echo ⚠️ تثبيت المكتبات المطلوبة...
    pip install -r requirements.txt
    echo ✅ تم تثبيت المكتبات
) else (
    echo ✅ جميع المكتبات مثبتة
)

echo.
echo 🚀 بدء التشغيل المستقر...
echo ================================================================
echo.

python stable_start.py

echo.
echo ================================================================
echo ✅ تم الانتهاء من الإصلاح السريع
echo ================================================================
pause