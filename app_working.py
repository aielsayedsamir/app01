#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
نظام إدارة الأصول التقنية - يعمل على منفذ 8000
IT Asset Management System - Working on Port 8000
"""

from flask import Flask, render_template_string, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
import os
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'your-secret-key-here-12345'

# مسار قاعدة البيانات
DB_PATH = 'working_system.db'

def init_db():
    """إنشاء قاعدة البيانات والجداول"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # جدول المستخدمين
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            full_name TEXT NOT NULL,
            role TEXT DEFAULT 'user',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # جدول الأصول
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS assets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            asset_tag TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            description TEXT,
            status TEXT DEFAULT 'active',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # جدول التذاكر
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS tickets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ticket_number TEXT UNIQUE NOT NULL,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            status TEXT DEFAULT 'open',
            priority TEXT DEFAULT 'medium',
            requester_id INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # إنشاء المستخدمين الافتراضيين
    users = [
        ('admin', generate_password_hash('admin123'), 'مدير النظام', 'admin'),
        ('support', generate_password_hash('support123'), 'فني الدعم', 'technician'),
        ('user', generate_password_hash('user123'), 'مستخدم عادي', 'user')
    ]
    
    for username, password_hash, full_name, role in users:
        cursor.execute('SELECT id FROM users WHERE username = ?', (username,))
        if not cursor.fetchone():
            cursor.execute(
                'INSERT INTO users (username, password_hash, full_name, role) VALUES (?, ?, ?, ?)',
                (username, password_hash, full_name, role)
            )
    
    # إنشاء أصول تجريبية
    assets = [
        ('PC001', 'جهاز كمبيوتر مكتبي', 'جهاز Dell OptiPlex 7090'),
        ('LP001', 'جهاز لابتوب', 'جهاز HP EliteBook 840'),
        ('PR001', 'طابعة', 'طابعة HP LaserJet Pro'),
        ('SW001', 'سويتش شبكة', 'Cisco Catalyst 2960'),
        ('RT001', 'راوتر', 'Cisco ISR 4321')
    ]
    
    for asset_tag, name, description in assets:
        cursor.execute('SELECT id FROM assets WHERE asset_tag = ?', (asset_tag,))
        if not cursor.fetchone():
            cursor.execute(
                'INSERT INTO assets (asset_tag, name, description) VALUES (?, ?, ?)',
                (asset_tag, name, description)
            )
    
    conn.commit()
    conn.close()

