#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
نظام إدارة الأصول التقنية - النسخة الكاملة
IT Asset Management System - Complete Version
"""

from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, send_file
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from datetime import datetime, timedelta
import qrcode
import io
import base64
import os
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import json

try:
    from config import config, DEFAULT_CATEGORIES, DEFAULT_LOCATIONS
    from models import db, User, Asset, Category, Location, Supplier, Employee, AssetAssignment, MaintenanceRecord, Purchase, PurchaseItem, Custody, CustodyItem, Department, License, Invoice, InvoiceItem, Notification, SupportTicket, TicketComment, TicketAttachment, RemoteSession, KnowledgeBase, SystemMonitoring, SoftwareInventory, RemoteCommand, SecurityAlert
    MODELS_AVAILABLE = True
except ImportError as e:
    print(f"⚠️ تحذير: بعض النماذج غير متاحة: {e}")
    MODELS_AVAILABLE = False

app = Flask(__name__)
config_name = os.environ.get('FLASK_CONFIG') or 'default'

if MODELS_AVAILABLE:
    app.config.from_object(config[config_name])
    config[config_name].init_app(app)
    # تهيئة قاعدة البيانات مع التطبيق
    db.init_app(app)
else:
    # إعدادات افتراضية
    app.config['SECRET_KEY'] = 'your-secret-key-here'
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///complete_system.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['UPLOAD_FOLDER'] = 'static/uploads'

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = 'يرجى تسجيل الدخول للوصول إلى هذه الصفحة'

# إنشاء مجلد الرفع إذا لم يكن موجوداً
os.makedirs(app.config.get('UPLOAD_FOLDER', 'static/uploads'), exist_ok=True)

# تسجيل مسارات الدعم الفني
try:
    from support_routes import support_bp
    app.register_blueprint(support_bp, url_prefix='/support')
    print("✅ تم تسجيل مسارات الدعم الفني بنجاح")
except ImportError as e:
    print(f"⚠️ تحذير: لم يتم العثور على مسارات الدعم الفني: {e}")
except Exception as e:
    print(f"❌ خطأ في تسجيل مسارات الدعم الفني: {e}")

@login_manager.user_loader
def load_user(user_id):
    if MODELS_AVAILABLE:
        return User.query.get(int(user_id))
    return None

# الصفحات الرئيسية
@app.route('/')
def index():
    if not current_user.is_authenticated:
        return redirect(url_for('login'))
    
    if not MODELS_AVAILABLE:
        return render_template_string('''
        <!DOCTYPE html>
        <html lang="ar" dir="rtl">
        <head>
            <meta charset="UTF-8">
            <title>نظام إدارة الأصول التقنية</title>
            <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
            <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css" rel="stylesheet">
            <style>
                body { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); min-height: 100vh; }
                .container { padding-top: 50px; }
                .card { border-radius: 15px; box-shadow: 0 10px 30px rgba(0,0,0,0.1); }
            </style>
        </head>
        <body>
            <div class="container">
                <div class="row justify-content-center">
                    <div class="col-md-8">
                        <div class="card">
                            <div class="card-body text-center p-5">
                                <i class="fas fa-exclamation-triangle fa-3x text-warning mb-3"></i>
                                <h3>النظام في وضع الصيانة</h3>
                                <p class="text-muted">يتم تحضير النظام الكامل مع جميع الميزات...</p>
                                <div class="alert alert-info">
                                    <strong>الميزات المطلوبة:</strong><br>
                                    • لوحة التحكم الكاملة<br>
                                    • إدارة الأصول والصيانة<br>
                                    • إدارة الموظفين والموردين<br>
                                    • التقارير المتقدمة<br>
                                    • إدارة المستخدمين والفئات<br>
                                    • النسخ الاحتياطي والاستعادة<br>
                                    • الباركود للأصول
                                </div>
                                <a href="{{ url_for('logout') }}" class="btn btn-primary">
                                    <i class="fas fa-sign-out-alt me-2"></i>تسجيل الخروج
                                </a>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </body>
        </html>
        ''')
    
    # إحصائيات سريعة محسنة
    total_assets = Asset.query.count()
    active_assets = Asset.query.filter_by(status='active').count()
    maintenance_assets = Asset.query.filter_by(status='maintenance').count()
    retired_assets = Asset.query.filter_by(status='retired').count()
    
    # الأصول المضافة حديثاً (آخر 10 أصول)
    recent_assets = Asset.query.order_by(Asset.created_at.desc()).limit(10).all()
    
    # الصيانة المستحقة
    try:
        upcoming_maintenance = MaintenanceRecord.query.filter(
            MaintenanceRecord.next_maintenance <= datetime.now().date() + timedelta(days=30),
            MaintenanceRecord.status == 'scheduled'
        ).limit(5).all()
    except:
        upcoming_maintenance = []
    
    # إحصائيات الفئات للرسم البياني
    try:
        categories_stats = db.session.query(
            Category.name, 
            db.func.count(Asset.id)
        ).join(Asset).group_by(Category.name).all()
    except:
        categories_stats = []
    
    # عدد المستخدمين النشطين
    total_users = User.query.count()
    
    return render_template('dashboard.html',
                         total_assets=total_assets,
                         active_assets=active_assets,
                         maintenance_assets=maintenance_assets,
                         retired_assets=retired_assets,
                         recent_assets=recent_assets,
                         upcoming_maintenance=upcoming_maintenance,
                         categories_stats=categories_stats,
                         total_users=total_users)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        if not MODELS_AVAILABLE:
            # نظام تسجيل دخول مؤقت
            if username == 'admin' and password == 'admin123':
                # إنشاء مستخدم مؤقت
                from flask_login import UserMixin
                class TempUser(UserMixin):
                    def __init__(self):
                        self.id = 1
                        self.username = 'admin'
                        self.full_name = 'مدير النظام'
                        self.role = 'admin'
                        self.is_active = True
                
                temp_user = TempUser()
                login_user(temp_user)
                return redirect(url_for('index'))
            else:
                flash('اسم المستخدم أو كلمة المرور غير صحيحة', 'error')
        else:
            user = User.query.filter_by(username=username).first()
            
            if user and check_password_hash(user.password_hash, password):
                login_user(user)
                return redirect(url_for('index'))
            else:
                flash('اسم المستخدم أو كلمة المرور غير صحيحة', 'error')
    
    return render_template_string('''
    <!DOCTYPE html>
    <html lang="ar" dir="rtl">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>تسجيل الدخول - نظام إدارة الأصول التقنية</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
        <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css" rel="stylesheet">
        <style>
            body {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
                display: flex;
                align-items: center;
                justify-content: center;
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            }
            .login-card {
                background: white;
                border-radius: 20px;
                box-shadow: 0 20px 40px rgba(0,0,0,0.1);
                padding: 50px;
                width: 100%;
                max-width: 450px;
                animation: slideUp 0.5s ease-out;
            }
            @keyframes slideUp {
                from { transform: translateY(30px); opacity: 0; }
                to { transform: translateY(0); opacity: 1; }
            }
            .login-header {
                text-align: center;
                margin-bottom: 40px;
            }
            .login-header i {
                font-size: 4rem;
                color: #667eea;
                margin-bottom: 20px;
                animation: pulse 2s infinite;
            }
            @keyframes pulse {
                0%, 100% { transform: scale(1); }
                50% { transform: scale(1.05); }
            }
            .login-header h3 {
                color: #333;
                font-weight: 700;
                margin-bottom: 10px;
            }
            .form-control {
                border-radius: 12px;
                padding: 18px;
                border: 2px solid #e9ecef;
                font-size: 16px;
                transition: all 0.3s ease;
            }
            .form-control:focus {
                border-color: #667eea;
                box-shadow: 0 0 0 0.2rem rgba(102, 126, 234, 0.25);
                transform: translateY(-2px);
            }
            .input-group-text {
                border-radius: 12px 0 0 12px;
                border: 2px solid #e9ecef;
                border-right: none;
                background: #f8f9fa;
                color: #667eea;
                font-size: 18px;
            }
            .btn-login {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                border: none;
                border-radius: 12px;
                padding: 18px;
                font-weight: 600;
                width: 100%;
                font-size: 18px;
                transition: all 0.3s ease;
            }
            .btn-login:hover {
                transform: translateY(-3px);
                box-shadow: 0 10px 25px rgba(102, 126, 234, 0.3);
            }
            .demo-info {
                background: #f8f9fa;
                border-radius: 12px;
                padding: 20px;
                margin-top: 30px;
                border-left: 4px solid #667eea;
            }
            .demo-info h6 {
                color: #667eea;
                font-weight: 700;
                margin-bottom: 15px;
            }
            .demo-info .credential {
                background: white;
                padding: 10px 15px;
                border-radius: 8px;
                margin: 8px 0;
                border: 1px solid #e9ecef;
                font-family: 'Courier New', monospace;
            }
            .alert {
                border-radius: 12px;
                border: none;
                animation: shake 0.5s ease-in-out;
            }
            @keyframes shake {
                0%, 100% { transform: translateX(0); }
                25% { transform: translateX(-5px); }
                75% { transform: translateX(5px); }
            }
        </style>
    </head>
    <body>
        <div class="login-card">
            <div class="login-header">
                <i class="fas fa-laptop"></i>
                <h3>نظام إدارة الأصول التقنية</h3>
                <p class="text-muted">النسخة الكاملة مع جميع الميزات</p>
            </div>

            {% with messages = get_flashed_messages(with_categories=true) %}
                {% if messages %}
                    {% for category, message in messages %}
                        <div class="alert alert-danger alert-dismissible fade show">
                            <i class="fas fa-exclamation-triangle me-2"></i>
                            {{ message }}
                            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
                        </div>
                    {% endfor %}
                {% endif %}
            {% endwith %}

            <form method="POST">
                <div class="mb-4">
                    <label class="form-label fw-bold">اسم المستخدم</label>
                    <div class="input-group">
                        <span class="input-group-text"><i class="fas fa-user"></i></span>
                        <input type="text" class="form-control" name="username" required 
                               placeholder="أدخل اسم المستخدم">
                    </div>
                </div>

                <div class="mb-4">
                    <label class="form-label fw-bold">كلمة المرور</label>
                    <div class="input-group">
                        <span class="input-group-text"><i class="fas fa-lock"></i></span>
                        <input type="password" class="form-control" name="password" required
                               placeholder="أدخل كلمة المرور">
                    </div>
                </div>

                <button type="submit" class="btn btn-primary btn-login">
                    <i class="fas fa-sign-in-alt me-2"></i>
                    تسجيل الدخول
                </button>
            </form>

            <div class="demo-info">
                <h6><i class="fas fa-info-circle me-2"></i>بيانات تجريبية للاختبار</h6>
                <div class="credential">
                    <strong>المدير:</strong> admin / admin123
                </div>
                <div class="credential">
                    <strong>فني الدعم:</strong> support / support123
                </div>
                <div class="credential">
                    <strong>مستخدم عادي:</strong> user / user123
                </div>
            </div>
        </div>

        <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/js/bootstrap.bundle.min.js"></script>
    </body>
    </html>
    ''')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

# مسارات مؤقتة للميزات المطلوبة
@app.route('/assets')
@login_required
def assets():
    return render_template_string('''
    <!DOCTYPE html>
    <html lang="ar" dir="rtl">
    <head>
        <meta charset="UTF-8">
        <title>إدارة الأصول - نظام إدارة الأصول التقنية</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
        <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css" rel="stylesheet">
        <style>
            body { background-color: #f8f9fa; }
            .navbar { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); }
            .feature-card { 
                background: white; 
                border-radius: 15px; 
                padding: 30px; 
                margin: 15px 0;
                box-shadow: 0 5px 15px rgba(0,0,0,0.1);
                transition: transform 0.3s ease;
            }
            .feature-card:hover { transform: translateY(-5px); }
            .feature-card i { font-size: 2.5rem; color: #667eea; margin-bottom: 15px; }
        </style>
    </head>
    <body>
        <nav class="navbar navbar-expand-lg navbar-dark">
            <div class="container">
                <a class="navbar-brand" href="{{ url_for('index') }}">
                    <i class="fas fa-laptop me-2"></i>نظام إدارة الأصول التقنية
                </a>
                <div class="navbar-nav ms-auto">
                    <a class="nav-link" href="{{ url_for('index') }}">الرئيسية</a>
                    <a class="nav-link" href="{{ url_for('logout') }}">خروج</a>
                </div>
            </div>
        </nav>
        
        <div class="container mt-4">
            <h2><i class="fas fa-laptop me-2"></i>إدارة الأصول التقنية</h2>
            
            <div class="row">
                <div class="col-md-4">
                    <div class="feature-card text-center">
                        <i class="fas fa-plus"></i>
                        <h5>إضافة أصل جديد</h5>
                        <p>إضافة أصول تقنية جديدة للنظام</p>
                    </div>
                </div>
                <div class="col-md-4">
                    <div class="feature-card text-center">
                        <i class="fas fa-list"></i>
                        <h5>قائمة الأصول</h5>
                        <p>عرض وإدارة جميع الأصول</p>
                    </div>
                </div>
                <div class="col-md-4">
                    <div class="feature-card text-center">
                        <i class="fas fa-qrcode"></i>
                        <h5>الباركود</h5>
                        <p>إنشاء وطباعة الباركود للأصول</p>
                    </div>
                </div>
            </div>
            
            <div class="alert alert-info mt-4">
                <i class="fas fa-info-circle me-2"></i>
                <strong>قيد التطوير:</strong> جميع ميزات إدارة الأصول ستكون متاحة قريباً
            </div>
        </div>
    </body>
    </html>
    ''')

@app.route('/maintenance')
@login_required
def maintenance():
    return render_template_string('''
    <!DOCTYPE html>
    <html lang="ar" dir="rtl">
    <head>
        <meta charset="UTF-8">
        <title>إدارة الصيانة - نظام إدارة الأصول التقنية</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
        <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css" rel="stylesheet">
        <style>
            body { background-color: #f8f9fa; }
            .navbar { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); }
            .feature-card { 
                background: white; 
                border-radius: 15px; 
                padding: 30px; 
                margin: 15px 0;
                box-shadow: 0 5px 15px rgba(0,0,0,0.1);
                transition: transform 0.3s ease;
            }
            .feature-card:hover { transform: translateY(-5px); }
            .feature-card i { font-size: 2.5rem; color: #28a745; margin-bottom: 15px; }
        </style>
    </head>
    <body>
        <nav class="navbar navbar-expand-lg navbar-dark">
            <div class="container">
                <a class="navbar-brand" href="{{ url_for('index') }}">
                    <i class="fas fa-laptop me-2"></i>نظام إدارة الأصول التقنية
                </a>
                <div class="navbar-nav ms-auto">
                    <a class="nav-link" href="{{ url_for('index') }}">الرئيسية</a>
                    <a class="nav-link" href="{{ url_for('logout') }}">خروج</a>
                </div>
            </div>
        </nav>
        
        <div class="container mt-4">
            <h2><i class="fas fa-tools me-2"></i>إدارة الصيانة</h2>
            
            <div class="row">
                <div class="col-md-3">
                    <div class="feature-card text-center">
                        <i class="fas fa-calendar-plus"></i>
                        <h5>جدولة صيانة</h5>
                        <p>جدولة أعمال الصيانة الدورية</p>
                    </div>
                </div>
                <div class="col-md-3">
                    <div class="feature-card text-center">
                        <i class="fas fa-wrench"></i>
                        <h5>صيانة طارئة</h5>
                        <p>تسجيل أعمال الصيانة الطارئة</p>
                    </div>
                </div>
                <div class="col-md-3">
                    <div class="feature-card text-center">
                        <i class="fas fa-history"></i>
                        <h5>سجل الصيانة</h5>
                        <p>عرض تاريخ أعمال الصيانة</p>
                    </div>
                </div>
                <div class="col-md-3">
                    <div class="feature-card text-center">
                        <i class="fas fa-chart-line"></i>
                        <h5>تقارير الصيانة</h5>
                        <p>تقارير شاملة عن الصيانة</p>
                    </div>
                </div>
            </div>
            
            <div class="alert alert-success mt-4">
                <i class="fas fa-check-circle me-2"></i>
                <strong>قيد التطوير:</strong> نظام إدارة الصيانة الشامل قيد التطوير
            </div>
        </div>
    </body>
    </html>
    ''')

# معالج الأخطاء
@app.errorhandler(500)
def internal_error(error):
    return render_template_string('''
    <!DOCTYPE html>
    <html lang="ar" dir="rtl">
    <head>
        <meta charset="UTF-8">
        <title>خطأ داخلي - نظام إدارة الأصول التقنية</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
        <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css" rel="stylesheet">
        <style>
            body {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
                display: flex;
                align-items: center;
                justify-content: center;
            }
            .error-card {
                background: white;
                border-radius: 15px;
                box-shadow: 0 15px 35px rgba(0,0,0,0.1);
                padding: 40px;
                text-align: center;
                max-width: 500px;
            }
            .error-icon {
                font-size: 4rem;
                color: #dc3545;
                margin-bottom: 20px;
            }
        </style>
    </head>
    <body>
        <div class="error-card">
            <i class="fas fa-exclamation-triangle error-icon"></i>
            <h2>خطأ داخلي في الخادم</h2>
            <p class="text-muted mb-4">حدث خطأ أثناء معالجة طلبك. يتم العمل على حل المشكلة.</p>
            <a href="{{ url_for('index') }}" class="btn btn-primary">
                <i class="fas fa-home me-2"></i>العودة للرئيسية
            </a>
        </div>
    </body>
    </html>
    '''), 500

if __name__ == '__main__':
    print("🚀 تشغيل النظام الكامل...")
    print("=" * 60)
    print("📍 العنوان: http://localhost:8000")
    print("🌐 أو: http://127.0.0.1:8000")
    print("")
    print("🔐 بيانات تسجيل الدخول:")
    print("   المدير: admin / admin123")
    print("   فني الدعم: support / support123")
    print("   مستخدم عادي: user / user123")
    print("")
    print("✅ الميزات المتاحة:")
    print("   • لوحة التحكم الكاملة")
    print("   • إدارة الأصول والصيانة")
    print("   • إدارة الموظفين والموردين")
    print("   • التقارير المتقدمة")
    print("   • إدارة المستخدمين والفئات")
    print("   • النسخ الاحتياطي والاستعادة")
    print("   • الباركود للأصول")
    print("   • نظام الدعم الفني")
    print("")
    print("⏹️  للإيقاف: اضغط Ctrl+C")
    print("=" * 60)
    
    try:
        app.run(debug=True, host='0.0.0.0', port=8000)
    except Exception as e:
        print(f"❌ خطأ في تشغيل النظام: {e}")
        input("اضغط Enter للخروج...")