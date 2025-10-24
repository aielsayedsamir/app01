@echo off
chcp 65001 >nul
title مدير النسخ الاحتياطي - نظام إدارة الأصول التقنية

echo.
echo ================================================================
echo                    مدير النسخ الاحتياطي
echo                  Backup Manager Tool
echo                نظام إدارة الأصول التقنية
echo ================================================================
echo.

:MENU
echo 🔧 اختر العملية المطلوبة:
echo.
echo 1. إصلاح نظام النسخ الاحتياطي
echo 2. اختبار نظام النسخ الاحتياطي
echo 3. إنشاء نسخة احتياطية سريعة
echo 4. عرض النسخ الاحتياطية الموجودة
echo 5. تنظيف النسخ القديمة
echo 6. تشغيل النظام مع النسخ الاحتياطي
echo 7. عرض دليل الاستخدام
echo 8. خروج
echo.
set /p choice="أدخل رقم الخيار (1-8): "

if "%choice%"=="1" goto FIX_BACKUP
if "%choice%"=="2" goto TEST_BACKUP
if "%choice%"=="3" goto CREATE_BACKUP
if "%choice%"=="4" goto LIST_BACKUPS
if "%choice%"=="5" goto CLEAN_BACKUPS
if "%choice%"=="6" goto START_SYSTEM
if "%choice%"=="7" goto SHOW_GUIDE
if "%choice%"=="8" goto EXIT
goto INVALID_CHOICE

:FIX_BACKUP
echo.
echo 🔧 إصلاح نظام النسخ الاحتياطي...
echo ================================================================
python fix_backup.py
echo.
echo ================================================================
pause
goto MENU

:TEST_BACKUP
echo.
echo 🧪 اختبار نظام النسخ الاحتياطي...
echo ================================================================
python test_backup.py
echo.
echo ================================================================
pause
goto MENU

:CREATE_BACKUP
echo.
echo 💾 إنشاء نسخة احتياطية سريعة...
echo ================================================================
python -c "
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from backup_system import BackupManager
from datetime import datetime

print('🚀 بدء إنشاء النسخة الاحتياطية...')
backup_manager = BackupManager()

# فحص قاعدة البيانات
db_info = backup_manager.get_database_info()
if db_info and 'error' not in db_info:
    print(f'✅ قاعدة البيانات: {db_info[\"path\"]}')
    print(f'📊 الحجم: {db_info[\"size\"]} بايت')
    
    # إنشاء النسخة الاحتياطية
    result = backup_manager.create_backup('copy')
    if result['success']:
        print(f'✅ {result[\"message\"]}')
        print(f'📁 الملف: {result[\"filename\"]}')
        print(f'💾 الحجم: {result[\"size\"]} بايت')
    else:
        print(f'❌ {result[\"message\"]}')
else:
    print('❌ لم يتم العثور على قاعدة البيانات')
"
echo.
echo ================================================================
pause
goto MENU

:LIST_BACKUPS
echo.
echo 📋 النسخ الاحتياطية الموجودة...
echo ================================================================
python -c "
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from backup_system import BackupManager, format_file_size, get_backup_type_name

backup_manager = BackupManager()
backups = backup_manager.list_backups()

if backups:
    print(f'📊 عدد النسخ الاحتياطية: {len(backups)}')
    print('=' * 80)
    print(f'{'اسم الملف':<35} {'النوع':<15} {'الحجم':<15} {'التاريخ':<15}')
    print('=' * 80)
    
    for backup in backups:
        filename = backup['filename'][:32] + '...' if len(backup['filename']) > 35 else backup['filename']
        backup_type = get_backup_type_name(backup['type'])
        size = format_file_size(backup['size'])
        date = backup['created_at'].strftime('%Y-%m-%d')
        print(f'{filename:<35} {backup_type:<15} {size:<15} {date:<15}')
else:
    print('📋 لا توجد نسخ احتياطية')
    print('💡 قم بإنشاء نسخة احتياطية جديدة')
"
echo.
echo ================================================================
pause
goto MENU

:CLEAN_BACKUPS
echo.
echo 🧹 تنظيف النسخ الاحتياطية القديمة...
echo ================================================================
echo ⚠️ تحذير: سيتم حذف النسخ الأقدم من 30 يوم مع الاحتفاظ بأحدث 10 نسخ
set /p confirm="هل تريد المتابعة؟ (y/n): "
if /i not "%confirm%"=="y" goto MENU

python -c "
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from backup_system import BackupManager

backup_manager = BackupManager()
result = backup_manager.clean_old_backups(keep_days=30, keep_count=10)

if result['success']:
    print(f'✅ تم حذف {result[\"deleted_count\"]} نسخة احتياطية قديمة')
else:
    print(f'❌ خطأ في التنظيف: {result[\"message\"]}')
"
echo.
echo ================================================================
pause
goto MENU

:START_SYSTEM
echo.
echo 🚀 تشغيل النظام مع النسخ الاحتياطي...
echo ================================================================
echo 💡 سيتم تشغيل النظام مع إمكانية الوصول للنسخ الاحتياطي
echo 🌐 الرابط: http://127.0.0.1:5000/admin/backup
echo.
python stable_start.py
goto MENU

:SHOW_GUIDE
echo.
echo 📖 دليل استخدام النسخ الاحتياطي...
echo ================================================================
if exist BACKUP_GUIDE.md (
    type BACKUP_GUIDE.md | more
) else (
    echo ❌ ملف الدليل غير موجود: BACKUP_GUIDE.md
    echo 💡 قم بتشغيل إصلاح النظام لإنشاء الدليل
)
echo.
echo ================================================================
pause
goto MENU

:INVALID_CHOICE
echo.
echo ❌ خيار غير صحيح! يرجى اختيار رقم من 1 إلى 8
echo.
pause
goto MENU

:EXIT
echo.
echo 👋 شكراً لاستخدام مدير النسخ الاحتياطي
echo ================================================================
pause
exit /b 0