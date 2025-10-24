# دليل النشر على الخوادم المختلفة

## 🌐 النشر على Apache (مع mod_wsgi)

### 1. تثبيت mod_wsgi
`ash
pip install mod_wsgi
`

### 2. إعداد Apache Virtual Host
`pache
<VirtualHost *:80>
    ServerName your-domain.com
    DocumentRoot E:/publish
    
    WSGIDaemonProcess asset_management python-path=E:/publish python-home=E:/publish/venv
    WSGIProcessGroup asset_management
    WSGIScriptAlias / E:/publish/wsgi.py
    
    <Directory E:/publish>
        WSGIApplicationGroup %{GLOBAL}
        Require all granted
    </Directory>
    
    Alias /static E:/publish/static
    <Directory E:/publish/static>
        Require all granted
    </Directory>
</VirtualHost>
`

## 🐳 النشر باستخدام Docker

### 1. بناء الصورة
`ash
docker build -t asset-management .
`

### 2. تشغيل الحاوية
`ash
docker run -d -p 5000:5000 --name asset-management-app asset-management
`

### 3. استخدام Docker Compose
`ash
docker-compose up -d
`

## ☁️ النشر على الخدمات السحابية

### Heroku
1. إنشاء ملف Procfile:
`
web: gunicorn wsgi:app
`

2. النشر:
`ash
heroku create your-app-name
git push heroku main
`

### AWS EC2
1. إنشاء instance جديد
2. تثبيت Python و pip
3. نسخ الملفات ونشر التطبيق
4. إعداد Nginx كـ reverse proxy

### DigitalOcean
1. إنشاء Droplet جديد
2. تثبيت المتطلبات
3. إعداد Gunicorn + Nginx
4. إعداد SSL certificate

## 🔒 إعدادات الأمان للإنتاج

### 1. تغيير المتغيرات الحساسة
`ash
# في ملف .env
SECRET_KEY=your-very-secure-secret-key-here
FLASK_DEBUG=False
FLASK_ENV=production
`

### 2. إعداد HTTPS
`
ginx
server {
    listen 443 ssl;
    ssl_certificate /path/to/certificate.crt;
    ssl_certificate_key /path/to/private.key;
    # باقي الإعدادات...
}
`

### 3. إعداد Firewall
`ash
# السماح فقط للمنافذ المطلوبة
ufw allow 22    # SSH
ufw allow 80    # HTTP
ufw allow 443   # HTTPS
ufw enable
`

## 📊 مراقبة الأداء

### 1. إعداد Logging
`python
# في gunicorn.conf.py
accesslog = '/var/log/asset_management/access.log'
errorlog = '/var/log/asset_management/error.log'
`

### 2. مراقبة الموارد
`ash
# تثبيت htop لمراقبة النظام
apt install htop

# مراقبة العمليات
htop
`

## 🔄 النسخ الاحتياطي التلقائي

### إعداد Cron Job
`ash
# إضافة إلى crontab
0 2 * * * /path/to/backup_script.sh
`

### سكريبت النسخ الاحتياطي
`ash
#!/bin/bash
DATE=
cp /path/to/asset_management.db /backups/db_backup_.db
tar -czf /backups/files_backup_.tar.gz /path/to/static/uploads
`

## 🚀 تحسين الأداء

### 1. إعداد Redis للتخزين المؤقت
`ash
pip install redis flask-caching
`

### 2. ضغط الملفات الثابتة
`
ginx
gzip on;
gzip_types text/css application/javascript image/svg+xml;
`

### 3. تحسين قاعدة البيانات
`sql
-- إضافة فهارس للجداول المهمة
CREATE INDEX idx_assets_status ON assets(status);
CREATE INDEX idx_tickets_created_at ON support_tickets(created_at);
`

---

للمزيد من التفاصيل، راجع الوثائق الرسمية لكل خدمة.
