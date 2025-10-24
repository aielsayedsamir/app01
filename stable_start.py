#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
تشغيل مستقر لنظام إدارة الأصول التقنية
Stable IT Asset Management System Launcher
"""

import os
import sys
import time
import signal
import atexit
from datetime import datetime
from werkzeug.security import generate_password_hash

# إضافة المجلد الحالي إلى مسار Python
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# متغير عام لتتبع حالة التطبيق
app_instance = None

def cleanup_on_exit():
    """تنظيف عند الخروج"""
    print("\n🧹 تنظيف الموارد...")
    if app_instance:
        try:
            # إغلاق اتصالات قاعدة البيانات
            from models import db
            db.session.close()
            print("✅ تم إغلاق اتصالات قاعدة البيانات")
        except:
            pass

def signal_handler(signum, frame):
    """معالج الإشارات للإيقاف الآمن"""
    print(f"\n⏹️ تم استلام إشارة الإيقاف ({signum})")
    cleanup_on_exit()
    sys.exit(0)

def check_single_instance():
    """التأكد من عدم وجود نسخة أخرى تعمل"""
    import psutil
    
    current_pid = os.getpid()
    current_script = os.path.basename(__file__)
    
    running_instances = []
    for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
        try:
            if proc.info['pid'] == current_pid:
                continue
                
            cmdline = ' '.join(proc.info['cmdline']) if proc.info['cmdline'] else ''
            if (current_script in cmdline or 'app.py' in cmdline or 'start_system.py' in cmdline) and 'python' in proc.info['name'].lower():
                running_instances.append(proc.info['pid'])
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    
    if running_instances:
        print(f"⚠️ وجدت {len(running_instances)} نسخة أخرى تعمل")
        print("🛑 إيقاف النسخ الأخرى...")
        
        for pid in running_instances:
            try:
                psutil.Process(pid).terminate()
                print(f"   ✅ تم إيقاف PID {pid}")
            except:
                try:
                    psutil.Process(pid).kill()
                    print(f"   🔥 تم إجبار إيقاف PID {pid}")
                except:
                    print(f"   ❌ لا يمكن إيقاف PID {pid}")
        
        time.sleep(2)
        print("✅ تم تنظيف النسخ الأخرى")

def init_database_safe():
    """تهيئة آمنة لقاعدة البيانات"""
    print("🔄 تهيئة قاعدة البيانات...")
    
    try:
        from app import app, db
        from models import User, Category, Location
        from config import DEFAULT_CATEGORIES, DEFAULT_LOCATIONS
        
        with app.app_context():
            # إنشاء الجداول
            db.create_all()
            
            # إنشاء مستخدم إداري افتراضي
            admin_user = User.query.filter_by(username='admin').first()
            if not admin_user:
                admin_user = User(
                    username='admin',
                    email='admin@company.com',
                    password_hash=generate_password_hash('admin123'),
                    full_name='مدير النظام',
                    role='admin'
                )
                db.session.add(admin_user)
                print("✅ تم إنشاء المستخدم الإداري")
            
            # إضافة الفئات الافتراضية
            if Category.query.count() == 0:
                for cat_data in DEFAULT_CATEGORIES:
                    category = Category(
                        name=cat_data['name'],
                        description=cat_data['description']
                    )
                    db.session.add(category)
                print("✅ تم إضافة الفئات الافتراضية")
            
            # إضافة المواقع الافتراضية
            if Location.query.count() == 0:
                for loc_data in DEFAULT_LOCATIONS:
                    location = Location(
                        name=loc_data['name'],
                        building=loc_data['building'],
                        floor=loc_data['floor'],
                        description=loc_data['description']
                    )
                    db.session.add(location)
                print("✅ تم إضافة المواقع الافتراضية")
            
            db.session.commit()
            print("✅ تم تهيئة قاعدة البيانات بنجاح")
            return True
            
    except Exception as e:
        print(f"❌ خطأ في تهيئة قاعدة البيانات: {e}")
        return False

def run_app_safe():
    """تشغيل آمن للتطبيق"""
    global app_instance
    
    try:
        from app import app
        app_instance = app
        
        # إعدادات الأمان والاستقرار
        app.config['SEND_FILE_MAX_AGE_DEFAULT'] = 0
        app.config['TEMPLATES_AUTO_RELOAD'] = True
        
        print("🌐 بدء تشغيل الخادم...")
        print("📍 الرابط: http://127.0.0.1:5000")
        print("👤 المستخدم: admin")
        print("🔑 كلمة المرور: admin123")
        print("🔧 للإيقاف: اضغط Ctrl+C")
        print("=" * 50)
        
        # تشغيل التطبيق مع إعدادات الاستقرار
        app.run(
            host='127.0.0.1',  # ربط محلي فقط لتجنب مشاكل الشبكة
            port=5000,
            debug=False,  # إيقاف وضع التطوير لتجنب إعادة التشغيل التلقائي
            threaded=True,  # تمكين المعالجة المتوازية
            use_reloader=False,  # إيقاف إعادة التحميل التلقائي
            use_debugger=False  # إيقاف المصحح
        )
        
    except KeyboardInterrupt:
        print("\n⏹️ تم إيقاف النظام بواسطة المستخدم")
    except Exception as e:
        print(f"\n❌ خطأ في تشغيل التطبيق: {e}")
        import traceback
        traceback.print_exc()
    finally:
        cleanup_on_exit()

def main():
    """الدالة الرئيسية"""
    print("🚀 تشغيل مستقر لنظام إدارة الأصول التقنية")
    print("=" * 50)
    print(f"⏰ الوقت: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 50)
    
    # تسجيل معالجات الإشارات
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    atexit.register(cleanup_on_exit)
    
    # تغيير المجلد إلى مجلد النظام
    script_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(script_dir)
    
    # التأكد من عدم وجود نسخة أخرى
    try:
        check_single_instance()
    except ImportError:
        print("⚠️ مكتبة psutil غير متاحة، تخطي فحص النسخ المتعددة")
    
    # تهيئة قاعدة البيانات
    if not init_database_safe():
        print("❌ فشل في تهيئة قاعدة البيانات")
        return
    
    # تشغيل التطبيق
    run_app_safe()

if __name__ == '__main__':
    main()