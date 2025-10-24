# دليل النشر على الويب - نظام إدارة الأصول التقنية

## 🌐 طرق النشر على الويب

### 1. النشر على Heroku (الأسهل)

#### الخطوات:
1. إنشاء حساب على Heroku
2. تثبيت Heroku CLI
3. تشغيل الأوامر التالية:

`ash
# تسجيل الدخول
heroku login

# إنشاء تطبيق جديد
heroku create your-app-name

# إضافة قاعدة بيانات PostgreSQL
heroku addons:create heroku-postgresql:hobby-dev

# رفع الكود
git init
git add .
git commit -m "Initial commit"
git push heroku main

# تشغيل قاعدة البيانات
heroku run python -c "from app import app, db; app.app_context().push(); db.create_all()"
`

#### الملفات المطلوبة:
- ✅ Procfile (موجود)
- ✅ requirements.txt (موجود)
- ✅ runtime.txt (سيتم إنشاؤه)

---

### 2. النشر على PythonAnywhere

#### الخطوات:
1. إنشاء حساب على PythonAnywhere
2. رفع الملفات عبر Files tab
3. إنشاء Web App جديد
4. تحديد مسار WSGI

#### إعدادات WSGI:
`python
import sys
import os

# إضافة مسار المشروع
path = '/home/yourusername/mysite'
if path not in sys.path:
    sys.path.append(path)

from wsgi import app as application
`

---

### 3. النشر على DigitalOcean

#### الخطوات:
1. إنشاء Droplet جديد (Ubuntu 20.04)
2. تثبيت المتطلبات:

`ash
# تحديث النظام
sudo apt update && sudo apt upgrade -y

# تثبيت Python و pip
sudo apt install python3 python3-pip python3-venv nginx -y

# إنشاء مستخدم للتطبيق
sudo adduser appuser

# نسخ الملفات
scp -r E:/publish/* appuser@your-server-ip:/home/appuser/app/

# تثبيت المتطلبات
cd /home/appuser/app
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# إعداد Gunicorn
sudo nano /etc/systemd/system/asset-management.service
`

---

### 4. النشر على AWS EC2

#### الخطوات:
1. إنشاء EC2 Instance
2. إعداد Security Groups (منافذ 80, 443, 22)
3. تثبيت المتطلبات وإعداد التطبيق

`ash
# الاتصال بالخادم
ssh -i your-key.pem ubuntu@your-ec2-ip

# تثبيت المتطلبات
sudo apt update
sudo apt install python3 python3-pip nginx -y

# نسخ الملفات ونشر التطبيق
`

---

### 5. النشر على Render.com

#### الخطوات:
1. ربط GitHub repository
2. إعداد Build Command: pip install -r requirements.txt
3. إعداد Start Command: gunicorn wsgi:app

---

### 6. النشر على Railway

#### الخطوات:
1. ربط GitHub repository
2. إضافة متغيرات البيئة
3. النشر التلقائي

---

## 🔧 إعدادات مهمة للنشر على الويب

### متغيرات البيئة المطلوبة:
`
SECRET_KEY=your-super-secret-key-for-production
DATABASE_URL=your-database-url
FLASK_ENV=production
FLASK_DEBUG=False
`

### إعدادات قاعدة البيانات:
- **SQLite**: للاختبار فقط
- **PostgreSQL**: للإنتاج (موصى به)
- **MySQL**: بديل جيد

### إعدادات الأمان:
- استخدام HTTPS
- تحديث SECRET_KEY
- إعداد CORS
- تفعيل Rate Limiting

## 📋 قائمة التحقق قبل النشر

### ✅ الملفات الأساسية
- [ ] app.py
- [ ] wsgi.py
- [ ] requirements.txt
- [ ] Procfile (للـ Heroku)
- [ ] runtime.txt (للـ Heroku)

### ✅ الإعدادات
- [ ] تحديث SECRET_KEY
- [ ] إعداد DATABASE_URL
- [ ] تعطيل DEBUG mode
- [ ] إعداد ALLOWED_HOSTS

### ✅ قاعدة البيانات
- [ ] إنشاء قاعدة بيانات الإنتاج
- [ ] تشغيل migrations
- [ ] إنشاء المستخدم الأول

### ✅ الأمان
- [ ] إعداد HTTPS
- [ ] تحديث كلمات المرور الافتراضية
- [ ] إعداد النسخ الاحتياطي

## 🚀 أسرع طريقة للنشر

### استخدام Heroku (5 دقائق):
1. إنشاء حساب Heroku
2. تثبيت Heroku CLI
3. تشغيل deploy_heroku.bat

### استخدام Railway (3 دقائق):
1. إنشاء حساب Railway
2. ربط GitHub
3. النشر التلقائي

## 📞 الدعم والمساعدة

### في حالة المشاكل:
1. راجع ملف TROUBLESHOOTING.md
2. تحقق من logs الخادم
3. تأكد من إعدادات قاعدة البيانات

### روابط مفيدة:
- [Heroku Documentation](https://devcenter.heroku.com/)
- [DigitalOcean Tutorials](https://www.digitalocean.com/community/tutorials)
- [AWS EC2 Guide](https://docs.aws.amazon.com/ec2/)

---

**ملاحظة:** اختر الطريقة التي تناسب خبرتك ومتطلباتك!
