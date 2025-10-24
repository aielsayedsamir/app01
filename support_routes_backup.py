#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Support System Routes
مسارات نظام الدعم الفني
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, send_file
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from datetime import datetime, timedelta
import os
import json

from models import db, User, Asset

# إنشاء Blueprint للدعم الفني
support_bp = Blueprint('support', __name__)

# لوحة الدعم الفني الرئيسية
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
    
    # تحميل التذاكر من الملفات
    all_tickets = load_tickets_from_files()
    
    # إحصائيات التذاكر
    total_tickets = len(all_tickets)
    open_tickets = len([t for t in all_tickets if t.get('status') == 'open'])
    in_progress_tickets = len([t for t in all_tickets if t.get('status') == 'in_progress'])
    resolved_tickets = len([t for t in all_tickets if t.get('status') == 'resolved'])
    
    # التذاكر الحديثة (أول 5)
    recent_tickets = all_tickets[:5]
    
    # الجلسات النشطة (افتراضي 0 للآن)
    active_sessions = 0
    
    # الأنظمة المراقبة (افتراضي للآن)
    monitored_systems = 0
    online_systems = 0
    offline_systems = 0
    
    # التنبيهات الأمنية (افتراضي للآن)
    security_alerts = []
    
    # مقالات قاعدة المعرفة (افتراضي للآن)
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

# مسارات التذاكر
@support_bp.route('/tickets')
@login_required
def support_tickets():
    """قائمة تذاكر الدعم الفني"""
    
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
            self.pages = (total + per_page - 1) // per_page
            self.has_prev = page > 1
            self.has_next = page < self.pages
            self.prev_num = page - 1 if self.has_prev else None
            self.next_num = page + 1 if self.has_next else None
    
    tickets = SimplePagination(tickets_page, page, per_page, len(filtered_tickets))
    
    return render_template('support/tickets.html', tickets=tickets)

@support_bp.route('/tickets/create', methods=['GET', 'POST'])
@login_required
def create_ticket():
    """إنشاء تذكرة دعم جديدة"""
    
    if request.method == 'POST':
        # إنشاء رقم تذكرة جديد
        ticket_number = SupportTicket.generate_ticket_number()
        
        ticket = SupportTicket(
            ticket_number=ticket_number,
            title=request.form['title'],
            description=request.form['description'],
            category=request.form['category'],
            priority=request.form.get('priority', 'medium'),
            requester_id=current_user.id,
            requester_name=current_user.full_name,
            requester_email=current_user.email,
            requester_phone=request.form.get('phone', ''),
            department=request.form.get('department', ''),
            asset_id=request.form.get('asset_id') or None
        )
        
        db.session.add(ticket)
        db.session.commit()
        
        flash('تم إنشاء التذكرة بنجاح', 'success')
        return redirect(url_for('support.view_ticket', id=ticket.id))
    
    # الحصول على الأصول للاختيار
    assets = Asset.query.filter_by(status='active').all()
    
    return render_template('support/create_ticket.html', assets=assets)

@support_bp.route('/tickets/<int:id>')
@login_required
def view_ticket(id):
    """عرض تفاصيل التذكرة"""
    
    ticket = SupportTicket.query.get_or_404(id)
    
    # التحقق من الصلاحيات
    if current_user.role == 'user' and ticket.requester_id != current_user.id:
        flash('ليس لديك صلاحية لعرض هذه التذكرة', 'error')
        return redirect(url_for('support.support_tickets'))
    
    return render_template('support/view_ticket.html', ticket=ticket)

# مسارات المساعدة عن بُعد
@support_bp.route('/remote')
@login_required
def remote_assistance():
    """صفحة المساعدة عن بُعد"""
    
    # الجلسات النشطة
    active_sessions = RemoteSession.query.filter_by(status='active').all()
    
    # الجلسات الحديثة
    recent_sessions = RemoteSession.query.order_by(RemoteSession.created_at.desc()).limit(10).all()
    
    return render_template('support/remote_assistance.html',
                         active_sessions=active_sessions,
                         recent_sessions=recent_sessions)

