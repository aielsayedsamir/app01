#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ملف تشغيل نظام إدارة الأصول التقنية
IT Asset Management System Startup Script
"""

import os
import sys
from werkzeug.security import generate_password_hash

# إضافة المجلد الحالي إلى مسار Python
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import app, db
from models import User, Category, Location
from config import DEFAULT_CATEGORIES, DEFAULT_LOCATIONS

def init_database():
    """تهيئة قاعدة البيانات"""
    print("🔄 جاري تهيئة قاعدة البيانات...")
    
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
            print("✅ تم إنشاء المستخدم الإداري: admin / admin123")
        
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

def main():
    """الدالة الرئيسية"""
    print("🚀 بدء تشغيل نظام إدارة الأصول التقنية")
    print("=" * 50)
    
    # تهيئة قاعدة البيانات
    init_database()
    
    print("\n📋 معلومات النظام:")
    print("- الرابط: http://127.0.0.1:5000")
    print("- المستخدم: admin")
    print("- كلمة المرور: admin123")
    print("=" * 50)
    print("🌐 جاري تشغيل الخادم...")
    
    # تشغيل التطبيق
    app.run(host='0.0.0.0', port=5000, debug=True)

if __name__ == '__main__':
    main()