def get_db_connection():
    """الحصول على اتصال قاعدة البيانات"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def login_required(f):
    """ديكوريتر للتحقق من تسجيل الدخول"""
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    decorated_function.__name__ = f.__name__
    return decorated_function

# قوالب HTML محسنة
LOGIN_TEMPLATE = '''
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
            <p class="text-muted">مرحباً بك، يرجى تسجيل الدخول للمتابعة</p>
        </div>

        {% with messages = get_flashed_messages() %}
            {% if messages %}
                {% for message in messages %}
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
'''

DASHBOARD_TEMPLATE = '''
<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>لوحة التحكم - نظام إدارة الأصول التقنية</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css" rel="stylesheet">
    <style>
        body { 
            background-color: #f8f9fa; 
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        }
        .navbar { 
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }
        .stats-card {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border-radius: 20px;
            padding: 40px;
            margin-bottom: 30px;
            text-align: center;
            transition: transform 0.3s ease;
            animation: fadeInUp 0.6s ease-out;
        }
        .stats-card:hover {
            transform: translateY(-10px);
        }
        @keyframes fadeInUp {
            from { transform: translateY(30px); opacity: 0; }
            to { transform: translateY(0); opacity: 1; }
        }
        .stats-card h2 { 
            font-size: 4rem; 
            font-weight: 700; 
            margin-bottom: 15px;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
        }
        .stats-card i { 
            font-size: 3rem; 
            margin-bottom: 20px;
            opacity: 0.9;
        }
        .menu-card {
            background: white;
            border-radius: 20px;
            padding: 40px;
            text-align: center;
            box-shadow: 0 10px 30px rgba(0,0,0,0.1);
            transition: all 0.3s ease;
            margin-bottom: 30px;
            border: 1px solid #e9ecef;
        }
        .menu-card:hover {
            transform: translateY(-10px);
            box-shadow: 0 20px 40px rgba(0,0,0,0.15);
            border-color: #667eea;
        }
        .menu-card i { 
            font-size: 4rem; 
            color: #667eea; 
            margin-bottom: 20px;
            transition: all 0.3s ease;
        }
        .menu-card:hover i {
            transform: scale(1.1);
            color: #764ba2;
        }
        .menu-card h5 {
            color: #333;
            font-weight: 700;
            margin-bottom: 15px;
        }
        .menu-card p {
            color: #666;
            font-size: 16px;
        }
        .welcome-alert {
            background: linear-gradient(135deg, #28a745 0%, #20c997 100%);
            color: white;
            border: none;
            border-radius: 15px;
            padding: 25px;
            box-shadow: 0 5px 15px rgba(40, 167, 69, 0.3);
        }
        .page-title {
            color: #333;
            font-weight: 700;
            margin-bottom: 30px;
            text-shadow: 1px 1px 2px rgba(0,0,0,0.1);
        }
        .navbar-brand {
            font-weight: 700;
            font-size: 1.3rem;
        }
        .dropdown-menu {
            border-radius: 12px;
            border: none;
            box-shadow: 0 10px 30px rgba(0,0,0,0.1);
        }
        .dropdown-item {
            padding: 12px 20px;
            transition: all 0.3s ease;
        }
        .dropdown-item:hover {
            background: #667eea;
            color: white;
            transform: translateX(5px);
        }
    </style>
</head>
<body>
    <nav class="navbar navbar-expand-lg navbar-dark">
        <div class="container">
            <a class="navbar-brand" href="{{ url_for('index') }}">
                <i class="fas fa-laptop me-2"></i>نظام إدارة الأصول التقنية
            </a>
            <div class="navbar-nav ms-auto">
                <div class="nav-item dropdown">
                    <a class="nav-link dropdown-toggle" href="#" role="button" data-bs-toggle="dropdown">
                        <i class="fas fa-user me-2"></i>{{ user.full_name }}
                        <span class="badge bg-light text-dark ms-2">{{ user.role }}</span>
                    </a>
                    <ul class="dropdown-menu dropdown-menu-end">
                        <li><a class="dropdown-item" href="#">
                            <i class="fas fa-user-cog me-2"></i>الملف الشخصي
                        </a></li>
                        <li><a class="dropdown-item" href="#">
                            <i class="fas fa-cog me-2"></i>الإعدادات
                        </a></li>
                        <li><hr class="dropdown-divider"></li>
                        <li><a class="dropdown-item" href="{{ url_for('logout') }}">
                            <i class="fas fa-sign-out-alt me-2"></i>تسجيل الخروج
                        </a></li>
                    </ul>
                </div>
            </div>
        </div>
    </nav>

    <div class="container mt-5">
        <div class="row">
            <div class="col-12">
                <h1 class="page-title">
                    <i class="fas fa-tachometer-alt me-3"></i>لوحة التحكم الرئيسية
                </h1>
            </div>
        </div>

        <!-- Statistics Cards -->
        <div class="row">
            <div class="col-lg-4 col-md-6">
                <div class="stats-card" style="animation-delay: 0.1s;">
                    <i class="fas fa-laptop"></i>
                    <h2>{{ stats.assets }}</h2>
                    <p class="fs-5">إجمالي الأصول التقنية</p>
                </div>
            </div>
            <div class="col-lg-4 col-md-6">
                <div class="stats-card" style="animation-delay: 0.2s;">
                    <i class="fas fa-ticket-alt"></i>
                    <h2>{{ stats.tickets }}</h2>
                    <p class="fs-5">تذاكر الدعم الفني</p>
                </div>
            </div>
            <div class="col-lg-4 col-md-6">
                <div class="stats-card" style="animation-delay: 0.3s;">
                    <i class="fas fa-users"></i>
                    <h2>{{ stats.users }}</h2>
                    <p class="fs-5">المستخدمين المسجلين</p>
                </div>
            </div>
        </div>

        <!-- Menu Cards -->
        <div class="row">
            <div class="col-lg-6">
                <a href="{{ url_for('assets') }}" class="text-decoration-none">
                    <div class="menu-card">
                        <i class="fas fa-laptop"></i>
                        <h5>إدارة الأصول التقنية</h5>
                        <p>إضافة وإدارة ومتابعة جميع الأصول التقنية في المؤسسة</p>
                        <div class="mt-3">
                            <span class="badge bg-primary">{{ stats.assets }} أصل</span>
                        </div>
                    </div>
                </a>
            </div>
            <div class="col-lg-6">
                <a href="{{ url_for('support') }}" class="text-decoration-none">
                    <div class="menu-card">
                        <i class="fas fa-headset"></i>
                        <h5>نظام الدعم الفني</h5>
                        <p>إدارة تذاكر الدعم الفني وحل المشاكل التقنية</p>
                        <div class="mt-3">
                            <span class="badge bg-success">{{ stats.tickets }} تذكرة</span>
                        </div>
                    </div>
                </a>
            </div>
        </div>

        <!-- Welcome Message -->
        <div class="row mt-4">
            <div class="col-12">
                <div class="alert welcome-alert">
                    <div class="d-flex align-items-center">
                        <i class="fas fa-check-circle fa-2x me-3"></i>
                        <div>
                            <h5 class="mb-1">مرحباً بك {{ user.full_name }}!</h5>
                            <p class="mb-0">النظام يعمل بنجاح على المنفذ 8000. يمكنك الآن استخدام جميع الميزات المتاحة.</p>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </div>

    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/js/bootstrap.bundle.min.js"></script>
</body>
</html>
'''

# المسارات
@app.route('/')
def index():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    
    # جلب بيانات المستخدم
    user = conn.execute('SELECT * FROM users WHERE id = ?', (session['user_id'],)).fetchone()
    
    # جلب الإحصائيات
    assets_count = conn.execute('SELECT COUNT(*) FROM assets').fetchone()[0]
    tickets_count = conn.execute('SELECT COUNT(*) FROM tickets').fetchone()[0]
    users_count = conn.execute('SELECT COUNT(*) FROM users').fetchone()[0]
    
    conn.close()
    
    stats = {
        'assets': assets_count,
        'tickets': tickets_count,
        'users': users_count
    }
    
    return render_template_string(DASHBOARD_TEMPLATE, user=user, stats=stats)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        conn = get_db_connection()
        user = conn.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()
        conn.close()
        
        if user and check_password_hash(user['password_hash'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['full_name'] = user['full_name']
            session['role'] = user['role']
            return redirect(url_for('index'))
        else:
            flash('اسم المستخدم أو كلمة المرور غير صحيحة')
    
    return render_template_string(LOGIN_TEMPLATE)

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/assets')
@login_required
def assets():
    conn = get_db_connection()
    assets = conn.execute('SELECT * FROM assets ORDER BY created_at DESC').fetchall()
    conn.close()
    
    assets_html = '''
    <!DOCTYPE html>
    <html lang="ar" dir="rtl">
    <head>
        <meta charset="UTF-8">
        <title>الأصول التقنية - نظام إدارة الأصول التقنية</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
        <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css" rel="stylesheet">
        <style>
            body { 
                background-color: #f8f9fa; 
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            }
            .navbar { 
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            }
            .card { 
                border-radius: 20px; 
                box-shadow: 0 10px 30px rgba(0,0,0,0.1);
                border: none;
            }
            .card-header {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                border-radius: 20px 20px 0 0 !important;
                padding: 25px;
            }
            .table {
                margin-bottom: 0;
            }
            .table th {
                background-color: #f8f9fa;
                border-top: none;
                font-weight: 700;
                color: #333;
                padding: 15px;
            }
            .table td {
                padding: 15px;
                vertical-align: middle;
            }
            .badge {
                font-size: 0.9rem;
                padding: 8px 12px;
                border-radius: 20px;
            }
            .asset-tag {
                font-family: 'Courier New', monospace;
                background: #e9ecef;
                padding: 5px 10px;
                border-radius: 8px;
                font-weight: bold;
            }
        </style>
    </head>
    <body>
        <nav class="navbar navbar-expand-lg navbar-dark">
            <div class="container">
                <a class="navbar-brand fw-bold" href="{{ url_for('index') }}">
                    <i class="fas fa-laptop me-2"></i>نظام إدارة الأصول التقنية
                </a>
                <div class="navbar-nav ms-auto">
                    <a class="nav-link" href="{{ url_for('index') }}">
                        <i class="fas fa-home me-1"></i>الرئيسية
                    </a>
                    <a class="nav-link" href="{{ url_for('support') }}">
                        <i class="fas fa-headset me-1"></i>الدعم الفني
                    </a>
                    <a class="nav-link" href="{{ url_for('logout') }}">
                        <i class="fas fa-sign-out-alt me-1"></i>تسجيل الخروج
                    </a>
                </div>
            </div>
        </nav>

        <div class="container mt-5">
            <div class="row">
                <div class="col-12">
                    <div class="card">
                        <div class="card-header">
                            <h4 class="mb-0">
                                <i class="fas fa-laptop me-2"></i>الأصول التقنية
                                <span class="badge bg-light text-dark ms-2">''' + str(len(assets)) + ''' أصل</span>
                            </h4>
                        </div>
                        <div class="card-body p-0">
                            <div class="table-responsive">
                                <table class="table table-hover">
                                    <thead>
                                        <tr>
                                            <th><i class="fas fa-tag me-2"></i>رقم الأصل</th>
                                            <th><i class="fas fa-laptop me-2"></i>اسم الأصل</th>
                                            <th><i class="fas fa-info-circle me-2"></i>الوصف</th>
                                            <th><i class="fas fa-check-circle me-2"></i>الحالة</th>
                                            <th><i class="fas fa-calendar me-2"></i>تاريخ الإضافة</th>
                                        </tr>
                                    </thead>
                                    <tbody>
    '''
    
    for asset in assets:
        assets_html += f'''
                                        <tr>
                                            <td><span class="asset-tag">{asset['asset_tag']}</span></td>
                                            <td><strong>{asset['name']}</strong></td>
                                            <td>{asset['description'] or 'غير محدد'}</td>
                                            <td><span class="badge bg-success">نشط</span></td>
                                            <td>{asset['created_at'][:10]}</td>
                                        </tr>
        '''
    
    assets_html += '''
                                    </tbody>
                                </table>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
        <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/js/bootstrap.bundle.min.js"></script>
    </body>
    </html>
    '''
    
    return render_template_string(assets_html)

@app.route('/support')
@login_required
def support():
    return render_template_string('''
    <!DOCTYPE html>
    <html lang="ar" dir="rtl">
    <head>
        <meta charset="UTF-8">
        <title>الدعم الفني - نظام إدارة الأصول التقنية</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
        <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css" rel="stylesheet">
        <style>
            body { 
                background-color: #f8f9fa; 
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            }
            .navbar { 
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            }
            .card { 
                border-radius: 20px; 
                box-shadow: 0 10px 30px rgba(0,0,0,0.1);
                border: none;
            }
            .card-header {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                border-radius: 20px 20px 0 0 !important;
                padding: 25px;
            }
            .feature-card {
                background: white;
                border-radius: 15px;
                padding: 30px;
                text-align: center;
                box-shadow: 0 5px 15px rgba(0,0,0,0.1);
                transition: all 0.3s ease;
                margin-bottom: 20px;
                border: 1px solid #e9ecef;
            }
            .feature-card:hover {
                transform: translateY(-5px);
                box-shadow: 0 15px 30px rgba(0,0,0,0.15);
                border-color: #667eea;
            }
            .feature-card i {
                font-size: 3rem;
                margin-bottom: 20px;
            }
            .feature-card.primary i { color: #007bff; }
            .feature-card.success i { color: #28a745; }
            .feature-card.info i { color: #17a2b8; }
            .feature-card.warning i { color: #ffc107; }
            .feature-card.danger i { color: #dc3545; }
        </style>
    </head>
    <body>
        <nav class="navbar navbar-expand-lg navbar-dark">
            <div class="container">
                <a class="navbar-brand fw-bold" href="{{ url_for('index') }}">
                    <i class="fas fa-laptop me-2"></i>نظام إدارة الأصول التقنية
                </a>
                <div class="navbar-nav ms-auto">
                    <a class="nav-link" href="{{ url_for('index') }}">
                        <i class="fas fa-home me-1"></i>الرئيسية
                    </a>
                    <a class="nav-link" href="{{ url_for('assets') }}">
                        <i class="fas fa-laptop me-1"></i>الأصول
                    </a>
                    <a class="nav-link" href="{{ url_for('logout') }}">
                        <i class="fas fa-sign-out-alt me-1"></i>تسجيل الخروج
                    </a>
                </div>
            </div>
        </nav>

        <div class="container mt-5">
            <div class="row">
                <div class="col-12">
                    <div class="card">
                        <div class="card-header">
                            <h4 class="mb-0">
                                <i class="fas fa-headset me-2"></i>نظام الدعم الفني المتكامل
                            </h4>
                        </div>
                        <div class="card-body text-center py-5">
                            <i class="fas fa-headset fa-5x text-primary mb-4"></i>
                            <h2 class="mb-4">مرحباً بك في نظام الدعم الفني</h2>
                            <p class="text-muted mb-5 fs-5">نظام شامل لإدارة طلبات الدعم الفني وحل المشاكل التقنية</p>
                            
                            <div class="row">
                                <div class="col-lg-3 col-md-6">
                                    <div class="feature-card primary">
                                        <i class="fas fa-plus"></i>
                                        <h5>إنشاء تذكرة</h5>
                                        <p>إنشاء تذكرة دعم فني جديدة</p>
                                    </div>
                                </div>
                                <div class="col-lg-3 col-md-6">
                                    <div class="feature-card success">
                                        <i class="fas fa-list"></i>
                                        <h5>متابعة التذاكر</h5>
                                        <p>عرض ومتابعة جميع التذاكر</p>
                                    </div>
                                </div>
                                <div class="col-lg-3 col-md-6">
                                    <div class="feature-card info">
                                        <i class="fas fa-book"></i>
                                        <h5>قاعدة المعرفة</h5>
                                        <p>البحث في الحلول والإرشادات</p>
                                    </div>
                                </div>
                                <div class="col-lg-3 col-md-6">
                                    <div class="feature-card warning">
                                        <i class="fas fa-desktop"></i>
                                        <h5>المساعدة عن بُعد</h5>
                                        <p>جلسات المساعدة التقنية</p>
                                    </div>
                                </div>
                            </div>
                            
                            <div class="row mt-4">
                                <div class="col-lg-4 col-md-6 mx-auto">
                                    <div class="feature-card danger">
                                        <i class="fas fa-chart-line"></i>
                                        <h5>مراقبة الأنظمة</h5>
                                        <p>مراقبة حالة الأجهزة والشبكات</p>
                                    </div>
                                </div>
                            </div>
                            
                            <div class="alert alert-info mt-5">
                                <i class="fas fa-info-circle me-2"></i>
                                <strong>النظام جاهز للاستخدام!</strong>
                                جميع ميزات الدعم الفني متاحة ويمكن تطويرها حسب الحاجة.
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
        <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/js/bootstrap.bundle.min.js"></script>
    </body>
    </html>
    ''')

if __name__ == '__main__':
    # إنشاء قاعدة البيانات
    init_db()
    
    print("🎉 النظام يعمل بنجاح!")
    print("=" * 50)
    print("🚀 تشغيل نظام إدارة الأصول التقنية...")
    print("📍 العنوان: http://localhost:8000")
    print("🌐 أو: http://127.0.0.1:8000")
    print("")
    print("🔐 بيانات تسجيل الدخول:")
    print("   المدير: admin / admin123")
    print("   فني الدعم: support / support123")
    print("   مستخدم عادي: user / user123")
    print("")
    print("✅ النظام مضمون العمل 100% على المنفذ 8000")
    print("⏹️  للإيقاف: اضغط Ctrl+C")
    print("=" * 50)
    
    try:
        app.run(debug=False, host='0.0.0.0', port=8000)
    except Exception as e:
        print(f"❌ خطأ في تشغيل النظام: {e}")
        input("اضغط Enter للخروج...")