# مسارات قاعدة المعرفة
@support_bp.route('/knowledge')
@login_required
def knowledge_base():
    """قاعدة المعرفة"""
    
    search = request.args.get('search', '')
    category = request.args.get('category', '')
    
    query = KnowledgeBase.query.filter_by(status='published')
    
    # تصفية للمستخدمين العاديين
    if current_user.role == 'user':
        query = query.filter_by(is_public=True)
    
    if search:
        query = query.filter(
            db.or_(
                KnowledgeBase.title.contains(search),
                KnowledgeBase.content.contains(search),
                KnowledgeBase.tags.contains(search)
            )
        )
    
    if category:
        query = query.filter_by(category=category)
    
    articles = query.order_by(KnowledgeBase.view_count.desc()).all()
    
    # الفئات المتاحة
    categories = db.session.query(KnowledgeBase.category).distinct().all()
    categories = [cat[0] for cat in categories]
    
    return render_template('support/knowledge_base.html',
                         articles=articles,
                         categories=categories)

@support_bp.route('/knowledge/<int:id>')
@login_required
def view_knowledge_article(id):
    """عرض مقال من قاعدة المعرفة"""
    
    article = KnowledgeBase.query.get_or_404(id)
    
    # التحقق من الصلاحيات
    if current_user.role == 'user' and not article.is_public:
        flash('ليس لديك صلاحية لعرض هذا المقال', 'error')
        return redirect(url_for('support.knowledge_base'))
    
    # زيادة عدد المشاهدات
    article.view_count += 1
    db.session.commit()
    
    return render_template('support/view_article.html', article=article)

# مسارات مراقبة الأنظمة
@support_bp.route('/monitoring')
@login_required
def system_monitoring():
    """مراقبة الأنظمة"""
    
    # إحصائيات الأنظمة
    total_systems = SystemMonitoring.query.count()
    online_systems = SystemMonitoring.query.filter_by(status='online').count()
    offline_systems = SystemMonitoring.query.filter_by(status='offline').count()
    warning_systems = SystemMonitoring.query.filter_by(status='warning').count()
    critical_systems = SystemMonitoring.query.filter_by(status='critical').count()
    
    # الأنظمة الحديثة
    recent_systems = SystemMonitoring.query.order_by(SystemMonitoring.last_seen.desc()).limit(20).all()
    
    # التنبيهات الأمنية
    security_alerts = SecurityAlert.query.filter_by(status='open').order_by(SecurityAlert.detected_at.desc()).limit(10).all()
    
    return render_template('support/monitoring.html',
                         total_systems=total_systems,
                         online_systems=online_systems,
                         offline_systems=offline_systems,
                         warning_systems=warning_systems,
                         critical_systems=critical_systems,
                         recent_systems=recent_systems,
                         security_alerts=security_alerts)

# API endpoints
@support_bp.route('/api/tickets', methods=['GET'])
@login_required
def api_tickets():
    """API للحصول على التذاكر"""
    
    tickets = SupportTicket.query.all()
    return jsonify([{
        'id': ticket.id,
        'ticket_number': ticket.ticket_number,
        'title': ticket.title,
        'status': ticket.status,
        'priority': ticket.priority,
        'created_at': ticket.created_at.isoformat()
    } for ticket in tickets])

@support_bp.route('/api/notifications', methods=['GET'])
@login_required
def api_notifications():
    """API للحصول على الإشعارات"""
    
    notifications = Notification.query.filter_by(user_id=current_user.id).order_by(Notification.created_at.desc()).limit(10).all()
    unread_count = Notification.query.filter_by(user_id=current_user.id, read=False).count()
    
    return jsonify({
        'notifications': [notification.to_dict() for notification in notifications],
        'unread_count': unread_count
    })

# مسارات مساعدة
@support_bp.route('/help')
@login_required
def help_page():
    """صفحة المساعدة"""
    return render_template('support/help.html')

# معالج الأخطاء
@support_bp.errorhandler(404)
def not_found_error(error):
    return render_template('support/404.html'), 404

@support_bp.errorhandler(500)
def internal_error(error):
    db.session.rollback()
    return render_template('support/500.html'), 500