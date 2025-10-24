#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
اختبار نظام النسخ الاحتياطي
Backup System Test
"""

import os
import sys
from datetime import datetime

# إضافة المجلد الحالي إلى مسار Python
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from backup_system import BackupManager

def test_backup_system():
    """اختبار نظام النسخ الاحتياطي"""
    print("🧪 اختبار نظام النسخ الاحتياطي")
    print("=" * 50)
    
    # إنشاء مدير النسخ الاحتياطي
    backup_manager = BackupManager()
    
    # 1. فحص قاعدة البيانات
    print("\n1️⃣ فحص قاعدة البيانات:")
    db_info = backup_manager.get_database_info()
    
    if db_info:
        if 'error' in db_info:
            print(f"❌ خطأ: {db_info['error']}")
        else:
            print(f"✅ مسار قاعدة البيانات: {db_info['path']}")
            print(f"📊 حجم قاعدة البيانات: {db_info['size']} بايت")
            print(f"📅 آخر تعديل: {db_info['modified']}")
            print(f"🗂️ عدد الجداول: {db_info['table_count']}")
            print(f"🔍 سلامة البيانات: {'✅ سليمة' if db_info['integrity'] else '❌ تحتاج فحص'}")
    else:
        print("❌ لم يتم العثور على قاعدة البيانات")
        return False
    
    # 2. إنشاء نسخة احتياطية تجريبية
    print("\n2️⃣ إنشاء نسخة احتياطية تجريبية:")
    result = backup_manager.create_backup('copy')
    
    if result['success']:
        print(f"✅ {result['message']}")
        print(f"📁 اسم الملف: {result['filename']}")
        print(f"📊 حجم الملف: {result['size']} بايت")
    else:
        print(f"❌ {result['message']}")
        return False
    
    # 3. قائمة النسخ الاحتياطية
    print("\n3️⃣ قائمة النسخ الاحتياطية:")
    backups = backup_manager.list_backups()
    
    if backups:
        print(f"📋 عدد النسخ الاحتياطية: {len(backups)}")
        for i, backup in enumerate(backups[:3], 1):  # عرض أول 3 نسخ
            print(f"   {i}. {backup['filename']} ({backup['type']}) - {backup['size']} بايت")
    else:
        print("📋 لا توجد نسخ احتياطية")
    
    # 4. إحصائيات النسخ الاحتياطية
    print("\n4️⃣ إحصائيات النسخ الاحتياطية:")
    stats = backup_manager.get_backup_statistics()
    
    if 'error' not in stats:
        print(f"📊 إجمالي النسخ: {stats['total_count']}")
        print(f"💾 الحجم الإجمالي: {stats['total_size']} بايت")
        print(f"📂 أنواع النسخ: {stats['type_counts']}")
        
        if stats['latest_backup']:
            print(f"🕒 آخر نسخة: {stats['latest_backup']['filename']}")
    else:
        print(f"❌ خطأ في الإحصائيات: {stats['error']}")
    
    # 5. اختبار تنظيف النسخ القديمة (محاكاة)
    print("\n5️⃣ اختبار تنظيف النسخ القديمة:")
    clean_result = backup_manager.clean_old_backups(keep_days=365, keep_count=100)  # قيم آمنة للاختبار
    
    if clean_result['success']:
        print(f"✅ تم حذف {clean_result['deleted_count']} نسخة قديمة")
    else:
        print(f"❌ خطأ في التنظيف: {clean_result['message']}")
    
    print("\n" + "=" * 50)
    print("✅ انتهى اختبار نظام النسخ الاحتياطي بنجاح!")
    return True

def test_backup_routes():
    """اختبار routes النسخ الاحتياطي"""
    print("\n🌐 اختبار routes النسخ الاحتياطي")
    print("=" * 50)
    
    try:
        from app import app
        
        with app.test_client() as client:
            # محاولة الوصول لصفحة النسخ الاحتياطي (بدون تسجيل دخول)
            response = client.get('/admin/backup')
            print(f"📄 صفحة النسخ الاحتياطي: {response.status_code}")
            
            # اختبار API معلومات النسخ الاحتياطي
            response = client.get('/admin/backup/info')
            print(f"🔗 API معلومات النسخ: {response.status_code}")
            
        print("✅ اختبار routes مكتمل")
        
    except Exception as e:
        print(f"❌ خطأ في اختبار routes: {e}")

def main():
    """الدالة الرئيسية"""
    print("🚀 بدء اختبار نظام النسخ الاحتياطي المحسن")
    print(f"⏰ الوقت: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # اختبار النظام الأساسي
    if test_backup_system():
        # اختبار routes
        test_backup_routes()
        
        print("\n🎉 جميع الاختبارات مكتملة!")
        print("\n📋 التوصيات:")
        print("   • تأكد من وجود مجلد 'backups' في مجلد النظام")
        print("   • قم بإنشاء نسخة احتياطية دورية")
        print("   • احتفظ بنسخ احتياطية في مكان آمن خارجي")
        print("   • اختبر عملية الاستعادة بشكل دوري")
    else:
        print("\n❌ فشل في اختبار النظام الأساسي")

if __name__ == '__main__':
    main()