#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
نظام التحكم عن بُعد للدعم الفني
Remote Control System for Technical Support
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from datetime import datetime, timedelta
import uuid
import json

from models import db, SupportTicket, RemoteSession, RemoteCommand, User, SystemMonitoring

# إنشاء Blueprint للتحكم عن بُعد
remote_bp = Blueprint('remote', __name__, url_prefix='/remote')

@remote_bp.route('/dashboard')
@login_required
def remote_dashboard():
    """لوحة تحكم الجلسات عن بُعد"""
    
    # التحقق من الصلاحيات
    if current_user.role not in ['admin', 'technician']:
        flash('ليس لديك صلاحية للوصول لهذه الصفحة', 'error')
        return redirect(url_for('index'))
    
    # الجلسات النشطة
    active_sessions = RemoteSession.query.filter_by(status='active').all()
    
    # الجلسات المنتهية حديثاً
    recent_sessions = RemoteSession.query.filter(
        RemoteSession.ended_at >= datetime.utcnow() - timedelta(hours=24)
    ).order_by(RemoteSession.ended_at.desc()).limit(10).all()
    
    # إحصائيات
    total_sessions = RemoteSession.query.count()
    today_sessions = RemoteSession.query.filter(
        RemoteSession.started_at >= datetime.utcnow().date()
    ).count()
    
    # الأنظمة المراقبة
    monitored_systems = SystemMonitoring.query.all()
    online_systems = SystemMonitoring.query.filter_by(status='online').count()
    offline_systems = SystemMonitoring.query.filter_by(status='offline').count()
    
    return render_template('remote/dashboard.html',
                         active_sessions=active_sessions,
                         recent_sessions=recent_sessions,
                         total_sessions=total_sessions,
                         today_sessions=today_sessions,
                         monitored_systems=monitored_systems,
                         online_systems=online_systems,
                         offline_systems=offline_systems)

@remote_bp.route('/start/<int:ticket_id>')
@login_required
def start_session(ticket_id):
    """بدء جلسة تحكم عن بُعد لتذكرة معينة"""
    
    # التحقق من الصلاحيات
    if current_user.role not in ['admin', 'technician']:
        flash('ليس لديك صلاحية لبدء جلسات التحكم عن بُعد', 'error')
        return redirect(url_for('support.view_ticket', id=ticket_id))
    
    ticket = SupportTicket.query.get_or_404(ticket_id)
    
    # التحقق من وجود جلسة نشطة
    existing_session = RemoteSession.query.filter_by(
        ticket_id=ticket_id,
        status='active'
    ).first()
    
    if existing_session:
        flash('يوجد جلسة نشطة بالفعل لهذه التذكرة', 'warning')
        return redirect(url_for('remote.session_control', session_id=existing_session.id))
    
    # إنشاء جلسة جديدة
    session_id = str(uuid.uuid4())
    access_code = str(uuid.uuid4())[:8].upper()
    
    remote_session = RemoteSession(
        session_id=session_id,
        ticket_id=ticket_id,
        technician_id=current_user.id,
        technician_name=current_user.full_name,
        client_name=ticket.requester_name,
        client_email=ticket.requester_email,
        access_code=access_code,
        status='pending',
        started_at=datetime.utcnow()
    )
    
    db.session.add(remote_session)
    db.session.commit()
    
    flash(f'تم إنشاء جلسة التحكم عن بُعد. كود الوصول: {access_code}', 'success')
    return redirect(url_for('remote.session_control', session_id=remote_session.id))

@remote_bp.route('/session/<int:session_id>')
@login_required
def session_control(session_id):
    """واجهة التحكم في الجلسة"""
    
    session = RemoteSession.query.get_or_404(session_id)
    
    # التحقق من الصلاحيات
    if current_user.role not in ['admin', 'technician'] or session.technician_id != current_user.id:
        flash('ليس لديك صلاحية للوصول لهذه الجلسة', 'error')
        return redirect(url_for('remote.remote_dashboard'))
    
    # الأوامر المنفذة في هذه الجلسة
    commands = RemoteCommand.query.filter_by(session_id=session.id).order_by(
        RemoteCommand.executed_at.desc()
    ).all()
    
    return render_template('remote/session_control.html', 
                         session=session, 
                         commands=commands)

