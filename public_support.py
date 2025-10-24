#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
نظام الدعم الفني العام للموظفين
Public Support System for Employees
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from datetime import datetime
import uuid
import re

from models import db, Asset, User
import json
import os

# إنشاء Blueprint للدعم العام
public_support_bp = Blueprint('public_support', __name__, url_prefix='/public')

@public_support_bp.route('/support')
def public_support():
    """صفحة الدعم الفني العامة للموظفين"""
    
    # الحصول على الأصول المتاحة للاختيار
    assets = Asset.query.filter_by(status='active').all()
    
    return render_template('public/support_form.html', assets=assets)

@public_support_bp.route('/support/create', methods=['POST'])
def create_public_ticket():
    """إنشاء تذكرة دعم من الموظفين بدون تسجيل دخول"""
    
    try:
        # التحقق من صحة البيانات
        required_fields = ['full_name', 'email', 'phone', 'department', 'title', 'description']
        for field in required_fields:
            if not request.form.get(field):
                flash(f'حقل {field} مطلوب', 'error')
                return redirect(url_for('public_support.public_support'))
        
        # التحقق من صحة الإيميل
        email = request.form['email']
        if not re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', email):
            flash('يرجى إدخال إيميل صحيح', 'error')
            return redirect(url_for('public_support.public_support'))
        
        # إنشاء رقم تذكرة فريد
        ticket_number = f"PUB-{datetime.now().strftime('%Y%m%d')}-{str(uuid.uuid4())[:8].upper()}"
        
        # إنشاء مجلد التذاكر إذا لم يكن موجوداً
        tickets_dir = 'tickets'
        os.makedirs(tickets_dir, exist_ok=True)
        
        # إنشاء بيانات التذكرة
        ticket_data = {
            'ticket_number': ticket_number,
            'title': request.form['title'],
            'description': request.form['description'],
            'category': request.form.get('category', 'general'),
            'priority': request.form.get('priority', 'medium'),
            'status': 'open',
            'requester_name': request.form['full_name'],
            'requester_email': email,
            'requester_phone': request.form['phone'],
            'department': request.form['department'],
            'asset_id': request.form.get('asset_id') or None,
            'is_public': True,
            'created_at': datetime.now().isoformat(),
            'updated_at': datetime.now().isoformat(),
            'comments': []
        }
        
        # حفظ التذكرة في ملف JSON
        ticket_file = os.path.join(tickets_dir, f"{ticket_number}.json")
        with open(ticket_file, 'w', encoding='utf-8') as f:
            json.dump(ticket_data, f, ensure_ascii=False, indent=2)
        
        # إرسال رسالة نجاح مع رقم التذكرة
        flash(f'تم إنشاء التذكرة بنجاح. رقم التذكرة: {ticket_number}', 'success')
        return redirect(url_for('public_support.track_ticket', ticket_number=ticket_number))
        
    except Exception as e:
        flash('حدث خطأ أثناء إنشاء التذكرة. يرجى المحاولة مرة أخرى.', 'error')
        return redirect(url_for('public_support.public_support'))

@public_support_bp.route('/track')
def track_form():
    """صفحة تتبع التذاكر"""
    return render_template('public/track_form.html')

@public_support_bp.route('/track/<ticket_number>')
def track_ticket(ticket_number):
    """تتبع تذكرة معينة"""
    
    try:
        ticket_file = os.path.join('tickets', f"{ticket_number}.json")
        
        if not os.path.exists(ticket_file):
            flash('لم يتم العثور على التذكرة', 'error')
            return redirect(url_for('public_support.track_form'))
        
        with open(ticket_file, 'r', encoding='utf-8') as f:
            ticket_data = json.load(f)
        
        # تحويل البيانات إلى كائن يشبه النموذج
        class TicketObject:
            def __init__(self, data):
                for key, value in data.items():
                    setattr(self, key, value)
                # تحويل التاريخ
                if hasattr(self, 'created_at') and isinstance(self.created_at, str):
                    self.created_at = datetime.fromisoformat(self.created_at)
        
        ticket = TicketObject(ticket_data)
        
        return render_template('public/track_ticket.html', ticket=ticket)
        
    except Exception as e:
        flash('حدث خطأ أثناء تحميل التذكرة', 'error')
        return redirect(url_for('public_support.track_form'))

