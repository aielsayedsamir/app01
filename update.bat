@echo off
chcp 65001 >nul
echo ========================================
echo       تحديث نظام إدارة الأصول التقنية
echo ========================================
echo.

echo [1/4] تفعيل البيئة الافتراضية...
call venv\Scripts\activate.bat

echo.
echo [2/4] تحديث المتطلبات...
pip install --upgrade -r requirements.txt

echo.
echo [3/4] نسخ احتياطي لقاعدة البيانات...
set timestamp=%date:~-4,4%%date:~-10,2%%date:~-7,2%_%time:~0,2%%time:~3,2%%time:~6,2%
set timestamp=%timestamp: =0%
copy asset_management.db backups\db_backup_%timestamp%.db

echo.
echo [4/4] تطبيق تحديثات قاعدة البيانات...
python -c "from app import app, db; app.app_context().push(); db.create_all(); print('✅ تم تحديث قاعدة البيانات')"

echo.
echo ========================================
echo ✅ تم تحديث النظام بنجاح!
echo ========================================
pause
