#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Support System Update Script
سكريبت تحديث نظام الدعم الفني
"""

import os
import sys
import shutil
from datetime import datetime
from flask import Flask

def create_app():
    """إنشاء تطبيق Flask للتحديث"""
    app = Flask(__name__)
    
    # إعدادات قاعدة البيانات
    basedir = os.path.abspath(os.path.dirname(__file__))
    app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{os.path.join(basedir, "app.db")}'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['SECRET_KEY'] = 'support-update-key'
    
    from models import db
    db.init_app(app)
    return app

def backup_database():
    """إنشاء نسخة احتياطية من قاعدة البيانات"""
    print("💾 إنشاء نسخة احتياطية من قاعدة البيانات...")
    
    db_file = 'app.db'
    if not os.path.exists(db_file):
        print("⚠️  ملف قاعدة البيانات غير موجود")
        return False
    
    # إنشاء مجلد النسخ الاحتياطية
    backup_dir = 'backups'
    os.makedirs(backup_dir, exist_ok=True)
    
    # إنشاء اسم النسخة الاحتياطية
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    backup_file = f'{backup_dir}/app_backup_{timestamp}.db'
    
    try:
        shutil.copy2(db_file, backup_file)
        print(f"✅ تم إنشاء النسخة الاحتياطية: {backup_file}")
        return True
    except Exception as e:
        print(f"❌ خطأ في إنشاء النسخة الاحتياطية: {e}")
        return False

def update_database_schema():
    """تحديث مخطط قاعدة البيانات"""
    print("🔄 تحديث مخطط قاعدة البيانات...")
    
    app = create_app()
    
    with app.app_context():
        try:
            from models import db
            
            # إنشاء الجداول الجديدة
            db.create_all()
            
            print("✅ تم تحديث مخطط قاعدة البيانات بنجاح")
            return True
            
        except Exception as e:
            print(f"❌ خطأ في تحديث قاعدة البيانات: {e}")
            return False

def update_support_config():
    """تحديث إعدادات نظام الدعم الفني"""
    print("⚙️  تحديث إعدادات نظام الدعم الفني...")
    
    try:
        # قراءة الإعدادات الحالية
        env_file = '.env.support'
        current_config = {}
        
        if os.path.exists(env_file):
            with open(env_file, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#') and '=' in line:
                        key, value = line.split('=', 1)
                        current_config[key] = value
        
        # الإعدادات الجديدة
        new_settings = {
            'SUPPORT_VERSION': '2.0.0',
            'LAST_UPDATE': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'FEATURE_REMOTE_ASSISTANCE': 'true',
            'FEATURE_SYSTEM_MONITORING': 'true',
            'FEATURE_KNOWLEDGE_BASE': 'true',
            'FEATURE_NOTIFICATIONS': 'true',
            'AUTO_BACKUP_ENABLED': 'true',
            'AUTO_BACKUP_INTERVAL': '24',
            'SESSION_TIMEOUT': '3600',
            'MAX_FILE_SIZE': '16777216'  # 16MB
        }
        
        # دمج الإعدادات
        current_config.update(new_settings)
        
        # كتابة الإعدادات المحدثة
        with open(env_file, 'w', encoding='utf-8') as f:
            f.write("# إعدادات نظام الدعم الفني المحدثة\n")
            f.write(f"# آخر تحديث: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            
            for key, value in current_config.items():
                f.write(f"{key}={value}\n")
        
        print("✅ تم تحديث إعدادات النظام بنجاح")
        return True
        
    except Exception as e:
        print(f"❌ خطأ في تحديث الإعدادات: {e}")
        return False

def update_templates():
    """تحديث قوالب الدعم الفني"""
    print("🎨 تحديث قوالب الدعم الفني...")
    
    templates_dir = 'templates/support'
    if not os.path.exists(templates_dir):
        print("⚠️  مجلد قوالب الدعم الفني غير موجود")
        return False
    
    # قائمة القوالب المطلوبة
    required_templates = [
        'dashboard.html',
        'tickets.html',
        'create_ticket.html',
        'view_ticket.html',
        'remote_assistance.html',
        'knowledge_base.html',
        'monitoring.html'
    ]
    
    missing_templates = []
    for template in required_templates:
        template_path = os.path.join(templates_dir, template)
        if not os.path.exists(template_path):
            missing_templates.append(template)
    
    if missing_templates:
        print("⚠️  قوالب مفقودة:")
        for template in missing_templates:
            print(f"   - {template}")
        return False
    
    print("✅ جميع القوالب موجودة ومحدثة")
    return True

def update_static_files():
    """تحديث الملفات الثابتة"""
    print("📁 تحديث الملفات الثابتة...")
    
    # التحقق من ملفات CSS و JS
    static_files = [
        'static/css/support.css',
        'static/js/support.js'
    ]
    
    missing_files = []
    for file in static_files:
        if not os.path.exists(file):
            missing_files.append(file)
    
    if missing_files:
        print("⚠️  ملفات ثابتة مفقودة:")
        for file in missing_files:
            print(f"   - {file}")
        return False
    
    # إنشاء مجلدات الرفع إذا لم تكن موجودة
    upload_dirs = [
        'static/uploads/tickets',
        'static/uploads/knowledge',
        'static/uploads/remote'
    ]
    
    for dir_path in upload_dirs:
        os.makedirs(dir_path, exist_ok=True)
    
    print("✅ الملفات الثابتة محدثة")
    return True

def cleanup_old_files():
    """تنظيف الملفات القديمة"""
    print("🧹 تنظيف الملفات القديمة...")
    
    # ملفات مؤقتة للحذف
    temp_patterns = [
        '*.pyc',
        '__pycache__',
        '*.tmp',
        '*.log.old'
    ]
    
    cleaned_count = 0
    
    for root, dirs, files in os.walk('.'):
        # حذف مجلدات __pycache__
        if '__pycache__' in dirs:
            pycache_path = os.path.join(root, '__pycache__')
            try:
                shutil.rmtree(pycache_path)
                cleaned_count += 1
            except:
                pass
        
        # حذف ملفات .pyc
        for file in files:
            if file.endswith('.pyc') or file.endswith('.tmp'):
                file_path = os.path.join(root, file)
                try:
                    os.remove(file_path)
                    cleaned_count += 1
                except:
                    pass
    
    print(f"✅ تم تنظيف {cleaned_count} ملف/مجلد")
    return True

def verify_system():
    """التحقق من سلامة النظام بعد التحديث"""
    print("🔍 التحقق من سلامة النظام...")
    
    # التحقق من الملفات الأساسية
    essential_files = [
        'app.py',
        'models.py',
        'config.py',
        'support_routes.py',
        'support_config.py'
    ]
    
    for file in essential_files:
        if not os.path.exists(file):
            print(f"❌ ملف أساسي مفقود: {file}")
            return False
    
    # التحقق من قاعدة البيانات
    if not os.path.exists('app.db'):
        print("❌ ملف قاعدة البيانات مفقود")
        return False
    
    # اختبار استيراد النماذج
    try:
        app = create_app()
        with app.app_context():
            from models import User, Asset, SupportTicket
            print("✅ تم اختبار استيراد النماذج بنجاح")
    except Exception as e:
        print(f"❌ خطأ في استيراد النماذج: {e}")
        return False
    
    print("✅ النظام سليم ومحدث")
    return True

def main():
    """الدالة الرئيسية للتحديث"""
    print("=" * 60)
    print("🔄 معالج تحديث نظام الدعم الفني")
    print("   Support System Update Wizard")
    print("=" * 60)
    print(f"📅 تاريخ التحديث: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    # التأكيد من المستخدم
    response = input("هل تريد المتابعة مع تحديث النظام؟ (y/N): ")
    if response.lower() != 'y':
        print("❌ تم إلغاء التحديث")
        return
    
    print("\n🚀 بدء عملية التحديث...")
    
    # خطوات التحديث
    steps = [
        ("إنشاء نسخة احتياطية", backup_database),
        ("تحديث قاعدة البيانات", update_database_schema),
        ("تحديث الإعدادات", update_support_config),
        ("تحديث القوالب", update_templates),
        ("تحديث الملفات الثابتة", update_static_files),
        ("تنظيف الملفات القديمة", cleanup_old_files),
        ("التحقق من سلامة النظام", verify_system)
    ]
    
    failed_steps = []
    
    for step_name, step_function in steps:
        print(f"\n📋 {step_name}...")
        try:
            if not step_function():
                failed_steps.append(step_name)
        except Exception as e:
            print(f"❌ خطأ في {step_name}: {e}")
            failed_steps.append(step_name)
    
    # النتائج
    print("\n" + "=" * 60)
    if failed_steps:
        print("⚠️  التحديث مكتمل مع تحذيرات:")
        for step in failed_steps:
            print(f"   ❌ {step}")
        print("\n💡 يرجى مراجعة الأخطاء أعلاه وإصلاحها يدوياً")
    else:
        print("🎉 تم تحديث النظام بنجاح!")
        print("\n📝 ما تم تحديثه:")
        print("   ✅ قاعدة البيانات")
        print("   ✅ إعدادات النظام")
        print("   ✅ القوالب والملفات")
        print("   ✅ تنظيف الملفات القديمة")
    
    print("\n🔄 لتطبيق التحديثات:")
    print("   1. أعد تشغيل الخادم")
    print("   2. امسح ذاكرة التخزين المؤقت للمتصفح")
    print("   3. سجل الدخول مرة أخرى")
    
    print("\n📖 للمزيد من المعلومات، راجع ملف SUPPORT_README.md")
    print("=" * 60)

if __name__ == '__main__':
    main()