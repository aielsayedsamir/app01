#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
نظام إدارة الأصول التقنية - نسخة مبسطة
IT Asset Management System - Simple Version
"""

from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from flask_login import LoginManager, login_user, logout_user, login_required, current_user, UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import os

# إنشاء التطبيق
app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///simple_app.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# تهيئة قاعدة البيانات
db = SQLAlchemy(app)

# تهيئة نظام تسجيل الدخول
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = 'يرجى تسجيل الدخول للوصول إلى هذه الصفحة'

# النماذج البسيطة
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(120), nullable=False)
    full_name = db.Column(db.String(100), nullable=False)
    role = db.Column(db.String(20), default='user')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)

class Asset(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    asset_tag = db.Column(db.String(50), unique=True, nullable=False)
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    status = db.Column(db.String(20), default='active')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    created_by = db.Column(db.Integer, db.ForeignKey('user.id'))

class SupportTicket(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    ticket_number = db.Column(db.String(20), unique=True, nullable=False)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(20), default='open')
    priority = db.Column(db.String(20), default='medium')
    requester_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    @staticmethod
    def generate_ticket_number():
        import random
        return f"TK{random.randint(100000, 999999)}"

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# المسارات الأساسية
@app.route('/')
def index():
    if not current_user.is_authenticated:
        return redirect(url_for('login'))
    
    # إحصائيات بسيطة
    total_assets = Asset.query.count()
    total_tickets = SupportTicket.query.count()
    total_users = User.query.count()
    
    return render_template('simple_dashboard.html',
                         total_assets=total_assets,
                         total_tickets=total_tickets,
                         total_users=total_users)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = User.query.filter_by(username=username).first()
        
        if user and check_password_hash(user.password_hash, password):
            login_user(user)
            return redirect(url_for('index'))
        else:
            flash('اسم المستخدم أو كلمة المرور غير صحيحة', 'error')
    
    return render_template('simple_login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/assets')
@login_required
def assets():
    assets = Asset.query.all()
    return render_template('simple_assets.html', assets=assets)

@app.route('/support')
@login_required
def support():
    tickets = SupportTicket.query.all()
    return render_template('simple_support.html', tickets=tickets)

@app.route('/support/create', methods=['GET', 'POST'])
@login_required
def create_ticket():
    if request.method == 'POST':
        ticket = SupportTicket(
            ticket_number=SupportTicket.generate_ticket_number(),
            title=request.form['title'],
            description=request.form['description'],
            priority=request.form.get('priority', 'medium'),
            requester_id=current_user.id
        )
        db.session.add(ticket)
        db.session.commit()
        flash('تم إنشاء التذكرة بنجاح', 'success')
        return redirect(url_for('support'))
    
    return render_template('simple_create_ticket.html')

# معالج الأخطاء
@app.errorhandler(500)
def internal_error(error):
    db.session.rollback()
    return render_template('simple_error.html', error="خطأ داخلي في الخادم"), 500

@app.errorhandler(404)
def not_found_error(error):
    return render_template('simple_error.html', error="الصفحة غير موجودة"), 404

if __name__ == '__main__':
    with app.app_context():
        # إنشاء الجداول
        db.create_all()
        
        # إنشاء مستخدم افتراضي
        if not User.query.first():
            admin = User(
                username='admin',
                email='admin@company.com',
                password_hash=generate_password_hash('admin123'),
                full_name='مدير النظام',
                role='admin'
            )
            
            support_user = User(
                username='support',
                email='support@company.com',
                password_hash=generate_password_hash('support123'),
                full_name='فني الدعم',
                role='technician'
            )
            
            regular_user = User(
                username='user',
                email='user@company.com',
                password_hash=generate_password_hash('user123'),
                full_name='مستخدم عادي',
                role='user'
            )
            
            db.session.add(admin)
            db.session.add(support_user)
            db.session.add(regular_user)
            
            # إضافة بعض الأصول التجريبية
            assets = [
                Asset(asset_tag='PC001', name='جهاز كمبيوتر مكتبي', description='جهاز Dell OptiPlex', created_by=1),
                Asset(asset_tag='LP001', name='جهاز لابتوب', description='جهاز HP EliteBook', created_by=1),
                Asset(asset_tag='PR001', name='طابعة', description='طابعة HP LaserJet', created_by=1)
            ]
            
            for asset in assets:
                db.session.add(asset)
            
            db.session.commit()
            print("✅ تم إنشاء البيانات الافتراضية")
    
    print("🚀 تشغيل النظام المبسط...")
    print("📍 العنوان: http://localhost:5000")
    print("🔐 المدير: admin / admin123")
    print("🔧 فني الدعم: support / support123")
    print("👥 مستخدم عادي: user / user123")
    
    app.run(debug=True, host='0.0.0.0', port=5000)