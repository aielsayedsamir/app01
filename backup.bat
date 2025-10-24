@echo off
chcp 65001 >nul
echo ========================================
echo         النسخ الاحتياطي للنظام
echo ========================================
echo.

if not exist "backups" mkdir backups

set timestamp=%date:~-4,4%%date:~-10,2%%date:~-7,2%_%time:~0,2%%time:~3,2%%time:~6,2%
set timestamp=%timestamp: =0%

echo [1/3] نسخ قاعدة البيانات...
copy asset_management.db backups\db_backup_%timestamp%.db
echo ✅ تم نسخ قاعدة البيانات

echo.
echo [2/3] نسخ الملفات المرفوعة...
if exist "static\uploads" (
    xcopy "static\uploads" "backups\uploads_%timestamp%\" /E /I /Q
    echo ✅ تم نسخ الملفات المرفوعة
) else (
    echo ⚠️ لا توجد ملفات مرفوعة للنسخ
)

echo.
echo [3/3] نسخ تذاكر الدعم...
if exist "tickets" (
    xcopy "tickets" "backups\tickets_%timestamp%\" /E /I /Q
    echo ✅ تم نسخ تذاكر الدعم
) else (
    echo ⚠️ لا توجد تذاكر للنسخ
)

echo.
echo ========================================
echo ✅ تم إنشاء النسخة الاحتياطية بنجاح!
echo المجلد: backups\*_%timestamp%
echo ========================================
pause