@public_support_bp.route('/track/search', methods=['POST'])
def search_ticket():
    """البحث عن تذكرة برقم التذكرة والإيميل"""
    
    ticket_number = request.form.get('ticket_number')
    email = request.form.get('email')
    
    if not ticket_number or not email:
        flash('يرجى إدخال رقم التذكرة والإيميل', 'error')
        return redirect(url_for('public_support.track_form'))
    
    try:
        ticket_file = os.path.join('tickets', f"{ticket_number}.json")
        
        if not os.path.exists(ticket_file):
            flash('لم يتم العثور على التذكرة. تأكد من رقم التذكرة والإيميل', 'error')
            return redirect(url_for('public_support.track_form'))
        
        with open(ticket_file, 'r', encoding='utf-8') as f:
            ticket_data = json.load(f)
        
        # التحقق من الإيميل
        if ticket_data.get('requester_email') != email:
            flash('لم يتم العثور على التذكرة. تأكد من رقم التذكرة والإيميل', 'error')
            return redirect(url_for('public_support.track_form'))
        
        return redirect(url_for('public_support.track_ticket', ticket_number=ticket_number))
        
    except Exception as e:
        flash('حدث خطأ أثناء البحث عن التذكرة', 'error')
        return redirect(url_for('public_support.track_form'))

@public_support_bp.route('/help')
def public_help():
    """صفحة المساعدة والأسئلة الشائعة"""
    
    # الأسئلة الشائعة
    faqs = [
        {
            'question': 'كيف أنشئ تذكرة دعم فني؟',
            'answer': 'اضغط على "طلب دعم فني" واملأ النموذج بالمعلومات المطلوبة.'
        },
        {
            'question': 'كيف أتابع حالة تذكرتي؟',
            'answer': 'استخدم رقم التذكرة والإيميل في صفحة "تتبع التذكرة".'
        },
        {
            'question': 'ما هي أولويات التذاكر؟',
            'answer': 'عالية: مشاكل تؤثر على العمل، متوسطة: مشاكل عادية، منخفضة: طلبات تحسين.'
        },
        {
            'question': 'كم يستغرق حل التذكرة؟',
            'answer': 'يعتمد على الأولوية: عالية (4 ساعات)، متوسطة (24 ساعة)، منخفضة (72 ساعة).'
        }
    ]
    
    return render_template('public/help.html', faqs=faqs)

@public_support_bp.route('/api/departments')
def get_departments():
    """API للحصول على قائمة الأقسام"""
    
    departments = [
        'إدارة تقنية المعلومات',
        'الموارد البشرية',
        'المالية والمحاسبة',
        'المبيعات والتسويق',
        'العمليات والإنتاج',
        'خدمة العملاء',
        'الإدارة العامة',
        'أخرى'
    ]
    
    return jsonify(departments)

@public_support_bp.route('/api/categories')
def get_categories():
    """API للحصول على فئات المشاكل"""
    
    categories = [
        {'id': 'hardware', 'name': 'مشاكل الأجهزة'},
        {'id': 'software', 'name': 'مشاكل البرامج'},
        {'id': 'network', 'name': 'مشاكل الشبكة'},
        {'id': 'email', 'name': 'مشاكل الإيميل'},
        {'id': 'printer', 'name': 'مشاكل الطابعات'},
        {'id': 'phone', 'name': 'مشاكل الهاتف'},
        {'id': 'access', 'name': 'مشاكل الوصول'},
        {'id': 'general', 'name': 'عام'}
    ]
    
    return jsonify(categories)