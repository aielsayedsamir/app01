#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
System Status Checker
فاحص حالة النظام
"""

import os
import sys
from datetime import datetime

def check_files():
    """فحص الملفات المطلوبة"""
    print("📁 فحص الملفات المطلوبة...")
    
    required_files = [
        'app.py',
        'models.py', 
        'config.py',
        'support_routes.py',
        'support_config.py',
        'requirements.txt'
    ]
    
    missing_files = []
    for file in required_files:
        if os.path.exists(file):
            print(f"   ✅ {file}")
        else:
            print(f"   ❌ {file}")
            missing_files.append(file)
    
    return len(missing_files) == 0

def check_directories():
    """فحص المجلدات المطلوبة"""
    print("\n📂 فحص المجلدات المطلوبة...")
    
    required_dirs = [
        'templates',
        'templates/support',
        'static',
        'static/css',
        'static/js'
    ]
    
    missing_dirs = []
    for dir_path in required_dirs:
        if os.path.exists(dir_path):
            print(f"   ✅ {dir_path}")
        else:
            print(f"   ❌ {dir_path}")
            missing_dirs.append(dir_path)
    
    return len(missing_dirs) == 0

def check_database():
    """فحص قاعدة البيانات"""
    print("\n💾 فحص قاعدة البيانات...")
    
    try:
        from flask import Flask
        from models import db, User, SupportTicket, KnowledgeBase
        
        app = Flask(__name__)
        app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///instance/app.db'
        app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
        db.init_app(app)
        
        with app.app_context():
            # فحص الجداول
            user_count = User.query.count()
            ticket_count = SupportTicket.query.count()
            article_count = KnowledgeBase.query.count()
            
            print(f"   ✅ المستخدمون: {user_count}")
            print(f"   ✅ التذاكر: {ticket_count}")
            print(f"   ✅ المقالات: {article_count}")
            
            return True
            
    except Exception as e:
        print(f"   ❌ خطأ في قاعدة البيانات: {e}")
        return False

def check_imports():
    """فحص الاستيرادات"""
    print("\n📦 فحص المكتبات المطلوبة...")
    
    required_modules = [
        'flask',
        'flask_login',
        'flask_sqlalchemy',
        'werkzeug',
        'datetime'
    ]
    
    missing_modules = []
    for module in required_modules:
        try:
            __import__(module)
            print(f"   ✅ {module}")
        except ImportError:
            print(f"   ❌ {module}")
            missing_modules.append(module)
    
    return len(missing_modules) == 0

def check_support_system():
    """فحص نظام الدعم الفني"""
    print("\n🎧 فحص نظام الدعم الفني...")
    
    try:
        from support_routes import support_bp
        print("   ✅ مسارات الدعم الفني")
        
        from support_config import SupportConfig
        print("   ✅ إعدادات الدعم الفني")
        
        # فحص القوالب
        support_templates = [
            'templates/support/dashboard.html',
            'templates/support/tickets.html',
            'templates/support/knowledge_base.html'
        ]
        
        for template in support_templates:
            if os.path.exists(template):
                print(f"   ✅ {template}")
            else:
                print(f"   ❌ {template}")
        
        return True
        
    except Exception as e:
        print(f"   ❌ خطأ في نظام الدعم الفني: {e}")
        return False

def main():
    """الدالة الرئيسية"""
    print("=" * 60)
    print("🔍 فاحص حالة نظام إدارة الأصول التقنية")
    print("   System Status Checker")
    print("=" * 60)
    print(f"📅 التاريخ: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"📁 المجلد: {os.getcwd()}")
    print(f"🐍 Python: {sys.version.split()[0]}")
    
    # تغيير المجلد
    os.chdir(r'e:\Python\IT_Asset_Management')
    
    # فحص المكونات
    checks = [
        ("الملفات", check_files),
        ("المجلدات", check_directories), 
        ("المكتبات", check_imports),
        ("قاعدة البيانات", check_database),
        ("نظام الدعم الفني", check_support_system)
    ]
    
    results = []
    for name, check_func in checks:
        try:
            result = check_func()
            results.append((name, result))
        except Exception as e:
            print(f"   ❌ خطأ في فحص {name}: {e}")
            results.append((name, False))
    
    # النتائج
    print("\n" + "=" * 60)
    print("📊 ملخص النتائج:")
    
    all_good = True
    for name, result in results:
        status = "✅ جيد" if result else "❌ يحتاج إصلاح"
        print(f"   {name}: {status}")
        if not result:
            all_good = False
    
    print("\n" + "=" * 60)
    if all_good:
        print("🎉 النظام جاهز للعمل!")
        print("🚀 لتشغيل النظام:")
        print("   python app.py")
        print("   أو")
        print("   start_now.bat")
    else:
        print("⚠️  النظام يحتاج إصلاحات")
        print("🔧 للإصلاح:")
        print("   python setup_support.py")
        print("   pip install -r requirements.txt")
    
    print("\n📖 للمساعدة:")
    print("   راجع ملف TROUBLESHOOTING.md")

if __name__ == '__main__':
    main()