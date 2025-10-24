#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
IT Asset Management System with Support
نظام إدارة الأصول التقنية مع الدعم الفني
"""

import os
import sys
from flask import Flask
from datetime import datetime

# إضافة المسار الحالي إلى Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def create_app():
    """إنشاء تطبيق Flask مع نظام الدعم الفني"""
    
    # استيراد التطبيق الأساسي
    from app import app
    
    # استيراد نماذج الدعم الفني
    try:
        from models import (
            SupportTicket, TicketComment, TicketAttachment,
            RemoteSession, SystemMonitoring, KnowledgeBase,
            SecurityAlert, Notification
        )
        print("✅ تم تحميل نماذج الدعم الفني بنجاح")
    except ImportError as e:
        print(f"⚠️  تحذير: لم يتم العثور على بعض نماذج الدعم الفني: {e}")
    
    # استيراد مسارات الدعم الفني
    try:
        from support_routes import support_bp
        app.register_blueprint(support_bp, url_prefix='/support')
        print("✅ تم تسجيل مسارات الدعم الفني بنجاح")
    except ImportError as e:
        print(f"⚠️  تحذير: لم يتم العثور على مسارات الدعم الفني: {e}")
        print("💡 تلميح: قم بتشغيل setup_support.py أولاً")
    
    # تحميل إعدادات الدعم الفني
    try:
        from support_config import SupportConfig
        app.config.update({
            'SUPPORT_ENABLED': True,
            'SUPPORT_CONFIG': SupportConfig,
            'UPLOAD_FOLDER_TICKETS': 'static/uploads/tickets',
            'UPLOAD_FOLDER_KNOWLEDGE': 'static/uploads/knowledge',
            'MAX_CONTENT_LENGTH': 16 * 1024 * 1024,  # 16MB max file size
        })
        print("✅ تم تحميل إعدادات الدعم الفني بنجاح")
    except ImportError as e:
        print(f"⚠️  تحذير: لم يتم العثور على إعدادات الدعم الفني: {e}")
    
    # إنشاء مجلدات الرفع
    upload_folders = [
        'static/uploads/tickets',
        'static/uploads/knowledge',
        'static/uploads/remote',
        'logs'
    ]
    
    for folder in upload_folders:
        os.makedirs(folder, exist_ok=True)
    
    return app

def check_support_system():
    """فحص حالة نظام الدعم الفني"""
    print("\n🔍 فحص نظام الدعم الفني...")
    
    # فحص الملفات المطلوبة
    required_files = [
        'support_routes.py',
        'support_config.py',
        'static/css/support.css',
        'static/js/support.js'
    ]
    
    missing_files = []
    for file in required_files:
        if not os.path.exists(file):
            missing_files.append(file)
    
    if missing_files:
        print("❌ ملفات مفقودة:")
        for file in missing_files:
            print(f"   - {file}")
        print("\n💡 قم بتشغيل setup_support.py لإنشاء الملفات المفقودة")
        return False
    
    # فحص قوالب الدعم الفني
    template_folders = [
        'templates/support'
    ]
    
    for folder in template_folders:
        if not os.path.exists(folder):
            print(f"❌ مجلد القوالب مفقود: {folder}")
            return False
    
    print("✅ جميع ملفات نظام الدعم الفني موجودة")
    return True

def print_startup_info():
    """طباعة معلومات بدء التشغيل"""
    print("=" * 60)
    print("🚀 نظام إدارة الأصول التقنية مع الدعم الفني")
    print("   IT Asset Management System with Support")
    print("=" * 60)
    print(f"📅 تاريخ التشغيل: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"🐍 إصدار Python: {sys.version.split()[0]}")
    print(f"📁 مجلد العمل: {os.getcwd()}")
    print()
    
    # معلومات الميزات
    print("🎯 الميزات المتاحة:")
    print("   ✅ إدارة الأصول التقنية")
    print("   ✅ نظام التذاكر")
    print("   ✅ المساعدة عن بُعد")
    print("   ✅ مراقبة الأنظمة")
    print("   ✅ قاعدة المعرفة")
    print("   ✅ الإشعارات")
    print()
    
    # معلومات الوصول
    print("🌐 معلومات الوصول:")
    print("   📍 العنوان المحلي: http://localhost:5000")
    print("   📍 عنوان الشبكة: http://0.0.0.0:5000")
    print()
    
    # بيانات تسجيل الدخول
    print("🔐 بيانات تسجيل الدخول الافتراضية:")
    print("   👤 المدير: admin / admin123")
    print("   🔧 فني الدعم: support / support123")
    print("   👥 مستخدم عادي: user / user123")
    print()

def main():
    """الدالة الرئيسية"""
    
    # طباعة معلومات البدء
    print_startup_info()
    
    # فحص نظام الدعم الفني
    if not check_support_system():
        print("\n⚠️  تحذير: نظام الدعم الفني غير مكتمل")
        response = input("هل تريد المتابعة بدون نظام الدعم الفني؟ (y/N): ")
        if response.lower() != 'y':
            print("❌ تم إلغاء التشغيل")
            print("💡 قم بتشغيل setup_support.py لإعداد نظام الدعم الفني")
            return
    
    # إنشاء التطبيق
    try:
        app = create_app()
        print("✅ تم إنشاء التطبيق بنجاح")
    except Exception as e:
        print(f"❌ خطأ في إنشاء التطبيق: {e}")
        return
    
    # إعداد قاعدة البيانات
    try:
        with app.app_context():
            from models import db
            db.create_all()
            print("✅ تم إعداد قاعدة البيانات بنجاح")
    except Exception as e:
        print(f"❌ خطأ في إعداد قاعدة البيانات: {e}")
        return
    
    print("\n🎉 النظام جاهز للتشغيل!")
    print("=" * 60)
    
    # تشغيل الخادم
    try:
        app.run(
            host='0.0.0.0',
            port=5000,
            debug=True,
            use_reloader=True,
            threaded=True
        )
    except KeyboardInterrupt:
        print("\n\n👋 تم إيقاف الخادم بواسطة المستخدم")
    except Exception as e:
        print(f"\n❌ خطأ في تشغيل الخادم: {e}")

if __name__ == '__main__':
    main()