#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
نماذج قاعدة البيانات لنظام إدارة الأصول التقنية
Database Models for IT Asset Management System
"""

from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime

db = SQLAlchemy()

# النماذج (Models)
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(120), nullable=False)
    full_name = db.Column(db.String(100), nullable=False)
    role = db.Column(db.String(20), default='user')  # admin, user
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)

class Category(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    assets = db.relationship('Asset', backref='category', lazy=True)

class Location(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    building = db.Column(db.String(100))
    floor = db.Column(db.String(50))
    room = db.Column(db.String(50))
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    assets = db.relationship('Asset', backref='location', lazy=True)

class Supplier(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    contact_person = db.Column(db.String(100))
    phone = db.Column(db.String(20))
    email = db.Column(db.String(120))
    address = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    assets = db.relationship('Asset', backref='supplier', lazy=True)

class Asset(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    asset_tag = db.Column(db.String(50), unique=True, nullable=False)
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    category_id = db.Column(db.Integer, db.ForeignKey('category.id'), nullable=False)
    location_id = db.Column(db.Integer, db.ForeignKey('location.id'))
    supplier_id = db.Column(db.Integer, db.ForeignKey('supplier.id'))
    
    # معلومات الجهاز
    brand = db.Column(db.String(100))
    model = db.Column(db.String(100))
    serial_number = db.Column(db.String(100))
    purchase_date = db.Column(db.Date)
    purchase_cost = db.Column(db.Float)
    warranty_expiry = db.Column(db.Date)
    
    # الحالة
    status = db.Column(db.String(20), default='active')  # active, maintenance, retired, lost
    condition = db.Column(db.String(20), default='good')  # excellent, good, fair, poor
    
    # معلومات إضافية
    specifications = db.Column(db.Text)  # JSON format
    notes = db.Column(db.Text)
    image_path = db.Column(db.String(200))
    
    # تواريخ
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    created_by = db.Column(db.Integer, db.ForeignKey('user.id'))
    
    # العلاقات
    maintenance_records = db.relationship('MaintenanceRecord', backref='asset', lazy=True)
    assignments = db.relationship('AssetAssignment', backref='asset', lazy=True)

class Employee(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(db.String(50), unique=True, nullable=False)
    full_name = db.Column(db.String(100), nullable=False)
    department = db.Column(db.String(100))
    position = db.Column(db.String(100))
    email = db.Column(db.String(120))
    phone = db.Column(db.String(20))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    assignments = db.relationship('AssetAssignment', backref='employee', lazy=True)

class AssetAssignment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    asset_id = db.Column(db.Integer, db.ForeignKey('asset.id'), nullable=False)
    employee_id = db.Column(db.Integer, db.ForeignKey('employee.id'), nullable=False)
    assigned_date = db.Column(db.DateTime, default=datetime.utcnow)
    return_date = db.Column(db.DateTime)
    notes = db.Column(db.Text)
    is_active = db.Column(db.Boolean, default=True)
    assigned_by = db.Column(db.Integer, db.ForeignKey('user.id'))

class MaintenanceRecord(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    asset_id = db.Column(db.Integer, db.ForeignKey('asset.id'), nullable=False)
    maintenance_type = db.Column(db.String(50), nullable=False)  # preventive, corrective, emergency
    description = db.Column(db.Text, nullable=False)
    maintenance_date = db.Column(db.DateTime, default=datetime.utcnow)
    cost = db.Column(db.Float)
    technician = db.Column(db.String(100))
    status = db.Column(db.String(20), default='completed')  # scheduled, in_progress, completed, cancelled
    next_maintenance = db.Column(db.Date)
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    created_by = db.Column(db.Integer, db.ForeignKey('user.id'))

class Purchase(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    purchase_order = db.Column(db.String(100), unique=True, nullable=False)
    supplier_id = db.Column(db.Integer, db.ForeignKey('supplier.id'), nullable=False)
    purchase_date = db.Column(db.Date, nullable=False)
    total_amount = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(20), default='pending')  # pending, approved, received, cancelled
    notes = db.Column(db.Text)
    invoice_file = db.Column(db.String(200))  # مسار ملف الفاتورة
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    created_by = db.Column(db.Integer, db.ForeignKey('user.id'))
    
    # العلاقات
    supplier = db.relationship('Supplier', backref='purchases')
    items = db.relationship('PurchaseItem', backref='purchase', lazy=True)

class PurchaseItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    purchase_id = db.Column(db.Integer, db.ForeignKey('purchase.id'), nullable=False)
    item_name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    quantity = db.Column(db.Integer, nullable=False)
    unit_price = db.Column(db.Float, nullable=False)
    total_price = db.Column(db.Float, nullable=False)

class Custody(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    custody_number = db.Column(db.String(100), unique=True, nullable=False)
    employee_id = db.Column(db.Integer, db.ForeignKey('employee.id'), nullable=False)
    custody_date = db.Column(db.Date, nullable=False)
    return_date = db.Column(db.Date)
    status = db.Column(db.String(20), default='active')  # active, returned, lost
    notes = db.Column(db.Text)
    barcode = db.Column(db.String(100), unique=True)  # باركود العهدة
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    created_by = db.Column(db.Integer, db.ForeignKey('user.id'))
    
    # العلاقات
    employee = db.relationship('Employee', backref='custodies')
    items = db.relationship('CustodyItem', backref='custody', lazy=True)

class CustodyItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    custody_id = db.Column(db.Integer, db.ForeignKey('custody.id'), nullable=False)
    asset_id = db.Column(db.Integer, db.ForeignKey('asset.id'), nullable=False)
    quantity = db.Column(db.Integer, default=1)
    condition_given = db.Column(db.String(20), default='good')
    condition_returned = db.Column(db.String(20))
    notes = db.Column(db.Text)
    
    # العلاقات
    asset = db.relationship('Asset', backref='custody_items')

class Department(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    code = db.Column(db.String(20), unique=True, nullable=False)
    manager = db.Column(db.String(100))
    budget = db.Column(db.Float)
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class License(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    software_name = db.Column(db.String(200), nullable=False)
    license_key = db.Column(db.String(500), nullable=False)
    license_type = db.Column(db.String(50), nullable=False)  # perpetual, subscription, trial
    purchase_date = db.Column(db.Date, nullable=False)
    expiry_date = db.Column(db.Date)
    seats = db.Column(db.Integer, default=1)
    used_seats = db.Column(db.Integer, default=0)
    cost = db.Column(db.Float)
    supplier_id = db.Column(db.Integer, db.ForeignKey('supplier.id'))
    status = db.Column(db.String(20), default='active')  # active, expired, cancelled
    notes = db.Column(db.Text)
    invoice_file = db.Column(db.String(200))  # مسار ملف الفاتورة
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    created_by = db.Column(db.Integer, db.ForeignKey('user.id'))
    
    # العلاقات
    supplier = db.relationship('Supplier', backref='licenses')

class Invoice(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    invoice_number = db.Column(db.String(100), unique=True, nullable=False)
    supplier_id = db.Column(db.Integer, db.ForeignKey('supplier.id'), nullable=False)
    invoice_date = db.Column(db.Date, nullable=False)
    due_date = db.Column(db.Date)
    total_amount = db.Column(db.Float, nullable=False)
    paid_amount = db.Column(db.Float, default=0)
    status = db.Column(db.String(20), default='pending')  # pending, paid, overdue, cancelled
    payment_method = db.Column(db.String(50))
    payment_date = db.Column(db.Date)
    notes = db.Column(db.Text)
    invoice_file = db.Column(db.String(200))  # مسار ملف الفاتورة
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    created_by = db.Column(db.Integer, db.ForeignKey('user.id'))
    
    # العلاقات
    supplier = db.relationship('Supplier', backref='invoices')
    items = db.relationship('InvoiceItem', backref='invoice', lazy=True)

class InvoiceItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    invoice_id = db.Column(db.Integer, db.ForeignKey('invoice.id'), nullable=False)
    description = db.Column(db.String(200), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    unit_price = db.Column(db.Float, nullable=False)
    total_price = db.Column(db.Float, nullable=False)
    tax_rate = db.Column(db.Float, default=0)
    tax_amount = db.Column(db.Float, default=0)

class Notification(db.Model):
    """نموذج الإشعارات"""
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    message = db.Column(db.Text, nullable=False)
    type = db.Column(db.String(50), nullable=False)  # maintenance, warranty, license, system, security
    priority = db.Column(db.String(20), default='normal')  # low, normal, high, urgent
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))  # null = للجميع
    asset_id = db.Column(db.Integer, db.ForeignKey('asset.id'))  # مرتبط بأصل معين
    read = db.Column(db.Boolean, default=False)
    action_url = db.Column(db.String(200))  # رابط للإجراء المطلوب
    expires_at = db.Column(db.DateTime)  # تاريخ انتهاء الإشعار
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    created_by = db.Column(db.Integer, db.ForeignKey('user.id'))
    
    # العلاقات
    user = db.relationship('User', foreign_keys=[user_id], backref='notifications')
    asset = db.relationship('Asset', backref='notifications')
    creator = db.relationship('User', foreign_keys=[created_by])
    
    def to_dict(self):
        """تحويل الإشعار إلى قاموس"""
        return {
            'id': self.id,
            'title': self.title,
            'message': self.message,
            'type': self.type,
            'priority': self.priority,
            'read': self.read,
            'action_url': self.action_url,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'asset_name': self.asset.name if self.asset else None,
            'asset_tag': self.asset.asset_tag if self.asset else None
        }
    
    @staticmethod
    def create_maintenance_alert(asset, days_until_maintenance):
        """إنشاء تنبيه صيانة"""
        if days_until_maintenance <= 0:
            title = "صيانة مستحقة الآن"
            message = f"الأصل {asset.name} ({asset.asset_tag}) يحتاج صيانة عاجلة"
            priority = "urgent"
        elif days_until_maintenance <= 7:
            title = "صيانة مستحقة قريباً"
            message = f"الأصل {asset.name} ({asset.asset_tag}) يحتاج صيانة خلال {days_until_maintenance} أيام"
            priority = "high"
        else:
            title = "تذكير صيانة"
            message = f"الأصل {asset.name} ({asset.asset_tag}) يحتاج صيانة خلال {days_until_maintenance} يوم"
            priority = "normal"
        
        notification = Notification(
            title=title,
            message=message,
            type='maintenance',
            priority=priority,
            asset_id=asset.id,
            action_url=f'/assets/{asset.id}'
        )
        return notification
    
    @staticmethod
    def create_warranty_alert(asset, days_until_expiry):
        """إنشاء تنبيه انتهاء ضمان"""
        if days_until_expiry <= 0:
            title = "انتهى الضمان"
            message = f"انتهى ضمان الأصل {asset.name} ({asset.asset_tag})"
            priority = "high"
        elif days_until_expiry <= 30:
            title = "ضمان ينتهي قريباً"
            message = f"ضمان الأصل {asset.name} ({asset.asset_tag}) ينتهي خلال {days_until_expiry} يوم"
            priority = "normal"
        else:
            return None
        
        notification = Notification(
            title=title,
            message=message,
            type='warranty',
            priority=priority,
            asset_id=asset.id,
            action_url=f'/assets/{asset.id}'
        )
        return notification

# نماذج الدعم الفني والمساعدة عن بُعد
# Technical Support & Remote Assistance Models

class SupportTicket(db.Model):
    """تذاكر الدعم الفني"""
    __tablename__ = 'support_tickets'
    
    id = db.Column(db.Integer, primary_key=True)
    ticket_number = db.Column(db.String(20), unique=True, nullable=False)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    
    # معلومات المستخدم
    requester_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    requester_name = db.Column(db.String(100), nullable=False)
    requester_email = db.Column(db.String(120), nullable=False)
    requester_phone = db.Column(db.String(20))
    department = db.Column(db.String(100))
    
    # تصنيف التذكرة
    category = db.Column(db.String(50), nullable=False)  # hardware, software, network, access, other
    subcategory = db.Column(db.String(100))
    priority = db.Column(db.String(20), default='medium')  # low, medium, high, critical
    urgency = db.Column(db.String(20), default='medium')  # low, medium, high
    impact = db.Column(db.String(20), default='medium')  # low, medium, high
    
    # حالة التذكرة
    status = db.Column(db.String(20), default='open')  # open, in_progress, pending, resolved, closed
    resolution = db.Column(db.Text)
    
    # التعيين
    assigned_to_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    assigned_group = db.Column(db.String(100))  # helpdesk, network, security, hardware
    
    # الأصل المرتبط
    asset_id = db.Column(db.Integer, db.ForeignKey('asset.id'))
    
    # التواريخ
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    due_date = db.Column(db.DateTime)
    resolved_at = db.Column(db.DateTime)
    closed_at = db.Column(db.DateTime)
    
    # العلاقات
    requester = db.relationship('User', foreign_keys=[requester_id], backref='requested_tickets')
    assigned_to = db.relationship('User', foreign_keys=[assigned_to_id], backref='assigned_tickets')
    asset = db.relationship('Asset', backref='support_tickets')
    comments = db.relationship('TicketComment', backref='ticket', lazy=True, cascade='all, delete-orphan')
    attachments = db.relationship('TicketAttachment', backref='ticket', lazy=True, cascade='all, delete-orphan')
    remote_sessions = db.relationship('RemoteSession', backref='ticket', lazy=True)
    
    def __repr__(self):
        return f'<SupportTicket {self.ticket_number}>'
    
    @property
    def age_in_hours(self):
        """عمر التذكرة بالساعات"""
        return int((datetime.utcnow() - self.created_at).total_seconds() / 3600)
    
    @property
    def is_overdue(self):
        """هل التذكرة متأخرة"""
        if self.due_date and self.status not in ['resolved', 'closed']:
            return datetime.utcnow() > self.due_date
        return False
    
    @staticmethod
    def generate_ticket_number():
        """توليد رقم تذكرة جديد"""
        import random
        import string
        prefix = "TKT"
        number = ''.join(random.choices(string.digits, k=6))
        return f"{prefix}{number}"

class TicketComment(db.Model):
    """تعليقات التذاكر"""
    __tablename__ = 'ticket_comments'
    
    id = db.Column(db.Integer, primary_key=True)
    ticket_id = db.Column(db.Integer, db.ForeignKey('support_tickets.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    comment = db.Column(db.Text, nullable=False)
    is_internal = db.Column(db.Boolean, default=False)  # تعليق داخلي أم للعميل
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    user = db.relationship('User', backref='ticket_comments')

class TicketAttachment(db.Model):
    """مرفقات التذاكر"""
    __tablename__ = 'ticket_attachments'
    
    id = db.Column(db.Integer, primary_key=True)
    ticket_id = db.Column(db.Integer, db.ForeignKey('support_tickets.id'), nullable=False)
    filename = db.Column(db.String(255), nullable=False)
    original_filename = db.Column(db.String(255), nullable=False)
    file_size = db.Column(db.Integer)
    file_type = db.Column(db.String(50))
    uploaded_by_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    uploaded_by = db.relationship('User', backref='ticket_attachments')

class RemoteSession(db.Model):
    """جلسات المساعدة عن بُعد"""
    __tablename__ = 'remote_sessions'
    
    id = db.Column(db.Integer, primary_key=True)
    session_id = db.Column(db.String(50), unique=True, nullable=False)
    ticket_id = db.Column(db.Integer, db.ForeignKey('support_tickets.id'))
    
    # معلومات الجلسة
    session_type = db.Column(db.String(20), default='screen_share')  # screen_share, remote_control, file_transfer
    status = db.Column(db.String(20), default='pending')  # pending, active, completed, failed
    
    # المشاركون
    technician_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    client_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    
    # معلومات الاتصال
    connection_code = db.Column(db.String(20))  # كود الاتصال للعميل
    client_ip = db.Column(db.String(45))
    client_os = db.Column(db.String(100))
    client_browser = db.Column(db.String(100))
    
    # التواريخ والمدة
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    started_at = db.Column(db.DateTime)
    ended_at = db.Column(db.DateTime)
    duration_minutes = db.Column(db.Integer, default=0)
    
    # الملاحظات
    notes = db.Column(db.Text)
    resolution_notes = db.Column(db.Text)
    
    # العلاقات
    technician = db.relationship('User', foreign_keys=[technician_id], backref='tech_sessions')
    client = db.relationship('User', foreign_keys=[client_id], backref='client_sessions')
    
    def __repr__(self):
        return f'<RemoteSession {self.session_id}>'
    
    @staticmethod
    def generate_session_id():
        """توليد معرف جلسة جديد"""
        import random
        import string
        return ''.join(random.choices(string.ascii_uppercase + string.digits, k=12))
    
    @staticmethod
    def generate_connection_code():
        """توليد كود اتصال للعميل"""
        import random
        return ''.join(random.choices(string.digits, k=8))

class KnowledgeBase(db.Model):
    """قاعدة المعرفة"""
    __tablename__ = 'knowledge_base'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    summary = db.Column(db.Text)
    
    # التصنيف
    category = db.Column(db.String(50), nullable=False)
    tags = db.Column(db.String(500))  # مفصولة بفواصل
    
    # الحالة
    status = db.Column(db.String(20), default='draft')  # draft, published, archived
    is_public = db.Column(db.Boolean, default=False)  # متاح للمستخدمين العاديين
    
    # الإحصائيات
    view_count = db.Column(db.Integer, default=0)
    helpful_votes = db.Column(db.Integer, default=0)
    not_helpful_votes = db.Column(db.Integer, default=0)
    
    # المؤلف
    author_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    author = db.relationship('User', backref='knowledge_articles')
    
    def __repr__(self):
        return f'<KnowledgeBase {self.title}>'

class SystemMonitoring(db.Model):
    """مراقبة الأنظمة"""
    __tablename__ = 'system_monitoring'
    
    id = db.Column(db.Integer, primary_key=True)
    asset_id = db.Column(db.Integer, db.ForeignKey('asset.id'), nullable=False)
    
    # معلومات النظام
    hostname = db.Column(db.String(100))
    ip_address = db.Column(db.String(45))
    mac_address = db.Column(db.String(17))
    operating_system = db.Column(db.String(100))
    os_version = db.Column(db.String(50))
    
    # حالة النظام
    status = db.Column(db.String(20), default='unknown')  # online, offline, warning, critical
    last_seen = db.Column(db.DateTime)
    uptime_hours = db.Column(db.Integer, default=0)
    
    # موارد النظام
    cpu_usage = db.Column(db.Float, default=0.0)
    memory_usage = db.Column(db.Float, default=0.0)
    disk_usage = db.Column(db.Float, default=0.0)
    network_usage = db.Column(db.Float, default=0.0)
    
    # معلومات الأمان
    antivirus_status = db.Column(db.String(20))  # updated, outdated, disabled, not_installed
    firewall_status = db.Column(db.String(20))  # enabled, disabled, unknown
    last_security_scan = db.Column(db.DateTime)
    
    # التحديثات
    pending_updates = db.Column(db.Integer, default=0)
    last_update_check = db.Column(db.DateTime)
    
    # التواريخ
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    asset = db.relationship('Asset', backref='monitoring_data')
    
    def __repr__(self):
        return f'<SystemMonitoring {self.hostname}>'

class SoftwareInventory(db.Model):
    """جرد البرمجيات"""
    __tablename__ = 'software_inventory'
    
    id = db.Column(db.Integer, primary_key=True)
    asset_id = db.Column(db.Integer, db.ForeignKey('asset.id'), nullable=False)
    
    # معلومات البرنامج
    software_name = db.Column(db.String(200), nullable=False)
    version = db.Column(db.String(50))
    publisher = db.Column(db.String(100))
    install_date = db.Column(db.Date)
    install_location = db.Column(db.String(500))
    
    # معلومات الترخيص
    license_type = db.Column(db.String(50))  # commercial, freeware, open_source, trial
    license_key = db.Column(db.String(200))
    license_expiry = db.Column(db.Date)
    
    # الحالة
    status = db.Column(db.String(20), default='installed')  # installed, uninstalled, needs_update
    is_approved = db.Column(db.Boolean, default=True)  # برنامج معتمد أم لا
    
    # الأمان
    security_risk = db.Column(db.String(20), default='low')  # low, medium, high, critical
    needs_update = db.Column(db.Boolean, default=False)
    
    # التواريخ
    discovered_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_seen = db.Column(db.DateTime, default=datetime.utcnow)
    
    asset = db.relationship('Asset', backref='software_inventory')
    
    def __repr__(self):
        return f'<SoftwareInventory {self.software_name}>'

class RemoteCommand(db.Model):
    """الأوامر عن بُعد"""
    __tablename__ = 'remote_commands'
    
    id = db.Column(db.Integer, primary_key=True)
    asset_id = db.Column(db.Integer, db.ForeignKey('asset.id'), nullable=False)
    
    # معلومات الأمر
    command_type = db.Column(db.String(50), nullable=False)  # restart, shutdown, update, scan, install, uninstall
    command_details = db.Column(db.Text)
    parameters = db.Column(db.Text)  # JSON parameters
    
    # الحالة
    status = db.Column(db.String(20), default='pending')  # pending, sent, executing, completed, failed
    result = db.Column(db.Text)
    error_message = db.Column(db.Text)
    
    # المستخدم المنفذ
    executed_by_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    
    # التواريخ
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    sent_at = db.Column(db.DateTime)
    completed_at = db.Column(db.DateTime)
    
    asset = db.relationship('Asset', backref='remote_commands')
    executed_by = db.relationship('User', backref='executed_commands')
    
    def __repr__(self):
        return f'<RemoteCommand {self.command_type}>'

class SecurityAlert(db.Model):
    """تنبيهات الأمان"""
    __tablename__ = 'security_alerts'
    
    id = db.Column(db.Integer, primary_key=True)
    asset_id = db.Column(db.Integer, db.ForeignKey('asset.id'))
    
    # معلومات التنبيه
    alert_type = db.Column(db.String(50), nullable=False)  # malware, intrusion, vulnerability, policy_violation
    severity = db.Column(db.String(20), default='medium')  # low, medium, high, critical
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    
    # التفاصيل
    source_ip = db.Column(db.String(45))
    destination_ip = db.Column(db.String(45))
    port = db.Column(db.Integer)
    protocol = db.Column(db.String(20))
    
    # الحالة
    status = db.Column(db.String(20), default='open')  # open, investigating, resolved, false_positive
    resolution_notes = db.Column(db.Text)
    
    # المعالج
    assigned_to_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    
    # التواريخ
    detected_at = db.Column(db.DateTime, default=datetime.utcnow)
    resolved_at = db.Column(db.DateTime)
    
    asset = db.relationship('Asset', backref='security_alerts')
    assigned_to = db.relationship('User', backref='assigned_security_alerts')
    
    def __repr__(self):
        return f'<SecurityAlert {self.alert_type}>'