@remote_bp.route('/session/<int:session_id>/approve')
def approve_session(session_id):
    """موافقة العميل على الجلسة"""
    
    session = RemoteSession.query.get_or_404(session_id)
    access_code = request.args.get('code')
    
    if not access_code or access_code != session.access_code:
        flash('كود الوصول غير صحيح', 'error')
        return render_template('remote/access_denied.html')
    
    if session.status == 'active':
        return render_template('remote/session_active.html', session=session)
    
    # تحديث حالة الجلسة
    session.status = 'active'
    session.client_approved_at = datetime.utcnow()
    db.session.commit()
    
    return render_template('remote/session_approved.html', session=session)

@remote_bp.route('/session/<int:session_id>/end', methods=['POST'])
@login_required
def end_session(session_id):
    """إنهاء جلسة التحكم عن بُعد"""
    
    session = RemoteSession.query.get_or_404(session_id)
    
    # التحقق من الصلاحيات
    if current_user.role not in ['admin', 'technician'] or session.technician_id != current_user.id:
        return jsonify({'success': False, 'message': 'ليس لديك صلاحية'})
    
    # تحديث حالة الجلسة
    session.status = 'ended'
    session.ended_at = datetime.utcnow()
    session.session_notes = request.json.get('notes', '')
    
    db.session.commit()
    
    return jsonify({'success': True, 'message': 'تم إنهاء الجلسة بنجاح'})

@remote_bp.route('/session/<int:session_id>/command', methods=['POST'])
@login_required
def execute_command(session_id):
    """تنفيذ أمر في الجلسة"""
    
    session = RemoteSession.query.get_or_404(session_id)
    
    # التحقق من الصلاحيات
    if current_user.role not in ['admin', 'technician'] or session.technician_id != current_user.id:
        return jsonify({'success': False, 'message': 'ليس لديك صلاحية'})
    
    if session.status != 'active':
        return jsonify({'success': False, 'message': 'الجلسة غير نشطة'})
    
    command_type = request.json.get('type')
    command_data = request.json.get('data')
    
    # إنشاء سجل الأمر
    command = RemoteCommand(
        session_id=session.id,
        command_type=command_type,
        command_data=json.dumps(command_data),
        executed_by=current_user.id,
        executed_at=datetime.utcnow(),
        status='executed'
    )
    
    db.session.add(command)
    db.session.commit()
    
    return jsonify({'success': True, 'message': 'تم تنفيذ الأمر', 'command_id': command.id})

@remote_bp.route('/systems')
@login_required
def systems_monitoring():
    """مراقبة الأنظمة"""
    
    # التحقق من الصلاحيات
    if current_user.role not in ['admin', 'technician']:
        flash('ليس لديك صلاحية للوصول لهذه الصفحة', 'error')
        return redirect(url_for('index'))
    
    systems = SystemMonitoring.query.all()
    
    # إحصائيات
    total_systems = len(systems)
    online_systems = len([s for s in systems if s.status == 'online'])
    offline_systems = len([s for s in systems if s.status == 'offline'])
    warning_systems = len([s for s in systems if s.status == 'warning'])
    
    return render_template('remote/systems_monitoring.html',
                         systems=systems,
                         total_systems=total_systems,
                         online_systems=online_systems,
                         offline_systems=offline_systems,
                         warning_systems=warning_systems)

@remote_bp.route('/api/session/<int:session_id>/status')
@login_required
def session_status(session_id):
    """API للحصول على حالة الجلسة"""
    
    session = RemoteSession.query.get_or_404(session_id)
    
    return jsonify({
        'status': session.status,
        'started_at': session.started_at.isoformat() if session.started_at else None,
        'ended_at': session.ended_at.isoformat() if session.ended_at else None,
        'client_approved_at': session.client_approved_at.isoformat() if session.client_approved_at else None,
        'duration': str(datetime.utcnow() - session.started_at) if session.started_at else None
    })

@remote_bp.route('/api/systems/update', methods=['POST'])
@login_required
def update_system_status():
    """API لتحديث حالة النظام"""
    
    # التحقق من الصلاحيات
    if current_user.role not in ['admin', 'technician']:
        return jsonify({'success': False, 'message': 'ليس لديك صلاحية'})
    
    system_id = request.json.get('system_id')
    status = request.json.get('status')
    
    system = SystemMonitoring.query.get(system_id)
    if not system:
        return jsonify({'success': False, 'message': 'النظام غير موجود'})
    
    system.status = status
    system.last_check = datetime.utcnow()
    db.session.commit()
    
    return jsonify({'success': True, 'message': 'تم تحديث حالة النظام'})

# دالة مساعدة لإنشاء رابط الموافقة
def generate_approval_link(session):
    """إنشاء رابط موافقة العميل على الجلسة"""
    from flask import url_for
    return url_for('remote.approve_session', 
                   session_id=session.id, 
                   code=session.access_code, 
                   _external=True)