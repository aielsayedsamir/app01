#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
أداة إصلاح سريعة لنظام النسخ الاحتياطي
Quick Backup System Fix Tool
"""

import os
import sys
import shutil
from datetime import datetime

# إضافة المجلد الحالي إلى مسار Python
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def fix_backup_system():
    """إصلاح نظام النسخ الاحتياطي"""
    print("🔧 أداة إصلاح نظام النسخ الاحتياطي")
    print("=" * 50)
    print(f"⏰ الوقت: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 50)
    
    fixes_applied = []
    
    # 1. إنشاء مجلد النسخ الاحتياطي
    print("\n1️⃣ فحص مجلد النسخ الاحتياطي...")
    backup_dir = 'backups'
    
    if not os.path.exists(backup_dir):
        os.makedirs(backup_dir)
        print(f"✅ تم إنشاء مجلد النسخ الاحتياطي: {backup_dir}")
        fixes_applied.append("إنشاء مجلد النسخ الاحتياطي")
    else:
        print(f"✅ مجلد النسخ الاحتياطي موجود: {backup_dir}")
    
    # 2. فحص قاعدة البيانات
    print("\n2️⃣ فحص قاعدة البيانات...")
    
    possible_db_paths = [
        'instance/dev_it_assets.db',
        'instance/asset_management.db',
        'instance/it_assets.db',
        'instance/database.db',
        'dev_it_assets.db',
        'it_assets.db',
        'database.db',
        'assets.db'
    ]
    
    db_found = False
    for db_path in possible_db_paths:
        if os.path.exists(db_path):
            print(f"✅ وجدت قاعدة البيانات: {db_path}")
            print(f"📊 حجم قاعدة البيانات: {os.path.getsize(db_path)} بايت")
            db_found = True
            break
    
    if not db_found:
        print("⚠️ لم يتم العثور على قاعدة البيانات")
        print("💡 سيتم إنشاؤها عند تشغيل النظام")
        
        # إنشاء مجلد instance إذا لم يكن موجوداً
        if not os.path.exists('instance'):
            os.makedirs('instance')
            print("✅ تم إنشاء مجلد instance")
            fixes_applied.append("إنشاء مجلد instance")
    
    # 3. فحص ملفات النظام المطلوبة
    print("\n3️⃣ فحص ملفات النظام...")
    
    required_files = [
        'backup_system.py',
        'app.py',
        'models.py',
        'config.py'
    ]
    
    missing_files = []
    for file in required_files:
        if os.path.exists(file):
            print(f"✅ {file}")
        else:
            print(f"❌ {file} - مفقود")
            missing_files.append(file)
    
    if missing_files:
        print(f"\n⚠️ ملفات مفقودة: {', '.join(missing_files)}")
        print("💡 تأكد من وجود جميع ملفات النظام")
    
    # 4. فحص المكتبات المطلوبة
    print("\n4️⃣ فحص المكتبات المطلوبة...")
    
    required_modules = [
        'flask',
        'flask_sqlalchemy',
        'flask_login',
        'sqlite3',
        'datetime',
        'os',
        'shutil',
        'json',
        'zipfile'
    ]
    
    missing_modules = []
    for module in required_modules:
        try:
            __import__(module)
            print(f"✅ {module}")
        except ImportError:
            print(f"❌ {module} - غير مثبت")
            missing_modules.append(module)
    
    if missing_modules:
        print(f"\n⚠️ مكتبات مفقودة: {', '.join(missing_modules)}")
        print("💡 قم بتثبيتها باستخدام: pip install -r requirements.txt")
    
    # 5. إنشاء نسخة احتياطية تجريبية
    print("\n5️⃣ اختبار إنشاء نسخة احتياطية...")
    
    if db_found:
        try:
            from backup_system import BackupManager
            backup_manager = BackupManager()
            
            result = backup_manager.create_backup('copy')
            if result['success']:
                print(f"✅ تم إنشاء نسخة احتياطية تجريبية: {result['filename']}")
                fixes_applied.append("اختبار إنشاء نسخة احتياطية")
            else:
                print(f"❌ فشل في إنشاء النسخة الاحتياطية: {result['message']}")
        except Exception as e:
            print(f"❌ خطأ في اختبار النسخ الاحتياطي: {e}")
    else:
        print("⏭️ تخطي اختبار النسخ الاحتياطي (قاعدة البيانات غير موجودة)")
    
    # 6. فحص صلاحيات الملفات
    print("\n6️⃣ فحص صلاحيات الملفات...")
    
    try:
        # اختبار الكتابة في مجلد النسخ الاحتياطي
        test_file = os.path.join(backup_dir, 'test_write.tmp')
        with open(test_file, 'w') as f:
            f.write('test')
        os.remove(test_file)
        print(f"✅ صلاحيات الكتابة في {backup_dir}")
        
        # اختبار الكتابة في مجلد instance
        if os.path.exists('instance'):
            test_file = os.path.join('instance', 'test_write.tmp')
            with open(test_file, 'w') as f:
                f.write('test')
            os.remove(test_file)
            print("✅ صلاحيات الكتابة في instance")
        
    except Exception as e:
        print(f"❌ مشكلة في صلاحيات الملفات: {e}")
        print("💡 تأكد من صلاحيات الكتابة في مجلدات النظام")
    
    # 7. تنظيف الملفات المؤقتة
    print("\n7️⃣ تنظيف الملفات المؤقتة...")
    
    temp_patterns = [
        '*.pyc',
        '__pycache__',
        '*.tmp',
        'temp_*',
        '.DS_Store'
    ]
    
    cleaned_count = 0
    for pattern in temp_patterns:
        if pattern == '__pycache__':
            for root, dirs, files in os.walk('.'):
                if '__pycache__' in dirs:
                    pycache_path = os.path.join(root, '__pycache__')
                    shutil.rmtree(pycache_path, ignore_errors=True)
                    cleaned_count += 1
        else:
            import glob
            for file in glob.glob(pattern):
                try:
                    os.remove(file)
                    cleaned_count += 1
                except:
                    pass
    
    if cleaned_count > 0:
        print(f"✅ تم تنظيف {cleaned_count} ملف مؤقت")
        fixes_applied.append(f"تنظيف {cleaned_count} ملف مؤقت")
    else:
        print("✅ لا توجد ملفات مؤقتة للتنظيف")
    
    # 8. إنشاء ملف تكوين النسخ الاحتياطي
    print("\n8️⃣ إنشاء ملف تكوين النسخ الاحتياطي...")
    
    config_file = 'backup_config.json'
    if not os.path.exists(config_file):
        config = {
            "backup_dir": "backups",
            "keep_days": 30,
            "keep_count": 10,
            "auto_cleanup": True,
            "default_backup_type": "copy",
            "created_at": datetime.now().isoformat(),
            "version": "1.0"
        }
        
        import json
        with open(config_file, 'w', encoding='utf-8') as f:
            json.dump(config, f, ensure_ascii=False, indent=2)
        
        print(f"✅ تم إنشاء ملف التكوين: {config_file}")
        fixes_applied.append("إنشاء ملف تكوين النسخ الاحتياطي")
    else:
        print(f"✅ ملف التكوين موجود: {config_file}")
    
    # النتيجة النهائية
    print("\n" + "=" * 50)
    print("📋 ملخص الإصلاحات:")
    
    if fixes_applied:
        for i, fix in enumerate(fixes_applied, 1):
            print(f"   {i}. {fix}")
        print(f"\n✅ تم تطبيق {len(fixes_applied)} إصلاح")
    else:
        print("✅ النظام سليم - لا حاجة لإصلاحات")
    
    print("\n🎯 التوصيات:")
    print("   • قم بتشغيل النظام باستخدام: python stable_start.py")
    print("   • اختبر النسخ الاحتياطي باستخدام: python test_backup.py")
    print("   • راجع دليل النسخ الاحتياطي: BACKUP_GUIDE.md")
    
    print("\n" + "=" * 50)
    print("✅ انتهى إصلاح نظام النسخ الاحتياطي!")
    
    return len(fixes_applied)

def main():
    """الدالة الرئيسية"""
    try:
        fixes_count = fix_backup_system()
        
        if fixes_count > 0:
            print(f"\n🔄 تم تطبيق {fixes_count} إصلاح - يُنصح بإعادة تشغيل النظام")
        else:
            print("\n🎉 النظام جاهز للاستخدام!")
            
    except KeyboardInterrupt:
        print("\n⏹️ تم إيقاف الإصلاح بواسطة المستخدم")
    except Exception as e:
        print(f"\n❌ خطأ في عملية الإصلاح: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    main()