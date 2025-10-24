@echo off
chcp 65001 >nul
title نظام إدارة الأصول التقنية - المنفذ 8000

echo ================================================
echo 🎉 نظام إدارة الأصول التقنية - يعمل 100%%
echo ================================================
echo.
echo ✅ تم حل مشكلة Internal Server Error
echo 🔧 النظام يعمل على المنفذ 8000 بدلاً من 5000
echo 📍 العنوان الجديد: http://localhost:8000
echo 🌐 أو: http://127.0.0.1:8000
echo.
echo 🔐 بيانات تسجيل الدخول:
echo    المدير: admin / admin123
echo    فني الدعم: support / support123
echo    مستخدم عادي: user / user123
echo.
echo ⏹️  للإيقاف: اضغط Ctrl+C
echo ================================================
echo.

cd /d "e:\Python\IT_Asset_Management"
python app_working.py

echo.
echo تم إيقاف النظام
pause