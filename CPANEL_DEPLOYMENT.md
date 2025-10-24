# دليل النشر على cPanel والاستضافة المشتركة

## 🌐 النشر على cPanel (الاستضافة المشتركة)

### المتطلبات:
- استضافة تدعم Python 3.8+
- إمكانية الوصول لـ SSH (اختياري)
- cPanel أو لوحة تحكم مشابهة

### الخطوات:

#### 1. تحضير الملفات
`
1. ضغط جميع ملفات المشروع في ملف ZIP
2. استثناء المجلدات: venv, __pycache__, .git
3. تأكد من وجود: wsgi.py, .htaccess, requirements.txt
`

#### 2. رفع الملفات
`
1. دخول cPanel
2. File Manager
3. الانتقال إلى public_html
4. رفع ملف ZIP
5. استخراج الملفات
`

#### 3. إعداد Python
`
1. Python App في cPanel
2. إنشاء تطبيق Python جديد
3. تحديد Python version: 3.8+
4. Application root: /public_html
5. Application URL: / (للمجال الرئيسي)
`

#### 4. تثبيت المتطلبات
`ash
# في Terminal أو SSH
pip install -r requirements.txt
`

#### 5. إعداد قاعدة البيانات
`
1. MySQL Databases في cPanel
2. إنشاء قاعدة بيانات جديدة
3. إنشاء مستخدم وربطه بالقاعدة
4. تحديث DATABASE_URL في .env
`

#### 6. إعداد متغيرات البيئة
`python
# في ملف .env
DATABASE_URL=mysql://username:password@localhost/database_name
SECRET_KEY=your-secret-key-here
FLASK_ENV=production
FLASK_DEBUG=False
`

#### 7. تشغيل التطبيق
`
1. إعادة تشغيل Python App
2. زيارة الموقع للتأكد من العمل
`

## 🔧 إعدادات خاصة للاستضافة المشتركة

### ملف wsgi.py محسّن:
`python
#!/usr/bin/env python3
import sys
import os

# إضافة مسار المشروع
sys.path.insert(0, os.path.dirname(__file__))

# تحميل متغيرات البيئة
from dotenv import load_dotenv
load_dotenv()

# استيراد التطبيق
from app import app

# إعدادات الإنتاج
app.config['DEBUG'] = False
app.config['TESTING'] = False

if __name__ == "__main__":
    app.run()
`

### ملف .htaccess محسّن:
`pache
RewriteEngine On
RewriteCond %{REQUEST_FILENAME} !-f
RewriteCond %{REQUEST_FILENAME} !-d
RewriteRule ^(.*)$ wsgi.py/ [QSA,L]

# حماية الملفات الحساسة
<Files "*.py">
    Require all denied
</Files>
<Files "wsgi.py">
    Require all granted
</Files>
<Files ".env">
    Require all denied
</Files>
`

## 🚀 استضافات موصى بها

### 1. Hostinger
- دعم Python ممتاز
- cPanel سهل الاستخدام
- أسعار معقولة

### 2. A2 Hosting
- دعم Python متقدم
- سرعة عالية
- دعم فني ممتاز

### 3. PythonAnywhere
- مخصص لـ Python
- سهل جداً
- خطة مجانية متاحة

### 4. DigitalOcean App Platform
- نشر تلقائي
- قابلية توسع
- أداء عالي

## 🔍 استكشاف الأخطاء

### مشكلة: Internal Server Error
`
1. تحقق من error logs في cPanel
2. تأكد من صحة wsgi.py
3. تحقق من permissions الملفات
`

### مشكلة: قاعدة البيانات لا تعمل
`
1. تحقق من DATABASE_URL
2. تأكد من صحة بيانات الاتصال
3. تشغيل db.create_all() يدوياً
`

### مشكلة: الملفات الثابتة لا تظهر
`
1. تحقق من مسار static في .htaccess
2. تأكد من permissions المجلدات
3. تحقق من إعدادات Apache
`

## 📋 قائمة التحقق للنشر

### قبل الرفع:
- [ ] تحديث .env للإنتاج
- [ ] تعطيل DEBUG mode
- [ ] تحديث SECRET_KEY
- [ ] ضغط الملفات

### بعد الرفع:
- [ ] تثبيت المتطلبات
- [ ] إعداد قاعدة البيانات
- [ ] اختبار التطبيق
- [ ] إعداد النسخ الاحتياطي

## 💡 نصائح للأداء

### تحسين الأداء:
1. استخدام CDN للملفات الثابتة
2. تفعيل ضغط gzip
3. تحسين قواعد البيانات
4. استخدام التخزين المؤقت

### الأمان:
1. تحديث كلمات المرور
2. استخدام HTTPS
3. تفعيل Firewall
4. مراقبة السجلات

---

**ملاحظة:** تأكد من أن الاستضافة تدعم Python قبل الشراء!
