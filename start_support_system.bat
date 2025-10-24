@echo off
chcp 65001 >nul
title نظام إدارة الأصول التقنية مع الدعم الفني

echo ================================================
echo 🚀 نظام إدارة الأصول التقنية مع الدعم الفني
echo    IT Asset Management System with Support
echo ================================================
echo.

REM التحقق من وجود Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python غير مثبت أو غير موجود في PATH
    echo 💡 يرجى تثبيت Python 3.7 أو أحدث
    pause
    exit /b 1
)

echo ✅ تم العثور على Python

REM التحقق من وجود pip
pip --version >nul 2>&1
if errorlevel 1 (
    echo ❌ pip غير متاح
    pause
    exit /b 1
)

echo ✅ تم العثور على pip

REM التحقق من وجود المتطلبات الأساسية
if not exist "requirements.txt" (
    echo ❌ ملف requirements.txt غير موجود
    pause
    exit /b 1
)

echo 📦 تثبيت المتطلبات الأساسية...
pip install -r requirements.txt --quiet

REM التحقق من وجود متطلبات الدعم الفني
if exist "support_requirements.txt" (
    echo 📦 تثبيت متطلبات الدعم الفني...
    pip install -r support_requirements.txt --quiet
) else (
    echo ⚠️  ملف support_requirements.txt غير موجود
)

REM التحقق من إعداد نظام الدعم الفني
if not exist "support_routes.py" (
    echo 🔧 إعداد نظام الدعم الفني...
    python setup_support.py
    if errorlevel 1 (
        echo ❌ فشل في إعداد نظام الدعم الفني
        pause
        exit /b 1
    )
) else (
    echo ✅ نظام الدعم الفني معد مسبقاً
)

echo.
echo 🎯 بدء تشغيل النظام...
echo 🌐 سيتم فتح النظام على: http://localhost:5000
echo 🔐 بيانات تسجيل الدخول الافتراضية:
echo    👤 المدير: admin / admin123
echo    🔧 فني الدعم: support / support123
echo    👥 مستخدم عادي: user / user123
echo.
echo ⏹️  للإيقاف: اضغط Ctrl+C
echo ================================================
echo.

REM تشغيل النظام
python run_with_support.py

echo.
echo 👋 تم إيقاف النظام
pause