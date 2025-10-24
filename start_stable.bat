@echo off
chcp 65001 >nul
title نظام إدارة الأصول التقنية - تشغيل مستقر

echo.
echo ================================================================
echo                   نظام إدارة الأصول التقنية
echo                IT Asset Management System
echo                      التشغيل المستقر
echo ================================================================
echo.

REM إيقاف جميع عمليات Python المتعلقة بالنظام
echo 🛑 إيقاف العمليات السابقة...
taskkill /F /IM python.exe /FI "WINDOWTITLE eq *app.py*" >nul 2>&1
taskkill /F /IM python.exe /FI "WINDOWTITLE eq *start_system.py*" >nul 2>&1
taskkill /F /IM python.exe /FI "WINDOWTITLE eq *stable_start.py*" >nul 2>&1

REM انتظار قصير
timeout /t 2 /nobreak >nul

REM التحقق من وجود Python
echo 🔍 التحقق من Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ خطأ: Python غير مثبت على النظام
    echo يرجى تثبيت Python من: https://python.org
    pause
    exit /b 1
)

REM التحقق من المكتبات المطلوبة
echo 🔍 التحقق من المكتبات...
python -c "import flask, flask_sqlalchemy, flask_login" >nul 2>&1
if errorlevel 1 (
    echo ⚠️ تثبيت المكتبات المطلوبة...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo ❌ فشل في تثبيت المكتبات
        pause
        exit /b 1
    )
)

echo ✅ جميع المتطلبات جاهزة
echo.
echo 🚀 بدء التشغيل المستقر...
echo 📍 الرابط: http://127.0.0.1:5000
echo 👤 المستخدم: admin
echo 🔑 كلمة المرور: admin123
echo.
echo 🔧 للإيقاف: اضغط Ctrl+C في نافذة Python
echo ================================================================
echo.

REM تشغيل النظام المستقر
python stable_start.py

echo.
echo ================================================================
echo ⏹️ تم إيقاف النظام
echo ================================================================
pause