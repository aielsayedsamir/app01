# إعدادات قاعدة البيانات للإنتاج
# Production Database Configuration

import os
from urllib.parse import urlparse

class DatabaseConfig:
    """إعدادات قاعدة البيانات للإنتاج"""
    
    @staticmethod
    def get_database_url():
        """الحصول على رابط قاعدة البيانات من متغيرات البيئة"""
        return os.environ.get('DATABASE_URL') or 'sqlite:///asset_management.db'
    
    @staticmethod
    def parse_database_url(database_url):
        """تحليل رابط قاعدة البيانات"""
        url = urlparse(database_url)
        return {
            'engine': url.scheme,
            'username': url.username,
            'password': url.password,
            'host': url.hostname,
            'port': url.port,
            'database': url.path[1:] if url.path else None
        }
    
    @staticmethod
    def get_sqlalchemy_config():
        """الحصول على إعدادات SQLAlchemy"""
        database_url = DatabaseConfig.get_database_url()
        
        # إصلاح مشكلة postgres:// في Heroku
        if database_url.startswith('postgres://'):
            database_url = database_url.replace('postgres://', 'postgresql://', 1)
        
        config = {
            'SQLALCHEMY_DATABASE_URI': database_url,
            'SQLALCHEMY_TRACK_MODIFICATIONS': False,
            'SQLALCHEMY_ENGINE_OPTIONS': {
                'pool_pre_ping': True,
                'pool_recycle': 300,
            }
        }
        
        # إعدادات خاصة لكل نوع قاعدة بيانات
        db_info = DatabaseConfig.parse_database_url(database_url)
        
        if db_info['engine'] in ['postgresql', 'postgres']:
            config['SQLALCHEMY_ENGINE_OPTIONS'].update({
                'pool_size': 10,
                'max_overflow': 20,
                'pool_timeout': 30,
            })
        elif db_info['engine'] == 'mysql':
            config['SQLALCHEMY_ENGINE_OPTIONS'].update({
                'pool_size': 10,
                'max_overflow': 20,
                'pool_timeout': 30,
                'connect_args': {'charset': 'utf8mb4'}
            })
        
        return config

# أمثلة على روابط قواعد البيانات المختلفة
DATABASE_EXAMPLES = {
    'sqlite': 'sqlite:///asset_management.db',
    'postgresql_local': 'postgresql://username:password@localhost:5432/asset_management',
    'postgresql_heroku': 'postgres://user:pass@host:5432/dbname',
    'mysql_local': 'mysql://username:password@localhost:3306/asset_management',
    'mysql_shared': 'mysql://username:password@mysql.hostname.com:3306/database_name'
}

# دالة لإنشاء قاعدة البيانات
def create_database_tables(app):
    """إنشاء جداول قاعدة البيانات"""
    from models import db
    
    with app.app_context():
        try:
            db.create_all()
            print("✅ تم إنشاء جداول قاعدة البيانات بنجاح")
            return True
        except Exception as e:
            print(f"❌ خطأ في إنشاء قاعدة البيانات: {e}")
            return False

# دالة لإنشاء المستخدم الأول
def create_admin_user(app):
    """إنشاء المستخدم الإداري الأول"""
    from models import db, User
    from werkzeug.security import generate_password_hash
    
    with app.app_context():
        try:
            # التحقق من وجود مستخدم إداري
            admin = User.query.filter_by(username='admin').first()
            if not admin:
                admin = User(
                    username='admin',
                    email='admin@company.com',
                    password_hash=generate_password_hash('admin123'),
                    role='admin',
                    is_active=True
                )
                db.session.add(admin)
                db.session.commit()
                print("✅ تم إنشاء المستخدم الإداري: admin / admin123")
            else:
                print("ℹ️ المستخدم الإداري موجود مسبقاً")
            
            # إنشاء مستخدم الدعم الفني
            support = User.query.filter_by(username='support').first()
            if not support:
                support = User(
                    username='support',
                    email='support@company.com',
                    password_hash=generate_password_hash('support123'),
                    role='support',
                    is_active=True
                )
                db.session.add(support)
                db.session.commit()
                print("✅ تم إنشاء مستخدم الدعم: support / support123")
            
            return True
        except Exception as e:
            print(f"❌ خطأ في إنشاء المستخدمين: {e}")
            return False

# دالة لإنشاء البيانات الأساسية
def create_default_data(app):
    """إنشاء البيانات الافتراضية"""
    from models import db, Category, Location
    
    with app.app_context():
        try:
            # إنشاء الفئات الافتراضية
            default_categories = [
                'أجهزة كمبيوتر',
                'طابعات',
                'شبكات',
                'برمجيات',
                'أجهزة محمولة',
                'أثاث مكتبي'
            ]
            
            for cat_name in default_categories:
                if not Category.query.filter_by(name=cat_name).first():
                    category = Category(name=cat_name, description=f'فئة {cat_name}')
                    db.session.add(category)
            
            # إنشاء المواقع الافتراضية
            default_locations = [
                'المكتب الرئيسي',
                'الطابق الأول',
                'الطابق الثاني',
                'قسم تقنية المعلومات',
                'المستودع'
            ]
            
            for loc_name in default_locations:
                if not Location.query.filter_by(name=loc_name).first():
                    location = Location(name=loc_name, description=f'موقع {loc_name}')
                    db.session.add(location)
            
            db.session.commit()
            print("✅ تم إنشاء البيانات الافتراضية")
            return True
        except Exception as e:
            print(f"❌ خطأ في إنشاء البيانات الافتراضية: {e}")
            return False

# دالة شاملة لتهيئة قاعدة البيانات
def initialize_database(app):
    """تهيئة قاعدة البيانات بالكامل"""
    print("🔄 بدء تهيئة قاعدة البيانات...")
    
    success = True
    success &= create_database_tables(app)
    success &= create_admin_user(app)
    success &= create_default_data(app)
    
    if success:
        print("🎉 تم تهيئة قاعدة البيانات بنجاح!")
    else:
        print("❌ فشل في تهيئة قاعدة البيانات")
    
    return success

if __name__ == "__main__":
    # اختبار الإعدادات
    from app import app
    initialize_database(app)
