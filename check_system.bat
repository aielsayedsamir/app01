@echo off
chcp 65001 >nul
echo ========================================
echo         فحص حالة النظام
echo ========================================
echo.

echo [1/6] فحص Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python غير مثبت
) else (
    python --version
    echo ✅ Python متوفر
)

echo.
echo [2/6] فحص البيئة الافتراضية...
if exist "venv" (
    echo ✅ البيئة الافتراضية موجودة
) else (
    echo ❌ البيئة الافتراضية غير موجودة
)

echo.
echo [3/6] فحص المتطلبات...
if exist "requirements.txt" (
    echo ✅ ملف المتطلبات موجود
) else (
    echo ❌ ملف المتطلبات مفقود
)

echo.
echo [4/6] فحص قاعدة البيانات...
if exist "asset_management.db" (
    echo ✅ قاعدة البيانات موجودة
) else (
    echo ⚠️ قاعدة البيانات غير موجودة - شغّل setup.bat
)

echo.
echo [5/6] فحص المجلدات المطلوبة...
if exist "static\uploads" (
    echo ✅ مجلد الرفع موجود
) else (
    echo ⚠️ مجلد الرفع مفقود
    mkdir "static\uploads"
    echo ✅ تم إنشاء مجلد الرفع
)

if exist "logs" (
    echo ✅ مجلد السجلات موجود
) else (
    echo ⚠️ مجلد السجلات مفقود
    mkdir "logs"
    echo ✅ تم إنشاء مجلد السجلات
)

if exist "tickets" (
    echo ✅ مجلد التذاكر موجود
) else (
    echo ⚠️ مجلد التذاكر مفقود
    mkdir "tickets"
    echo ✅ تم إنشاء مجلد التذاكر
)

echo.
echo [6/6] فحص المنافذ...
netstat -an | find ":5000" >nul
if errorlevel 1 (
    echo ✅ المنفذ 5000 متاح
) else (
    echo ⚠️ المنفذ 5000 مستخدم
)

netstat -an | find ":8000" >nul
if errorlevel 1 (
    echo ✅ المنفذ 8000 متاح
) else (
    echo ⚠️ المنفذ 8000 مستخدم
)

echo.
echo ========================================
echo ✅ انتهى فحص النظام
echo ========================================
pause
