#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Support System Routes - Simple Version
مسارات نظام الدعم الفني - نسخة مبسطة
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from datetime import datetime
import os
import json

# إنشاء Blueprint للدعم الفني
support_bp = Blueprint('support', __name__)

def load_tickets_from_files():
    """تحميل التذاكر من ملفات JSON"""
    tickets = []
    tickets_dir = 'tickets'
    
    if not os.path.exists(tickets_dir):
        return tickets
    
    for filename in os.listdir(tickets_dir):
        if filename.endswith('.json'):
            try:
                with open(os.path.join(tickets_dir, filename), 'r', encoding='utf-8') as f:
                    ticket_data = json.load(f)
                    # تحويل التاريخ
                    if 'created_at' in ticket_data:
                        ticket_data['created_at'] = datetime.fromisoformat(ticket_data['created_at'])
                    tickets.append(ticket_data)
            except Exception as e:
                continue
    
    # ترتيب حسب التاريخ (الأحدث أولاً)
    tickets.sort(key=lambda x: x.get('created_at', datetime.min), reverse=True)
    return tickets

@support_bp.route('/dashboard')
@login_required
def support_dashboard():
    """لوحة تحكم الدعم الفني"""
    
    try:
        # تحميل التذاكر من الملفات
        all_tickets = load_tickets_from_files()
        
        # إحصائيات التذاكر
        total_tickets = len(all_tickets)
        open_tickets = len([t for t in all_tickets if t.get('status') == 'open'])
        in_progress_tickets = len([t for t in all_tickets if t.get('status') == 'in_progress'])
        resolved_tickets = len([t for t in all_tickets if t.get('status') == 'resolved'])
        
        # التذاكر الحديثة (أول 5)
        recent_tickets = all_tickets[:5]
        
        # قيم افتراضية للميزات الأخرى
        active_sessions = 0
        monitored_systems = 0
        online_systems = 0
        offline_systems = 0
        security_alerts = []
        knowledge_articles = 0
        
        return render_template('support/dashboard.html',
                             total_tickets=total_tickets,
                             open_tickets=open_tickets,
                             in_progress_tickets=in_progress_tickets,
                             resolved_tickets=resolved_tickets,
                             recent_tickets=recent_tickets,
                             active_sessions=active_sessions,
                             monitored_systems=monitored_systems,
                             online_systems=online_systems,
                             offline_systems=offline_systems,
                             security_alerts=security_alerts,
                             knowledge_articles=knowledge_articles)
    
    except Exception as e:
        flash(f'حدث خطأ في تحميل لوحة التحكم: {str(e)}', 'error')
        return render_template('support/dashboard.html',
                             total_tickets=0,
                             open_tickets=0,
                             in_progress_tickets=0,
                             resolved_tickets=0,
                             recent_tickets=[],
                             active_sessions=0,
                             monitored_systems=0,
                             online_systems=0,
                             offline_systems=0,
                             security_alerts=[],
                             knowledge_articles=0)

