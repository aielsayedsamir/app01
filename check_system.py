#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
فحص حالة نظام إدارة الأصول التقنية
IT Asset Management System Health Check
"""

import os
import sys
import requests
import sqlite3
from datetime import datetime

def check_python_version():
    """فحص إصدار Python"""
    print("🐍 فحص إصدار Python:")
    version = sys.version_info
    print(f"   الإصدار: {version.major}.{version.minor}.{version.micro}")
    if version.major >= 3 and version.minor >= 8:
        print("   ✅ الإصدار مدعوم")
        return True
    else:
        print("   ❌ الإصدار غير مدعوم (يتطلب Python 3.8+)")
        return False

def check_required_packages():
    """فحص المكتبات المطلوبة"""
    print("\n📦 فحص المكتبات المطلوبة:")
    required_packages = [
        'flask',
        'flask_sqlalchemy',
        'flask_login',
        'qrcode',
        'reportlab',
        'werkzeug'
    ]
    
    missing_packages = []
    for package in required_packages:
        try:
            __import__(package)
            print(f"   ✅ {package}")
        except ImportError:
            print(f"   ❌ {package} - غير مثبت")
            missing_packages.append(package)
    
    return len(missing_packages) == 0

def check_database():
    """فحص قاعدة البيانات"""
    print("\n🗄️ فحص قاعدة البيانات:")
    
    # فحص ملفات قاعدة البيانات
    db_files = [
        'dev_it_assets.db',
        'instance/dev_it_assets.db',
        'instance/asset_management.db',
        'it_assets.db'
    ]
    
    found_db = False
    for db_file in db_files:
        if os.path.exists(db_file):
            print(f"   ✅ وجد ملف قاعدة البيانات: {db_file}")
            try:
                conn = sqlite3.connect(db_file)
                cursor = conn.cursor()
                cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
                tables = cursor.fetchall()
                print(f"   📊 عدد الجداول: {len(tables)}")
                
                # فحص جدول المستخدمين
                cursor.execute("SELECT COUNT(*) FROM user;")
                user_count = cursor.fetchone()[0]
                print(f"   👥 عدد المستخدمين: {user_count}")
                
                conn.close()
                found_db = True
                break
            except Exception as e:
                print(f"   ⚠️ خطأ في قراءة قاعدة البيانات: {e}")
    
    if not found_db:
        print("   ❌ لم يتم العثور على قاعدة بيانات")
    
    return found_db

def check_server_status():
    """فحص حالة الخادم"""
    print("\n🌐 فحص حالة الخادم:")
    
    try:
        response = requests.get('http://127.0.0.1:5000', timeout=5)
        if response.status_code == 200 or response.status_code == 302:
            print("   ✅ الخادم يعمل بنجاح")
            print(f"   📍 الرابط: http://127.0.0.1:5000")
            return True
        else:
            print(f"   ⚠️ الخادم يستجيب برمز: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("   ❌ الخادم غير متاح")
        return False
    except Exception as e:
        print(f"   ❌ خطأ في الاتصال: {e}")
        return False

def check_files_structure():
    """فحص هيكل الملفات"""
    print("\n📁 فحص هيكل الملفات:")
    
    required_files = [
        'app.py',
        'models.py',
        'config.py',
        'requirements.txt',
        'templates',
        'static'
    ]
    
    all_exist = True
    for item in required_files:
        if os.path.exists(item):
            print(f"   ✅ {item}")
        else:
            print(f"   ❌ {item} - غير موجود")
            all_exist = False
    
    return all_exist

def main():
    """الدالة الرئيسية"""
    print("🔍 فحص حالة نظام إدارة الأصول التقنية")
    print("=" * 60)
    print(f"⏰ وقت الفحص: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)
    
    # تغيير المجلد إلى مجلد النظام
    script_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(script_dir)
    
    checks = [
        ("Python", check_python_version()),
        ("المكتبات", check_required_packages()),
        ("هيكل الملفات", check_files_structure()),
        ("قاعدة البيانات", check_database()),
        ("الخادم", check_server_status())
    ]
    
    print("\n" + "=" * 60)
    print("📊 ملخص الفحص:")
    print("=" * 60)
    
    passed = 0
    for check_name, result in checks:
        status = "✅ نجح" if result else "❌ فشل"
        print(f"   {check_name}: {status}")
        if result:
            passed += 1
    
    print(f"\n🎯 النتيجة: {passed}/{len(checks)} فحوصات نجحت")
    
    if passed == len(checks):
        print("🎉 النظام يعمل بشكل مثالي!")
        print("\n📋 معلومات الدخول:")
        print("   🌐 الرابط: http://127.0.0.1:5000")
        print("   👤 المستخدم: admin")
        print("   🔑 كلمة المرور: admin123")
    else:
        print("⚠️ يوجد مشاكل تحتاج إلى حل")
        print("\n💡 اقتراحات:")
        if not checks[1][1]:  # المكتبات
            print("   - قم بتشغيل: pip install -r requirements.txt")
        if not checks[3][1]:  # قاعدة البيانات
            print("   - قم بتشغيل: python start_system.py")
        if not checks[4][1]:  # الخادم
            print("   - تأكد من عدم استخدام المنفذ 5000")
            print("   - قم بتشغيل: python start_system.py")

if __name__ == '__main__':
    main()