@echo off
chcp 65001 >nul
echo ========================================
echo    نظام إدارة الأصول التقنية - الإنتاج
echo    IT Asset Management - Production
echo ========================================
echo.

echo [1/5] فحص Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python غير مثبت! يرجى تثبيت Python 3.8+ أولاً
    pause
    exit /b 1
)
echo ✅ Python متوفر

echo.
echo [2/5] إنشاء البيئة الافتراضية...
if not exist "venv" (
    python -m venv venv
    echo ✅ تم إنشاء البيئة الافتراضية
) else (
    echo ✅ البيئة الافتراضية موجودة
)

echo.
echo [3/5] تفعيل البيئة الافتراضية...
call venv\Scripts\activate.bat

echo.
echo [4/5] تثبيت المتطلبات...
pip install -r requirements.txt

echo.
echo [5/5] تهيئة قاعدة البيانات...
python -c "from app import app, db; app.app_context().push(); db.create_all(); print('✅ تم إنشاء قاعدة البيانات')"

echo.
echo ========================================
echo ✅ تم تحضير النظام بنجاح!
echo.
echo للتشغيل:
echo   - التطوير: python app.py
echo   - الإنتاج: gunicorn --config gunicorn.conf.py wsgi:app
echo.
echo بيانات الدخول الافتراضية:
echo   المدير: admin / admin123
echo   فني الدعم: support / support123
echo ========================================
echo.
pause