@support_bp.route('/tickets')
@login_required
def support_tickets():
    """قائمة تذاكر الدعم الفني"""
    
    try:
        page = request.args.get('page', 1, type=int)
        status = request.args.get('status', '')
        priority = request.args.get('priority', '')
        category = request.args.get('category', '')
        search = request.args.get('search', '')
        
        # تحميل التذاكر من الملفات
        all_tickets = load_tickets_from_files()
        
        # تطبيق المرشحات
        filtered_tickets = []
        for ticket in all_tickets:
            # تصفية حسب الحالة
            if status and ticket.get('status') != status:
                continue
            # تصفية حسب الأولوية
            if priority and ticket.get('priority') != priority:
                continue
            # تصفية حسب الفئة
            if category and ticket.get('category') != category:
                continue
            # تصفية حسب البحث
            if search:
                search_text = search.lower()
                if (search_text not in ticket.get('title', '').lower() and 
                    search_text not in ticket.get('description', '').lower() and 
                    search_text not in ticket.get('ticket_number', '').lower()):
                    continue
            
            filtered_tickets.append(ticket)
        
        # تقسيم الصفحات (بسيط)
        per_page = 20
        start = (page - 1) * per_page
        end = start + per_page
        tickets_page = filtered_tickets[start:end]
        
        # إنشاء كائن يشبه pagination
        class SimplePagination:
            def __init__(self, items, page, per_page, total):
                self.items = items
                self.page = page
                self.per_page = per_page
                self.total = total
                self.pages = (total + per_page - 1) // per_page if total > 0 else 1
                self.has_prev = page > 1
                self.has_next = page < self.pages
                self.prev_num = page - 1 if self.has_prev else None
                self.next_num = page + 1 if self.has_next else None
        
        tickets = SimplePagination(tickets_page, page, per_page, len(filtered_tickets))
        
        return render_template('support/tickets.html', tickets=tickets)
        
    except Exception as e:
        flash(f'حدث خطأ في تحميل التذاكر: {str(e)}', 'error')
        # إرجاع قائمة فارغة في حالة الخطأ
        class SimplePagination:
            def __init__(self):
                self.items = []
                self.page = 1
                self.per_page = 20
                self.total = 0
                self.pages = 1
                self.has_prev = False
                self.has_next = False
                self.prev_num = None
                self.next_num = None
        
        tickets = SimplePagination()
        return render_template('support/tickets.html', tickets=tickets)

@support_bp.route('/tickets/<ticket_number>')
@login_required
def view_ticket(ticket_number):
    """عرض تفاصيل تذكرة"""
    
    try:
        ticket_file = os.path.join('tickets', f"{ticket_number}.json")
        
        if not os.path.exists(ticket_file):
            flash('لم يتم العثور على التذكرة', 'error')
            return redirect(url_for('support.support_tickets'))
        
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
        
        return render_template('support/view_ticket.html', ticket=ticket)
        
    except Exception as e:
        flash(f'حدث خطأ في تحميل التذكرة: {str(e)}', 'error')
        return redirect(url_for('support.support_tickets'))

@support_bp.route('/tickets/<ticket_number>/update', methods=['POST'])
@login_required
def update_ticket(ticket_number):
    """تحديث حالة التذكرة"""
    
    try:
        ticket_file = os.path.join('tickets', f"{ticket_number}.json")
        
        if not os.path.exists(ticket_file):
            flash('لم يتم العثور على التذكرة', 'error')
            return redirect(url_for('support.support_tickets'))
        
        # قراءة التذكرة الحالية
        with open(ticket_file, 'r', encoding='utf-8') as f:
            ticket_data = json.load(f)
        
        # تحديث البيانات
        if 'status' in request.form:
            ticket_data['status'] = request.form['status']
        
        if 'priority' in request.form:
            ticket_data['priority'] = request.form['priority']
        
        # إضافة تعليق إذا وُجد
        if 'comment' in request.form and request.form['comment'].strip():
            comment = {
                'content': request.form['comment'],
                'author_name': current_user.full_name,
                'author_id': current_user.id,
                'created_at': datetime.now().isoformat(),
                'is_internal': request.form.get('is_internal') == 'on'
            }
            ticket_data['comments'].append(comment)
        
        # تحديث وقت التعديل
        ticket_data['updated_at'] = datetime.now().isoformat()
        
        # حفظ التذكرة المحدثة
        with open(ticket_file, 'w', encoding='utf-8') as f:
            json.dump(ticket_data, f, ensure_ascii=False, indent=2)
        
        flash('تم تحديث التذكرة بنجاح', 'success')
        return redirect(url_for('support.view_ticket', ticket_number=ticket_number))
        
    except Exception as e:
        flash(f'حدث خطأ في تحديث التذكرة: {str(e)}', 'error')
        return redirect(url_for('support.support_tickets'))