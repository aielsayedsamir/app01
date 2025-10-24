@echo off
chcp 65001 >nul
title نظام إدارة الأصول التقنية مع الدعم الفني

echo ================================================
echo 🚀 نظام إدارة الأصول التقنية مع الدعم الفني
echo ================================================
echo.
echo 📍 العنوان: http://localhost:5000
echo 🔐 المدير: admin / admin123
echo 🔧 فني الدعم: support / support123
echo 👥 مستخدم عادي: user / user123
echo.
echo ⏹️  للإيقاف: اضغط Ctrl+C
echo ================================================
echo.

cd /d "e:\Python\IT_Asset_Management"
python start_simple.py

pause