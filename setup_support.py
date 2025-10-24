#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Support System Setup Script
سكريبت إعداد نظام الدعم الفني
"""

import os
import sys
from datetime import datetime
from flask import Flask
from models import db, User, Asset, Category, Location, SupportTicket, KnowledgeBase

def create_app():
    """إنشاء تطبيق Flask للإعداد"""
    app = Flask(__name__)
    
    # إعدادات قاعدة البيانات
    basedir = os.path.abspath(os.path.dirname(__file__))
    app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{os.path.join(basedir, "app.db")}'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['SECRET_KEY'] = 'support-setup-key'
    
    db.init_app(app)
    return app

def setup_support_system():
    """إعداد نظام الدعم الفني"""
    print("🚀 بدء إعداد نظام الدعم الفني...")
    
    app = create_app()
    
    with app.app_context():
        try:
            # إنشاء الجداول
            print("📊 إنشاء جداول قاعدة البيانات...")
            db.create_all()
            
            # إنشاء بيانات تجريبية
            create_sample_data()
            
            # إنشاء مقالات قاعدة المعرفة
            create_knowledge_base()
            
            # إنشاء إعدادات النظام
            create_system_settings()
            
            print("✅ تم إعداد نظام الدعم الفني بنجاح!")
            print("\n📋 ملخص الإعداد:")
            print("- تم إنشاء جداول قاعدة البيانات")
            print("- تم إنشاء بيانات تجريبية")
            print("- تم إنشاء مقالات قاعدة المعرفة")
            print("- تم تكوين إعدادات النظام")
            
            print("\n🔐 بيانات تسجيل الدخول:")
            print("المدير: admin / admin123")
            print("فني الدعم: support / support123")
            print("مستخدم عادي: user / user123")
            
            print("\n🌐 للوصول إلى النظام:")
            print("http://localhost:5000")
            
        except Exception as e:
            print(f"❌ خطأ في الإعداد: {str(e)}")
            return False
    
    return True

def create_sample_data():
    """إنشاء بيانات تجريبية"""
    print("👥 إنشاء المستخدمين التجريبيين...")
    
    # التحقق من وجود المستخدمين
    if User.query.first():
        print("⚠️  المستخدمون موجودون مسبقاً، تخطي إنشاء المستخدمين...")
        return
    
    from werkzeug.security import generate_password_hash
    
    # إنشاء مدير النظام
    admin = User(
        username='admin',
        email='admin@company.com',
        full_name='مدير النظام',
        password_hash=generate_password_hash('admin123'),
        role='admin',
        is_active=True,
        created_at=datetime.utcnow()
    )
    
    # إنشاء فني دعم
    support_tech = User(
        username='support',
        email='support@company.com',
        full_name='فني الدعم الفني',
        password_hash=generate_password_hash('support123'),
        role='technician',
        is_active=True,
        created_at=datetime.utcnow()
    )
    
    # إنشاء مستخدم عادي
    regular_user = User(
        username='user',
        email='user@company.com',
        full_name='مستخدم عادي',
        password_hash=generate_password_hash('user123'),
        role='user',
        is_active=True,
        created_at=datetime.utcnow()
    )
    
    db.session.add_all([admin, support_tech, regular_user])
    
    # إنشاء فئات تجريبية
    print("📂 إنشاء الفئات التجريبية...")
    
    categories = [
        Category(name='أجهزة كمبيوتر', description='أجهزة الكمبيوتر المكتبية والمحمولة'),
        Category(name='طابعات', description='الطابعات والماسحات الضوئية'),
        Category(name='شبكة', description='معدات الشبكة والاتصالات'),
        Category(name='خوادم', description='الخوادم وأنظمة التشغيل')
    ]
    
    for category in categories:
        if not Category.query.filter_by(name=category.name).first():
            db.session.add(category)
    
    # إنشاء مواقع تجريبية
    print("📍 إنشاء المواقع التجريبية...")
    
    locations = [
        Location(name='المكتب الرئيسي', description='الرياض، المملكة العربية السعودية'),
        Location(name='فرع جدة', description='جدة، المملكة العربية السعودية'),
        Location(name='فرع الدمام', description='الدمام، المملكة العربية السعودية')
    ]
    
    for location in locations:
        if not Location.query.filter_by(name=location.name).first():
            db.session.add(location)
    
    db.session.commit()
    
    # إنشاء أصول تجريبية
    print("💻 إنشاء الأصول التجريبية...")
    
    computer_category = Category.query.filter_by(name='أجهزة كمبيوتر').first()
    main_office = Location.query.filter_by(name='المكتب الرئيسي').first()
    
    if computer_category and main_office:
        assets = [
            Asset(
                asset_tag='PC001',
                name='كمبيوتر مكتبي - قسم المحاسبة',
                category_id=computer_category.id,
                location_id=main_office.id,
                status='active',
                condition='good',
                created_by=admin.id,
                created_at=datetime.utcnow()
            ),
            Asset(
                asset_tag='LAP001',
                name='لابتوب - قسم التسويق',
                category_id=computer_category.id,
                location_id=main_office.id,
                status='active',
                condition='excellent',
                created_by=admin.id,
                created_at=datetime.utcnow()
            )
        ]
        
        for asset in assets:
            if not Asset.query.filter_by(asset_tag=asset.asset_tag).first():
                db.session.add(asset)
    
    # إنشاء تذاكر تجريبية
    print("🎫 إنشاء التذاكر التجريبية...")
    
    sample_tickets = [
        {
            'title': 'الكمبيوتر لا يعمل',
            'description': 'الكمبيوتر في قسم المحاسبة لا يعمل منذ هذا الصباح. لا توجد أي إشارات ضوئية.',
            'category': 'hardware',
            'priority': 'high',
            'status': 'open'
        },
        {
            'title': 'مشكلة في الطابعة',
            'description': 'الطابعة تطبع صفحات فارغة رغم وجود الحبر.',
            'category': 'hardware',
            'priority': 'medium',
            'status': 'in_progress'
        },
        {
            'title': 'بطء في الإنترنت',
            'description': 'الإنترنت بطيء جداً في جميع أنحاء المكتب.',
            'category': 'network',
            'priority': 'medium',
            'status': 'open'
        }
    ]
    
    for ticket_data in sample_tickets:
        ticket = SupportTicket(
            ticket_number=f"TK{datetime.now().strftime('%Y%m%d')}{SupportTicket.query.count() + 1:03d}",
            title=ticket_data['title'],
            description=ticket_data['description'],
            category=ticket_data['category'],
            priority=ticket_data['priority'],
            status=ticket_data['status'],
            requester_id=regular_user.id,
            requester_name=regular_user.full_name,
            requester_email=regular_user.email,
            created_at=datetime.utcnow()
        )
        db.session.add(ticket)
    
    db.session.commit()
    print("✅ تم إنشاء البيانات التجريبية بنجاح")

def create_knowledge_base():
    """إنشاء مقالات قاعدة المعرفة"""
    print("📚 إنشاء مقالات قاعدة المعرفة...")
    
    admin = User.query.filter_by(username='admin').first()
    if not admin:
        print("⚠️  لم يتم العثور على المدير، تخطي إنشاء قاعدة المعرفة...")
        return
    
    articles = [
        {
            'title': 'كيفية إعادة تشغيل الكمبيوتر بشكل صحيح',
            'category': 'hardware',
            'summary': 'خطوات إعادة تشغيل الكمبيوتر بالطريقة الصحيحة',
            'content': '''
# كيفية إعادة تشغيل الكمبيوتر

## الخطوات:
1. احفظ جميع الملفات المفتوحة
2. أغلق جميع البرامج
3. اضغط على قائمة ابدأ
4. اختر "إعادة التشغيل"
5. انتظر حتى يكتمل إعادة التشغيل

## نصائح مهمة:
- لا تفصل الكهرباء أثناء إعادة التشغيل
- انتظر حتى يختفي شعار Windows
- إذا لم يستجب الكمبيوتر، اضغط مطولاً على زر الطاقة
            ''',
            'tags': 'كمبيوتر, إعادة تشغيل, ويندوز'
        },
        {
            'title': 'حل مشاكل الطابعة الشائعة',
            'category': 'hardware',
            'summary': 'حلول للمشاكل الشائعة في الطابعات',
            'content': '''
# حل مشاكل الطابعة

## المشاكل الشائعة:

### الطابعة لا تطبع:
1. تحقق من توصيل الكابلات
2. تأكد من وجود الورق
3. تحقق من مستوى الحبر
4. أعد تشغيل الطابعة

### جودة الطباعة سيئة:
1. نظف رؤوس الطباعة
2. تحقق من إعدادات جودة الطباعة
3. استبدل الحبر إذا لزم الأمر

### الورق عالق:
1. أطفئ الطابعة
2. أخرج الورق بحذر
3. تحقق من عدم وجود قطع ورق متبقية
4. أعد تشغيل الطابعة
            ''',
            'tags': 'طابعة, مشاكل, حلول'
        },
        {
            'title': 'تحسين أداء الكمبيوتر',
            'category': 'software',
            'summary': 'نصائح لتحسين أداء الكمبيوتر وسرعته',
            'content': '''
# تحسين أداء الكمبيوتر

## نصائح لتحسين الأداء:

### تنظيف القرص الصلب:
1. احذف الملفات غير المرغوب فيها
2. أفرغ سلة المحذوفات
3. استخدم أداة تنظيف القرص

### إدارة البرامج:
1. أزل البرامج غير المستخدمة
2. أوقف البرامج التي تعمل عند بدء التشغيل
3. حدث البرامج المهمة

### صيانة النظام:
1. شغل فحص الفيروسات
2. حدث نظام التشغيل
3. أعد تشغيل الكمبيوتر بانتظام

### ترقية الأجهزة:
1. أضف المزيد من الذاكرة (RAM)
2. استبدل القرص الصلب بـ SSD
3. نظف المروحة والغبار
            ''',
            'tags': 'أداء, تحسين, سرعة, كمبيوتر'
        },
        {
            'title': 'أساسيات أمان الشبكة',
            'category': 'security',
            'summary': 'نصائح مهمة لحماية الشبكة والبيانات',
            'content': '''
# أساسيات أمان الشبكة

## نصائح الأمان:

### كلمات المرور:
1. استخدم كلمات مرور قوية
2. لا تشارك كلمات المرور
3. غير كلمة المرور بانتظام
4. استخدم مدير كلمات المرور

### البريد الإلكتروني:
1. لا تفتح مرفقات من مصادر مجهولة
2. تحقق من عنوان المرسل
3. احذر من الروابط المشبوهة
4. أبلغ عن الرسائل المشبوهة

### التصفح الآمن:
1. استخدم مواقع HTTPS
2. تجنب تحميل البرامج من مصادر غير موثوقة
3. حدث المتصفح بانتظام
4. استخدم برنامج مكافح الفيروسات

### النسخ الاحتياطي:
1. اعمل نسخ احتياطية منتظمة
2. احفظ النسخ في مكان آمن
3. اختبر النسخ الاحتياطية
4. استخدم التشفير للبيانات الحساسة
            ''',
            'tags': 'أمان, شبكة, حماية, كلمات مرور'
        }
    ]
    
    for article_data in articles:
        # تحقق من عدم وجود المقال مسبقاً
        existing = KnowledgeBase.query.filter_by(title=article_data['title']).first()
        if not existing:
            article = KnowledgeBase(
                title=article_data['title'],
                category=article_data['category'],
                summary=article_data['summary'],
                content=article_data['content'],
                tags=article_data['tags'],
                author_id=admin.id,
                status='published',
                is_public=True,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow()
            )
            db.session.add(article)
    
    db.session.commit()
    print("✅ تم إنشاء مقالات قاعدة المعرفة بنجاح")

def create_system_settings():
    """إنشاء إعدادات النظام"""
    print("⚙️  إنشاء إعدادات النظام...")
    
    # إنشاء مجلدات مطلوبة
    folders = [
        'static/uploads/tickets',
        'static/uploads/knowledge',
        'logs',
        'backups'
    ]
    
    for folder in folders:
        os.makedirs(folder, exist_ok=True)
    
    # إنشاء ملف إعدادات محلي
    config_content = '''# إعدادات نظام الدعم الفني المحلية
SUPPORT_ENABLED=true
TICKET_AUTO_ASSIGN=true
REMOTE_ASSISTANCE_ENABLED=true
SYSTEM_MONITORING_ENABLED=true
KNOWLEDGE_BASE_ENABLED=true
NOTIFICATIONS_ENABLED=true

# إعدادات البريد الإلكتروني (اختياري)
# MAIL_SERVER=smtp.gmail.com
# MAIL_PORT=587
# MAIL_USE_TLS=true
# MAIL_USERNAME=your-email@gmail.com
# MAIL_PASSWORD=your-password

# إعدادات قاعدة البيانات
DATABASE_URL=sqlite:///app.db

# إعدادات الأمان
SECRET_KEY=your-secret-key-here
SESSION_TIMEOUT=3600
'''
    
    with open('.env.support', 'w', encoding='utf-8') as f:
        f.write(config_content)
    
    print("✅ تم إنشاء إعدادات النظام بنجاح")

def main():
    """الدالة الرئيسية"""
    print("=" * 50)
    print("🔧 معالج إعداد نظام الدعم الفني")
    print("=" * 50)
    
    # التحقق من متطلبات Python
    if sys.version_info < (3, 7):
        print("❌ يتطلب Python 3.7 أو أحدث")
        return
    
    # التحقق من وجود الملفات المطلوبة
    required_files = ['app.py', 'models.py', 'config.py']
    for file in required_files:
        if not os.path.exists(file):
            print(f"❌ الملف المطلوب غير موجود: {file}")
            return
    
    # بدء الإعداد
    if setup_support_system():
        print("\n🎉 تم إعداد نظام الدعم الفني بنجاح!")
        print("\n📝 الخطوات التالية:")
        print("1. قم بتشغيل الخادم: python app.py")
        print("2. افتح المتصفح على: http://localhost:5000")
        print("3. سجل الدخول باستخدام بيانات المدير")
        print("4. استكشف ميزات نظام الدعم الفني")
        print("\n📖 للمزيد من المعلومات، راجع ملف SUPPORT_README.md")
    else:
        print("\n❌ فشل في إعداد النظام")
        print("يرجى مراجعة الأخطاء أعلاه وإعادة المحاولة")

if __name__ == '__main__':
    main()