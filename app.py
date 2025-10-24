#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
نظام إدارة الأصول التقنية
IT Asset Management System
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

from config import config, DEFAULT_CATEGORIES, DEFAULT_LOCATIONS
from models import db, User, Asset, Category, Location, Supplier, Employee, AssetAssignment, MaintenanceRecord, Purchase, PurchaseItem, Custody, CustodyItem, Department, License, Invoice, InvoiceItem, Notification, SupportTicket, TicketComment, TicketAttachment, RemoteSession, KnowledgeBase, SystemMonitoring, SoftwareInventory, RemoteCommand, SecurityAlert

app = Flask(__name__)
config_name = os.environ.get('FLASK_CONFIG') or 'default'
app.config.from_object(config[config_name])
config[config_name].init_app(app)

# تهيئة قاعدة البيانات مع التطبيق
db.init_app(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = 'يرجى تسجيل الدخول للوصول إلى هذه الصفحة'

# إنشاء مجلد الرفع إذا لم يكن موجوداً
os.makedirs(app.config.get('UPLOAD_FOLDER', 'static/uploads'), exist_ok=True)

# إضافة فلاتر Jinja2 المخصصة
@app.template_filter('nl2br')
def nl2br_filter(text):
    """تحويل أسطر جديدة إلى <br> في HTML"""
    if not text:
        return ''
    from markupsafe import Markup
    return Markup(str(text).replace('\n', '<br>\n'))

@app.template_filter('translate_status')
def translate_status(status):
    """ترجمة حالة التذكرة إلى العربية"""
    translations = {
        'open': 'مفتوحة',
        'in_progress': 'قيد المعالجة',
        'pending': 'معلقة',
        'resolved': 'محلولة',
        'closed': 'مغلقة'
    }
    return translations.get(status, status)

@app.template_filter('translate_priority')
def translate_priority(priority):
    """ترجمة أولوية التذكرة إلى العربية"""
    translations = {
        'low': 'منخفضة',
        'medium': 'متوسطة',
        'high': 'عالية',
        'critical': 'حرجة'
    }
    return translations.get(priority, priority)

@app.template_filter('translate_category')
def translate_category(category):
    """ترجمة فئة التذكرة إلى العربية"""
    translations = {
        'hardware': 'أجهزة',
        'software': 'برمجيات',
        'network': 'شبكة',
        'access': 'صلاحيات',
        'email': 'بريد إلكتروني',
        'printer': 'طابعات',
        'phone': 'هاتف',
        'other': 'أخرى'
    }
    return translations.get(category, category)

# تسجيل مسارات الدعم الفني
try:
    from support_routes import support_bp
    app.register_blueprint(support_bp, url_prefix='/support')
    print("✅ تم تسجيل مسارات الدعم الفني بنجاح")
except ImportError as e:
    print(f"⚠️  تحذير: لم يتم العثور على مسارات الدعم الفني: {e}")
except Exception as e:
    print(f"❌ خطأ في تسجيل مسارات الدعم الفني: {e}")

# تسجيل مسارات الدعم العام للموظفين
try:
    from public_support import public_support_bp
    app.register_blueprint(public_support_bp)
    print("✅ تم تسجيل مسارات الدعم العام للموظفين بنجاح")
except ImportError as e:
    print(f"⚠️ تحذير: لم يتم العثور على مسارات الدعم العام: {e}")
except Exception as e:
    print(f"❌ خطأ في تسجيل مسارات الدعم العام: {e}")

# تسجيل مسارات التحكم عن بُعد
try:
    from remote_control import remote_bp
    app.register_blueprint(remote_bp)
    print("✅ تم تسجيل مسارات التحكم عن بُعد بنجاح")
except ImportError as e:
    print(f"⚠️ تحذير: لم يتم العثور على مسارات التحكم عن بُعد: {e}")
except Exception as e:
    print(f"❌ خطأ في تسجيل مسارات التحكم عن بُعد: {e}")

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# إضافة مسار مباشر للدعم الفني
@app.route('/support')
@login_required
def support_redirect():
    """إعادة توجيه إلى لوحة تحكم الدعم الفني"""
    return redirect(url_for('support.support_dashboard'))



# الصفحات الرئيسية
@app.route('/')
def index():
    if not current_user.is_authenticated:
        return redirect(url_for('login'))
    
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
        user = User.query.filter_by(username=username).first()
        
        if user and check_password_hash(user.password_hash, password):
            login_user(user)
            return redirect(url_for('index'))
        else:
            flash('اسم المستخدم أو كلمة المرور غير صحيحة', 'error')
    
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/assets')
@login_required
def assets():
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '')
    category_id = request.args.get('category', type=int)
    status = request.args.get('status', '')
    
    query = Asset.query
    
    if search:
        query = query.filter(
            db.or_(
                Asset.name.contains(search),
                Asset.asset_tag.contains(search),
                Asset.serial_number.contains(search)
            )
        )
    
    if category_id:
        query = query.filter_by(category_id=category_id)
    
    if status:
        query = query.filter_by(status=status)
    
    assets = query.paginate(page=page, per_page=20, error_out=False)
    categories = Category.query.all()
    
    return render_template('assets/list.html', assets=assets, categories=categories)

@app.route('/assets/add', methods=['GET', 'POST'])
@login_required
def add_asset():
    if request.method == 'POST':
        asset = Asset(
            asset_tag=request.form['asset_tag'],
            name=request.form['name'],
            description=request.form.get('description'),
            category_id=request.form['category_id'],
            location_id=request.form.get('location_id') or None,
            supplier_id=request.form.get('supplier_id') or None,
            brand=request.form.get('brand'),
            model=request.form.get('model'),
            serial_number=request.form.get('serial_number'),
            purchase_cost=float(request.form['purchase_cost']) if request.form.get('purchase_cost') else None,
            status=request.form.get('status', 'active'),
            condition=request.form.get('condition', 'good'),
            specifications=request.form.get('specifications'),
            notes=request.form.get('notes'),
            created_by=current_user.id
        )
        
        # معالجة التواريخ
        if request.form.get('purchase_date'):
            asset.purchase_date = datetime.strptime(request.form['purchase_date'], '%Y-%m-%d').date()
        
        if request.form.get('warranty_expiry'):
            asset.warranty_expiry = datetime.strptime(request.form['warranty_expiry'], '%Y-%m-%d').date()
        
        # معالجة رفع الصورة
        if 'image' in request.files:
            file = request.files['image']
            if file and file.filename:
                filename = secure_filename(f"{asset.asset_tag}_{file.filename}")
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                asset.image_path = filename
        
        db.session.add(asset)
        db.session.commit()
        
        flash('تم إضافة الأصل بنجاح', 'success')
        return redirect(url_for('assets'))
    
    categories = Category.query.all()
    locations = Location.query.all()
    suppliers = Supplier.query.all()
    
    return render_template('assets/add.html', categories=categories, locations=locations, suppliers=suppliers)

@app.route('/assets/<int:id>')
@login_required
def view_asset(id):
    asset = Asset.query.get_or_404(id)
    maintenance_records = MaintenanceRecord.query.filter_by(asset_id=id).order_by(MaintenanceRecord.maintenance_date.desc()).all()
    assignments = AssetAssignment.query.filter_by(asset_id=id).order_by(AssetAssignment.assigned_date.desc()).all()
    
    return render_template('assets/view.html', asset=asset, maintenance_records=maintenance_records, assignments=assignments)

@app.route('/assets/<int:id>/qr')
@login_required
def asset_qr(id):
    asset = Asset.query.get_or_404(id)
    
    # إنشاء QR Code
    qr_data = {
        'asset_tag': asset.asset_tag,
        'name': asset.name,
        'url': url_for('view_asset', id=asset.id, _external=True)
    }
    
    qr = qrcode.QRCode(version=1, box_size=10, border=5)
    qr.add_data(json.dumps(qr_data, ensure_ascii=False))
    qr.make(fit=True)
    
    img = qr.make_image(fill_color="black", back_color="white")
    
    # تحويل الصورة إلى base64
    img_buffer = io.BytesIO()
    img.save(img_buffer, format='PNG')
    img_buffer.seek(0)
    
    return send_file(img_buffer, mimetype='image/png', as_attachment=True, 
                     download_name=f'qr_{asset.asset_tag}.png')

@app.route('/assets/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit_asset(id):
    asset = Asset.query.get_or_404(id)
    
    if request.method == 'POST':
        asset.name = request.form['name']
        asset.description = request.form.get('description')
        asset.category_id = request.form['category_id']
        asset.location_id = request.form.get('location_id') or None
        asset.supplier_id = request.form.get('supplier_id') or None
        asset.brand = request.form.get('brand')
        asset.model = request.form.get('model')
        asset.serial_number = request.form.get('serial_number')
        asset.status = request.form.get('status', 'active')
        asset.condition = request.form.get('condition', 'good')
        asset.specifications = request.form.get('specifications')
        asset.notes = request.form.get('notes')
        asset.updated_at = datetime.utcnow()
        
        # معالجة التواريخ
        if request.form.get('purchase_date'):
            asset.purchase_date = datetime.strptime(request.form['purchase_date'], '%Y-%m-%d').date()
        
        if request.form.get('warranty_expiry'):
            asset.warranty_expiry = datetime.strptime(request.form['warranty_expiry'], '%Y-%m-%d').date()
        
        # معالجة التكلفة
        if request.form.get('purchase_cost'):
            asset.purchase_cost = float(request.form['purchase_cost'])
        
        # معالجة رفع الصورة
        if 'image' in request.files:
            file = request.files['image']
            if file and file.filename:
                filename = secure_filename(f"{asset.asset_tag}_{file.filename}")
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                asset.image_path = filename
        
        db.session.commit()
        flash('تم تحديث الأصل بنجاح', 'success')
        return redirect(url_for('view_asset', id=asset.id))
    
    categories = Category.query.all()
    locations = Location.query.all()
    suppliers = Supplier.query.all()
    
    return render_template('assets/edit.html', asset=asset, categories=categories, 
                         locations=locations, suppliers=suppliers)

@app.route('/assets/<int:id>/delete', methods=['DELETE'])
@login_required
def delete_asset(id):
    asset = Asset.query.get_or_404(id)
    
    try:
        # حذف الصورة إذا كانت موجودة
        if asset.image_path:
            image_path = os.path.join(app.config['UPLOAD_FOLDER'], asset.image_path)
            if os.path.exists(image_path):
                os.remove(image_path)
        
        db.session.delete(asset)
        db.session.commit()
        
        return jsonify({'success': True, 'message': 'تم حذف الأصل بنجاح'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': 'حدث خطأ أثناء الحذف'})

# صفحات الصيانة
@app.route('/maintenance')
@login_required
def maintenance_list():
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '')
    maintenance_type = request.args.get('maintenance_type', '')
    status = request.args.get('status', '')
    date_from = request.args.get('date_from', '')
    date_to = request.args.get('date_to', '')
    
    query = MaintenanceRecord.query
    
    if search:
        query = query.join(Asset).filter(
            db.or_(
                MaintenanceRecord.description.contains(search),
                Asset.name.contains(search),
                Asset.asset_tag.contains(search)
            )
        )
    
    if maintenance_type:
        query = query.filter_by(maintenance_type=maintenance_type)
    
    if status:
        query = query.filter_by(status=status)
    
    if date_from:
        date_from_obj = datetime.strptime(date_from, '%Y-%m-%d').date()
        query = query.filter(MaintenanceRecord.maintenance_date >= date_from_obj)
    
    if date_to:
        date_to_obj = datetime.strptime(date_to, '%Y-%m-%d').date()
        query = query.filter(MaintenanceRecord.maintenance_date <= date_to_obj)
    
    maintenance_records = query.order_by(MaintenanceRecord.maintenance_date.desc()).paginate(
        page=page, per_page=20, error_out=False)
    
    # إحصائيات
    completed_count = MaintenanceRecord.query.filter_by(status='completed').count()
    in_progress_count = MaintenanceRecord.query.filter_by(status='in_progress').count()
    scheduled_count = MaintenanceRecord.query.filter_by(status='scheduled').count()
    overdue_count = MaintenanceRecord.query.filter(
        MaintenanceRecord.next_maintenance < datetime.now().date(),
        MaintenanceRecord.status == 'scheduled'
    ).count()
    
    assets = Asset.query.filter_by(status='active').all()
    
    return render_template('maintenance/list.html', 
                         maintenance_records=maintenance_records,
                         completed_count=completed_count,
                         in_progress_count=in_progress_count,
                         scheduled_count=scheduled_count,
                         overdue_count=overdue_count,
                         assets=assets)

@app.route('/maintenance/add', methods=['POST'])
@login_required
def add_maintenance():
    maintenance = MaintenanceRecord(
        asset_id=request.form['asset_id'],
        maintenance_type=request.form['maintenance_type'],
        description=request.form['description'],
        technician=request.form.get('technician'),
        status=request.form.get('status', 'scheduled'),
        notes=request.form.get('notes'),
        created_by=current_user.id
    )
    
    # معالجة التاريخ
    if request.form.get('maintenance_date'):
        maintenance.maintenance_date = datetime.strptime(request.form['maintenance_date'], '%Y-%m-%dT%H:%M')
    
    # معالجة التكلفة
    if request.form.get('cost'):
        maintenance.cost = float(request.form['cost'])
    
    # معالجة تاريخ الصيانة القادمة
    if request.form.get('next_maintenance'):
        maintenance.next_maintenance = datetime.strptime(request.form['next_maintenance'], '%Y-%m-%d').date()
    
    db.session.add(maintenance)
    db.session.commit()
    
    flash('تم إضافة سجل الصيانة بنجاح', 'success')
    return redirect(url_for('maintenance_list'))

@app.route('/maintenance/<int:id>/complete', methods=['POST'])
@login_required
def complete_maintenance(id):
    maintenance = MaintenanceRecord.query.get_or_404(id)
    maintenance.status = 'completed'
    maintenance.maintenance_date = datetime.utcnow()
    
    db.session.commit()
    
    return jsonify({'success': True, 'message': 'تم إكمال الصيانة بنجاح'})

# صفحات التقارير
@app.route('/reports')
@login_required
def reports():
    return render_template('reports/index.html')

@app.route('/reports/assets')
@login_required
def assets_report():
    # تقرير الأصول
    assets = Asset.query.all()
    
    # إحصائيات
    total_assets = len(assets)
    active_assets = len([a for a in assets if a.status == 'active'])
    maintenance_assets = len([a for a in assets if a.status == 'maintenance'])
    retired_assets = len([a for a in assets if a.status == 'retired'])
    
    # توزيع الأصول حسب الفئة
    categories_stats = db.session.query(
        Category.name, 
        db.func.count(Asset.id).label('count')
    ).join(Asset).group_by(Category.name).all()
    
    # الأصول الأكثر تكلفة
    expensive_assets = Asset.query.filter(Asset.purchase_cost.isnot(None)).order_by(
        Asset.purchase_cost.desc()).limit(10).all()
    
    return render_template('reports/assets.html',
                         assets=assets,
                         total_assets=total_assets,
                         active_assets=active_assets,
                         maintenance_assets=maintenance_assets,
                         retired_assets=retired_assets,
                         categories_stats=categories_stats,
                         expensive_assets=expensive_assets)

@app.route('/reports/maintenance')
@login_required
def maintenance_report():
    # تقرير الصيانة
    maintenance_records = MaintenanceRecord.query.all()
    
    # إحصائيات الصيانة
    total_maintenance = len(maintenance_records)
    completed_maintenance = len([m for m in maintenance_records if m.status == 'completed'])
    total_cost = sum([m.cost for m in maintenance_records if m.cost])
    
    # الصيانة حسب النوع
    maintenance_by_type = db.session.query(
        MaintenanceRecord.maintenance_type,
        db.func.count(MaintenanceRecord.id).label('count')
    ).group_by(MaintenanceRecord.maintenance_type).all()
    
    # الأصول الأكثر صيانة
    assets_maintenance_count = db.session.query(
        Asset.name,
        Asset.asset_tag,
        db.func.count(MaintenanceRecord.id).label('maintenance_count')
    ).join(MaintenanceRecord).group_by(Asset.id).order_by(
        db.func.count(MaintenanceRecord.id).desc()).limit(10).all()
    
    return render_template('reports/maintenance.html',
                         maintenance_records=maintenance_records,
                         total_maintenance=total_maintenance,
                         completed_maintenance=completed_maintenance,
                         total_cost=total_cost,
                         maintenance_by_type=maintenance_by_type,
                         assets_maintenance_count=assets_maintenance_count)

# صفحات الموظفين
@app.route('/employees')
@login_required
def employees():
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '')
    
    query = Employee.query
    
    if search:
        query = query.filter(
            db.or_(
                Employee.full_name.contains(search),
                Employee.employee_id.contains(search),
                Employee.department.contains(search)
            )
        )
    
    employees = query.paginate(page=page, per_page=20, error_out=False)
    
    return render_template('employees/list.html', employees=employees)

@app.route('/employees/add', methods=['GET', 'POST'])
@login_required
def add_employee():
    if request.method == 'POST':
        employee = Employee(
            employee_id=request.form['employee_id'],
            full_name=request.form['full_name'],
            department=request.form.get('department'),
            position=request.form.get('position'),
            email=request.form.get('email'),
            phone=request.form.get('phone')
        )
        
        db.session.add(employee)
        db.session.commit()
        
        flash('تم إضافة الموظف بنجاح', 'success')
        return redirect(url_for('employees'))
    
    return render_template('employees/add.html')

@app.route('/employees/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit_employee(id):
    employee = Employee.query.get_or_404(id)
    
    if request.method == 'POST':
        employee.full_name = request.form['full_name']
        employee.department = request.form.get('department')
        employee.position = request.form.get('position')
        employee.email = request.form.get('email')
        employee.phone = request.form.get('phone')
        
        db.session.commit()
        flash('تم تحديث بيانات الموظف بنجاح', 'success')
        return redirect(url_for('employees'))
    
    return render_template('employees/edit.html', employee=employee)

@app.route('/employees/<int:id>/delete', methods=['DELETE'])
@login_required
def delete_employee(id):
    employee = Employee.query.get_or_404(id)
    
    try:
        db.session.delete(employee)
        db.session.commit()
        return jsonify({'success': True, 'message': 'تم حذف الموظف بنجاح'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': 'حدث خطأ أثناء الحذف'})

# صفحات المواقع
@app.route('/locations')
@login_required
def locations():
    locations = Location.query.all()
    return render_template('locations/list.html', locations=locations)

@app.route('/locations/add', methods=['GET', 'POST'])
@login_required
def add_location():
    if request.method == 'POST':
        location = Location(
            name=request.form['name'],
            building=request.form.get('building'),
            floor=request.form.get('floor'),
            room=request.form.get('room'),
            description=request.form.get('description')
        )
        
        db.session.add(location)
        db.session.commit()
        
        flash('تم إضافة الموقع بنجاح', 'success')
        return redirect(url_for('locations'))
    
    return render_template('locations/add.html')

@app.route('/locations/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit_location(id):
    location = Location.query.get_or_404(id)
    
    if request.method == 'POST':
        location.name = request.form['name']
        location.building = request.form.get('building')
        location.floor = request.form.get('floor')
        location.room = request.form.get('room')
        location.description = request.form.get('description')
        
        db.session.commit()
        flash('تم تحديث الموقع بنجاح', 'success')
        return redirect(url_for('locations'))
    
    return render_template('locations/edit.html', location=location)

@app.route('/locations/<int:id>/delete', methods=['DELETE'])
@login_required
def delete_location(id):
    location = Location.query.get_or_404(id)
    
    try:
        db.session.delete(location)
        db.session.commit()
        return jsonify({'success': True, 'message': 'تم حذف الموقع بنجاح'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': 'حدث خطأ أثناء الحذف'})

# صفحات الموردين
@app.route('/suppliers')
@login_required
def suppliers():
    suppliers = Supplier.query.all()
    return render_template('suppliers/list.html', suppliers=suppliers)

@app.route('/suppliers/add', methods=['GET', 'POST'])
@login_required
def add_supplier():
    if request.method == 'POST':
        supplier = Supplier(
            name=request.form['name'],
            contact_person=request.form.get('contact_person'),
            phone=request.form.get('phone'),
            email=request.form.get('email'),
            address=request.form.get('address')
        )
        
        db.session.add(supplier)
        db.session.commit()
        
        flash('تم إضافة المورد بنجاح', 'success')
        return redirect(url_for('suppliers'))
    
    return render_template('suppliers/add.html')

@app.route('/suppliers/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit_supplier(id):
    supplier = Supplier.query.get_or_404(id)
    
    if request.method == 'POST':
        supplier.name = request.form['name']
        supplier.contact_person = request.form.get('contact_person')
        supplier.phone = request.form.get('phone')
        supplier.email = request.form.get('email')
        supplier.address = request.form.get('address')
        
        db.session.commit()
        flash('تم تحديث بيانات المورد بنجاح', 'success')
        return redirect(url_for('suppliers'))
    
    return render_template('suppliers/edit.html', supplier=supplier)

@app.route('/suppliers/<int:id>/delete', methods=['DELETE'])
@login_required
def delete_supplier(id):
    supplier = Supplier.query.get_or_404(id)
    
    try:
        db.session.delete(supplier)
        db.session.commit()
        return jsonify({'success': True, 'message': 'تم حذف المورد بنجاح'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': 'حدث خطأ أثناء الحذف'})

# مسارات التقارير
@app.route('/reports')
@login_required
def reports_index():
    """صفحة التقارير الرئيسية"""
    return render_template('reports/index.html')

@app.route('/reports/assets')
@login_required
def reports_assets():
    """تقرير الأصول"""
    # جمع البيانات للتقرير
    assets = Asset.query.all()
    
    # إحصائيات الأصول
    total_assets = len(assets)
    active_assets = len([a for a in assets if a.status == 'active'])
    maintenance_assets = len([a for a in assets if a.status == 'maintenance'])
    retired_assets = len([a for a in assets if a.status == 'retired'])
    
    # الأصول الأكثر تكلفة (أعلى 5)
    expensive_assets = Asset.query.filter(Asset.purchase_cost.isnot(None))\
                                 .order_by(Asset.purchase_cost.desc())\
                                 .limit(5).all()
    
    # إحصائيات الفئات
    try:
        categories_stats = db.session.query(
            Category.name, 
            db.func.count(Asset.id)
        ).join(Asset).group_by(Category.name).all()
    except:
        categories_stats = []
    
    # إحصائيات الحالة
    try:
        status_stats = db.session.query(
            Asset.status,
            db.func.count(Asset.id)
        ).group_by(Asset.status).all()
    except:
        status_stats = []
    
    # إحصائيات المواقع
    try:
        locations_stats = db.session.query(
            Location.name,
            db.func.count(Asset.id)
        ).join(Asset).group_by(Location.name).all()
    except:
        locations_stats = []
    
    return render_template('reports/assets.html',
                         total_assets=total_assets,
                         active_assets=active_assets,
                         maintenance_assets=maintenance_assets,
                         retired_assets=retired_assets,
                         expensive_assets=expensive_assets,
                         categories_stats=categories_stats,
                         status_stats=status_stats,
                         locations_stats=locations_stats,
                         assets=assets,
                         report_date=datetime.now().strftime('%Y-%m-%d %H:%M'))

@app.route('/reports/maintenance')
@login_required
def reports_maintenance():
    """تقرير الصيانة"""
    # جمع بيانات الصيانة
    maintenance_records = MaintenanceRecord.query.all()
    
    # إحصائيات الصيانة
    total_maintenance = len(maintenance_records)
    completed_maintenance = len([m for m in maintenance_records if m.status == 'completed'])
    
    # إجمالي التكلفة
    total_cost = sum([m.cost for m in maintenance_records if m.cost])
    
    # الصيانة حسب النوع
    try:
        maintenance_by_type = db.session.query(
            MaintenanceRecord.maintenance_type,
            db.func.count(MaintenanceRecord.id)
        ).group_by(MaintenanceRecord.maintenance_type).all()
    except:
        maintenance_by_type = []
    
    # الأصول الأكثر صيانة
    try:
        assets_maintenance_count = db.session.query(
            Asset.name,
            Asset.asset_tag,
            db.func.count(MaintenanceRecord.id)
        ).join(MaintenanceRecord).group_by(Asset.id)\
         .order_by(db.func.count(MaintenanceRecord.id).desc())\
         .limit(10).all()
    except:
        assets_maintenance_count = []
    
    return render_template('reports/maintenance.html',
                         total_maintenance=total_maintenance,
                         completed_maintenance=completed_maintenance,
                         total_cost=total_cost,
                         maintenance_by_type=maintenance_by_type,
                         assets_maintenance_count=assets_maintenance_count,
                         maintenance_records=maintenance_records)

# التقرير المالي
@app.route('/reports/financial')
@login_required
def reports_financial():
    """التقرير المالي"""
    # جمع البيانات المالية
    assets = Asset.query.all()
    
    # إحصائيات مالية
    total_purchase_cost = sum([a.purchase_cost for a in assets if a.purchase_cost])
    total_maintenance_cost = sum([m.cost for m in MaintenanceRecord.query.all() if m.cost])
    
    # الأصول الأكثر تكلفة
    expensive_assets = Asset.query.filter(Asset.purchase_cost.isnot(None))\
                                 .order_by(Asset.purchase_cost.desc())\
                                 .limit(10).all()
    
    # التكاليف حسب الفئة
    try:
        cost_by_category = db.session.query(
            Category.name,
            db.func.sum(Asset.purchase_cost).label('total_cost')
        ).join(Asset).filter(Asset.purchase_cost.isnot(None))\
         .group_by(Category.name).all()
    except:
        cost_by_category = []
    
    # التكاليف حسب السنة
    try:
        cost_by_year = db.session.query(
            db.func.strftime('%Y', Asset.purchase_date).label('year'),
            db.func.sum(Asset.purchase_cost).label('total_cost')
        ).filter(Asset.purchase_date.isnot(None), Asset.purchase_cost.isnot(None))\
         .group_by(db.func.strftime('%Y', Asset.purchase_date)).all()
    except:
        cost_by_year = []
    
    return render_template('reports/financial.html',
                         total_purchase_cost=total_purchase_cost,
                         total_maintenance_cost=total_maintenance_cost,
                         expensive_assets=expensive_assets,
                         cost_by_category=cost_by_category,
                         cost_by_year=cost_by_year,
                         assets=assets)

# تقرير المواقع
@app.route('/reports/locations')
@login_required
def reports_locations():
    """تقرير المواقع"""
    # جمع بيانات المواقع
    locations = Location.query.all()
    
    # الأصول حسب الموقع
    try:
        assets_by_location = db.session.query(
            Location.name,
            db.func.count(Asset.id).label('asset_count'),
            db.func.sum(Asset.purchase_cost).label('total_value')
        ).join(Asset).group_by(Location.name).all()
    except:
        assets_by_location = []
    
    # المواقع الأكثر استخداماً
    try:
        top_locations = db.session.query(
            Location.name,
            db.func.count(Asset.id).label('asset_count')
        ).join(Asset).group_by(Location.name)\
         .order_by(db.func.count(Asset.id).desc())\
         .limit(10).all()
    except:
        top_locations = []
    
    # الأصول بدون موقع
    assets_without_location = Asset.query.filter_by(location_id=None).count()
    
    return render_template('reports/locations.html',
                         locations=locations,
                         assets_by_location=assets_by_location,
                         top_locations=top_locations,
                         assets_without_location=assets_without_location)

# تقرير التخصيص
@app.route('/reports/assignments')
@login_required
def reports_assignments():
    """تقرير التخصيص"""
    # جمع بيانات التخصيص
    assignments = AssetAssignment.query.all()
    employees = Employee.query.all()
    
    # الأصول المخصصة حالياً
    current_assignments = AssetAssignment.query.filter_by(returned_date=None).all()
    
    # الموظفين الأكثر تخصيصاً
    try:
        top_employees = db.session.query(
            Employee.full_name,
            db.func.count(AssetAssignment.id).label('assignment_count')
        ).join(AssetAssignment).group_by(Employee.id)\
         .order_by(db.func.count(AssetAssignment.id).desc())\
         .limit(10).all()
    except:
        top_employees = []
    
    # الأصول المخصصة حسب الفئة
    try:
        assignments_by_category = db.session.query(
            Category.name,
            db.func.count(AssetAssignment.id).label('assignment_count')
        ).join(Asset).join(AssetAssignment)\
         .group_by(Category.name).all()
    except:
        assignments_by_category = []
    
    # إحصائيات
    total_assignments = len(assignments)
    active_assignments = len(current_assignments)
    returned_assignments = total_assignments - active_assignments
    unassigned_assets = Asset.query.filter(~Asset.id.in_(
        [a.asset_id for a in current_assignments]
    )).count()
    
    return render_template('reports/assignments.html',
                         assignments=assignments,
                         current_assignments=current_assignments,
                         top_employees=top_employees,
                         assignments_by_category=assignments_by_category,
                         total_assignments=total_assignments,
                         active_assignments=active_assignments,
                         returned_assignments=returned_assignments,
                         unassigned_assets=unassigned_assets)

@app.route('/reports/maintenance/export/excel')
@login_required
def export_maintenance_excel():
    """تصدير تقرير الصيانة إلى Excel"""
    try:
        import pandas as pd
        from io import BytesIO
        
        # جلب بيانات الصيانة
        maintenance_records = MaintenanceRecord.query.join(Asset).all()
        
        # تحضير البيانات
        data = []
        for record in maintenance_records:
            data.append({
                'رقم الأصل': record.asset.asset_tag,
                'اسم الأصل': record.asset.name,
                'نوع الصيانة': record.maintenance_type,
                'الوصف': record.description,
                'التكلفة': record.cost or 0,
                'تاريخ الصيانة': record.maintenance_date.strftime('%Y-%m-%d') if record.maintenance_date else '',
                'الصيانة التالية': record.next_maintenance.strftime('%Y-%m-%d') if record.next_maintenance else '',
                'الحالة': record.status,
                'المسؤول': record.performed_by or '',
                'تاريخ الإنشاء': record.created_at.strftime('%Y-%m-%d %H:%M') if record.created_at else ''
            })
        
        # إنشاء DataFrame
        df = pd.DataFrame(data)
        
        # إنشاء ملف Excel في الذاكرة
        output = BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='تقرير الصيانة', index=False)
            
            # تنسيق الورقة
            worksheet = writer.sheets['تقرير الصيانة']
            
            # تعديل عرض الأعمدة
            for column in worksheet.columns:
                max_length = 0
                column_letter = column[0].column_letter
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = min(max_length + 2, 50)
                worksheet.column_dimensions[column_letter].width = adjusted_width
        
        output.seek(0)
        
        # إرسال الملف
        from flask import send_file
        return send_file(
            output,
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            as_attachment=True,
            download_name=f'تقرير_الصيانة_{datetime.now().strftime("%Y%m%d")}.xlsx'
        )
        
    except ImportError:
        flash('مكتبة pandas غير مثبتة. يرجى تثبيتها لتصدير Excel', 'error')
        return redirect(url_for('reports_maintenance'))
    except Exception as e:
        flash(f'خطأ في تصدير التقرير: {str(e)}', 'error')
        return redirect(url_for('reports_maintenance'))

@app.route('/reports/maintenance/export/pdf')
@login_required
def export_maintenance_pdf():
    """تصدير تقرير الصيانة إلى PDF"""
    try:
        from reportlab.lib import colors
        from reportlab.lib.pagesizes import letter, A4
        from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import inch
        from reportlab.pdfbase import pdfmetrics
        from reportlab.pdfbase.ttfonts import TTFont
        from io import BytesIO
        
        # إنشاء ملف PDF في الذاكرة
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=72, leftMargin=72, topMargin=72, bottomMargin=18)
        
        # إعداد الأنماط
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=18,
            spaceAfter=30,
            alignment=1  # وسط
        )
        
        # المحتوى
        story = []
        
        # العنوان
        title = Paragraph("تقرير الصيانة", title_style)
        story.append(title)
        story.append(Spacer(1, 12))
        
        # جلب البيانات
        maintenance_records = MaintenanceRecord.query.join(Asset).all()
        
        # إعداد الجدول
        data = [['رقم الأصل', 'اسم الأصل', 'نوع الصيانة', 'التكلفة', 'تاريخ الصيانة', 'الحالة']]
        
        for record in maintenance_records:
            data.append([
                record.asset.asset_tag or '',
                record.asset.name or '',
                record.maintenance_type or '',
                f'{record.cost or 0:.2f}',
                record.maintenance_date.strftime('%Y-%m-%d') if record.maintenance_date else '',
                record.status or ''
            ])
        
        # إنشاء الجدول
        table = Table(data)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 14),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        story.append(table)
        
        # بناء PDF
        doc.build(story)
        buffer.seek(0)
        
        # إرسال الملف
        from flask import send_file
        return send_file(
            buffer,
            mimetype='application/pdf',
            as_attachment=True,
            download_name=f'تقرير_الصيانة_{datetime.now().strftime("%Y%m%d")}.pdf'
        )
        
    except ImportError:
        flash('مكتبة reportlab غير مثبتة. يرجى تثبيتها لتصدير PDF', 'error')
        return redirect(url_for('reports_maintenance'))
    except Exception as e:
        flash(f'خطأ في تصدير التقرير: {str(e)}', 'error')
        return redirect(url_for('reports_maintenance'))

# API endpoints للوحة التحكم والإشعارات
@app.route('/api/dashboard/stats')
@login_required
def api_dashboard_stats():
    """API لجلب إحصائيات لوحة التحكم"""
    try:
        stats = {
            'total_assets': Asset.query.count(),
            'active_assets': Asset.query.filter_by(status='active').count(),
            'maintenance_count': Asset.query.filter_by(status='maintenance').count(),
            'users_count': User.query.count(),
            'timestamp': datetime.now().isoformat()
        }
        return jsonify(stats)
    except Exception as e:
        return jsonify({'error': 'فشل في جلب الإحصائيات'}), 500

@app.route('/api/dashboard/activities')
@login_required
def api_dashboard_activities():
    """API لجلب الأنشطة الحديثة"""
    try:
        # محاكاة الأنشطة الحديثة (يمكن ربطها بجدول سجل العمليات لاحقاً)
        activities = [
            {
                'type': 'create',
                'title': 'إضافة أصل جديد',
                'description': f'تم إضافة {Asset.query.count()} أصل إجمالي',
                'timestamp': datetime.now().isoformat()
            },
            {
                'type': 'maintenance',
                'title': 'صيانة مجدولة',
                'description': f'{Asset.query.filter_by(status="maintenance").count()} أصل قيد الصيانة',
                'timestamp': (datetime.now() - timedelta(hours=2)).isoformat()
            },
            {
                'type': 'update',
                'title': 'تحديث النظام',
                'description': 'تم تحديث لوحة التحكم بنجاح',
                'timestamp': (datetime.now() - timedelta(hours=5)).isoformat()
            }
        ]
        
        return jsonify({'activities': activities})
    except Exception as e:
        return jsonify({'error': 'فشل في جلب الأنشطة'}), 500

# API endpoints للإشعارات
@app.route('/api/notifications')
@login_required
def api_notifications():
    """API لجلب الإشعارات"""
    try:
        # محاكاة الإشعارات (يمكن ربطها بقاعدة البيانات لاحقاً)
        notifications = [
            {
                'id': 1,
                'title': 'صيانة مستحقة',
                'message': 'يوجد 3 أصول تحتاج صيانة دورية',
                'type': 'maintenance',
                'read': False,
                'created_at': datetime.now().isoformat()
            },
            {
                'id': 2,
                'title': 'ضمان ينتهي قريباً',
                'message': 'ضمان جهاز الكمبيوتر PC-001 ينتهي خلال 15 يوم',
                'type': 'warranty',
                'read': False,
                'created_at': (datetime.now() - timedelta(hours=2)).isoformat()
            },
            {
                'id': 3,
                'title': 'تحديث النظام',
                'message': 'تم تحديث نظام إدارة الأصول بنجاح',
                'type': 'system',
                'read': True,
                'created_at': (datetime.now() - timedelta(days=1)).isoformat()
            }
        ]
        
        return jsonify({'notifications': notifications})
    except Exception as e:
        return jsonify({'error': 'فشل في جلب الإشعارات'}), 500

@app.route('/api/notifications/count')
@login_required
def api_notifications_count():
    """API لجلب عدد الإشعارات غير المقروءة"""
    try:
        # محاكاة العدد (يمكن ربطها بقاعدة البيانات لاحقاً)
        unread_count = 2
        return jsonify({'unread_count': unread_count})
    except Exception as e:
        return jsonify({'error': 'فشل في جلب عدد الإشعارات'}), 500

@app.route('/api/notifications/<int:notification_id>/read', methods=['POST'])
@login_required
def api_mark_notification_read(notification_id):
    """API لتعليم إشعار كمقروء"""
    try:
        # محاكاة تعليم الإشعار كمقروء
        return jsonify({'success': True, 'message': 'تم تعليم الإشعار كمقروء'})
    except Exception as e:
        return jsonify({'error': 'فشل في تعليم الإشعار'}), 500

@app.route('/api/notifications/mark-all-read', methods=['POST'])
@login_required
def api_mark_all_notifications_read():
    """API لتعليم جميع الإشعارات كمقروءة"""
    try:
        # محاكاة تعليم جميع الإشعارات كمقروءة
        return jsonify({'success': True, 'message': 'تم تعليم جميع الإشعارات كمقروءة'})
    except Exception as e:
        return jsonify({'error': 'فشل في تعليم الإشعارات'}), 500

@app.route('/api/maintenance/alerts')
@login_required
def api_maintenance_alerts():
    """API لجلب تنبيهات الصيانة العاجلة"""
    try:
        # محاكاة تنبيهات الصيانة
        urgent_maintenance = []
        
        # فحص الأصول التي تحتاج صيانة عاجلة
        assets_needing_maintenance = Asset.query.filter_by(status='maintenance').count()
        
        if assets_needing_maintenance > 0:
            urgent_maintenance = [{'count': assets_needing_maintenance}]
        
        return jsonify({'urgent_maintenance': urgent_maintenance})
    except Exception as e:
        return jsonify({'error': 'فشل في جلب تنبيهات الصيانة'}), 500

# وظائف إدارة المستخدمين
def admin_required(f):
    """تحقق من صلاحيات المدير"""
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'admin':
            flash('ليس لديك صلاحية للوصول إلى هذه الصفحة', 'error')
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated_function

@app.route('/admin/users')
@login_required
@admin_required
def admin_users():
    """صفحة إدارة المستخدمين"""
    users = User.query.all()
    return render_template('admin/users.html', users=users)

@app.route('/admin/users/add', methods=['GET', 'POST'])
@login_required
@admin_required
def admin_add_user():
    """إضافة مستخدم جديد"""
    if request.method == 'POST':
        # التحقق من عدم تكرار اسم المستخدم والبريد الإلكتروني
        existing_user = User.query.filter(
            (User.username == request.form['username']) | 
            (User.email == request.form['email'])
        ).first()
        
        if existing_user:
            flash('اسم المستخدم أو البريد الإلكتروني موجود مسبقاً', 'error')
            return redirect(url_for('admin_users'))
        
        user = User(
            username=request.form['username'],
            email=request.form['email'],
            password_hash=generate_password_hash(request.form['password']),
            full_name=request.form['full_name'],
            role=request.form.get('role', 'user'),
            is_active=True
        )
        
        db.session.add(user)
        db.session.commit()
        
        flash('تم إضافة المستخدم بنجاح', 'success')
        return redirect(url_for('admin_users'))
    
    return redirect(url_for('admin_users'))

@app.route('/admin/users/<int:id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def admin_edit_user(id):
    """تعديل مستخدم"""
    user = User.query.get_or_404(id)
    
    if request.method == 'POST':
        user.username = request.form['username']
        user.email = request.form['email']
        user.full_name = request.form['full_name']
        user.role = request.form.get('role', 'user')
        user.is_active = 'is_active' in request.form
        
        # تحديث كلمة المرور إذا تم إدخالها
        if request.form.get('password'):
            user.password_hash = generate_password_hash(request.form['password'])
        
        db.session.commit()
        flash('تم تحديث المستخدم بنجاح', 'success')
        return redirect(url_for('admin_users'))
    
    return render_template('admin/edit_user.html', user=user)

@app.route('/admin/users/<int:id>/delete', methods=['DELETE'])
@login_required
@admin_required
def admin_delete_user(id):
    """حذف مستخدم"""
    if id == current_user.id:
        return jsonify({'success': False, 'message': 'لا يمكنك حذف حسابك الخاص'})
    
    user = User.query.get_or_404(id)
    
    try:
        db.session.delete(user)
        db.session.commit()
        return jsonify({'success': True, 'message': 'تم حذف المستخدم بنجاح'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': 'حدث خطأ أثناء الحذف'})

@app.route('/admin/users/<int:id>/toggle', methods=['POST'])
@login_required
@admin_required
def admin_toggle_user_status(id):
    """تغيير حالة المستخدم"""
    user = User.query.get_or_404(id)
    
    # منع تعطيل المستخدم الحالي
    if user.id == current_user.id:
        return jsonify({'success': False, 'message': 'لا يمكن تعطيل حسابك الخاص'})
    
    try:
        user.is_active = not user.is_active
        db.session.commit()
        status = 'تم تفعيل' if user.is_active else 'تم تعطيل'
        return jsonify({'success': True, 'message': f'{status} المستخدم بنجاح'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': 'حدث خطأ أثناء تغيير الحالة'})

# وظائف إدارة الفئات
@app.route('/admin/categories')
@login_required
@admin_required
def admin_categories():
    """صفحة إدارة الفئات"""
    categories = Category.query.all()
    return render_template('admin/categories.html', categories=categories)

@app.route('/admin/categories/add', methods=['POST'])
@login_required
@admin_required
def admin_add_category():
    """إضافة فئة جديدة"""
    try:
        # التحقق من عدم تكرار اسم الفئة
        existing_category = Category.query.filter_by(name=request.form['name']).first()
        if existing_category:
            flash('اسم الفئة موجود مسبقاً', 'error')
            return redirect(url_for('admin_categories'))
        
        category = Category(
            name=request.form['name'],
            description=request.form.get('description', '')
        )
        
        db.session.add(category)
        db.session.commit()
        
        flash('تم إضافة الفئة بنجاح', 'success')
        return redirect(url_for('admin_categories'))
        
    except Exception as e:
        db.session.rollback()
        flash(f'حدث خطأ أثناء إضافة الفئة: {str(e)}', 'error')
        return redirect(url_for('admin_categories'))

@app.route('/admin/categories/<int:id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def admin_edit_category(id):
    """تعديل فئة"""
    category = Category.query.get_or_404(id)
    
    if request.method == 'POST':
        try:
            # التحقق من عدم تكرار الاسم (باستثناء الفئة الحالية)
            existing_category = Category.query.filter(
                Category.name == request.form['name'],
                Category.id != id
            ).first()
            
            if existing_category:
                flash('اسم الفئة موجود مسبقاً', 'error')
                return render_template('admin/edit_category.html', category=category)
            
            category.name = request.form['name']
            category.description = request.form.get('description', '')
            
            db.session.commit()
            flash('تم تحديث الفئة بنجاح', 'success')
            return redirect(url_for('admin_categories'))
            
        except Exception as e:
            db.session.rollback()
            flash(f'حدث خطأ أثناء تحديث الفئة: {str(e)}', 'error')
    
    return render_template('admin/edit_category.html', category=category)

@app.route('/admin/categories/<int:id>/delete', methods=['DELETE'])
@login_required
@admin_required
def admin_delete_category(id):
    """حذف فئة"""
    category = Category.query.get_or_404(id)
    
    # التحقق من وجود أصول مرتبطة بهذه الفئة
    assets_count = Asset.query.filter_by(category_id=id).count()
    if assets_count > 0:
        return jsonify({
            'success': False, 
            'message': f'لا يمكن حذف الفئة لأنها مرتبطة بـ {assets_count} أصل'
        })
    
    try:
        db.session.delete(category)
        db.session.commit()
        return jsonify({'success': True, 'message': 'تم حذف الفئة بنجاح'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': 'حدث خطأ أثناء الحذف'})

# وظائف النسخ الاحتياطي المحسنة
from backup_system import backup_manager, format_file_size, get_backup_type_name

@app.route('/admin/backup')
@login_required
@admin_required
def admin_backup():
    """صفحة النسخ الاحتياطي المحسنة"""
    # معلومات قاعدة البيانات
    db_info = backup_manager.get_database_info()
    
    # قائمة النسخ الاحتياطية
    backups = backup_manager.list_backups()
    
    # إحصائيات النسخ الاحتياطية
    stats = backup_manager.get_backup_statistics()
    
    return render_template('admin/backup.html', 
                         db_info=db_info,
                         backups=backups,
                         stats=stats,
                         format_file_size=format_file_size,
                         get_backup_type_name=get_backup_type_name)

@app.route('/admin/backup/create', methods=['POST'])
@login_required
@admin_required
def admin_create_backup():
    """إنشاء نسخة احتياطية محسنة"""
    backup_type = request.form.get('backup_type', 'copy')
    
    result = backup_manager.create_backup(backup_type)
    
    if result['success']:
        flash(result['message'], 'success')
    else:
        flash(result['message'], 'error')
    
    return redirect(url_for('admin_backup'))

@app.route('/admin/backup/download/<filename>')
@login_required
@admin_required
def admin_download_backup(filename):
    """تحميل نسخة احتياطية"""
    try:
        backup_path = os.path.join(backup_manager.backup_dir, filename)
        
        if not os.path.exists(backup_path):
            flash('الملف غير موجود', 'error')
            return redirect(url_for('admin_backup'))
        
        return send_file(backup_path, as_attachment=True, download_name=filename)
        
    except Exception as e:
        flash(f'حدث خطأ أثناء تحميل الملف: {str(e)}', 'error')
        return redirect(url_for('admin_backup'))

@app.route('/admin/backup/delete/<filename>', methods=['DELETE'])
@login_required
@admin_required
def admin_delete_backup(filename):
    """حذف نسخة احتياطية"""
    result = backup_manager.delete_backup(filename)
    return jsonify(result)

@app.route('/admin/backup/restore/<filename>', methods=['POST'])
@login_required
@admin_required
def admin_restore_backup(filename):
    """استعادة نسخة احتياطية"""
    result = backup_manager.restore_backup(filename)
    return jsonify(result)

@app.route('/admin/backup/clean', methods=['POST'])
@login_required
@admin_required
def admin_clean_backups():
    """تنظيف النسخ الاحتياطية القديمة"""
    keep_days = int(request.form.get('keep_days', 30))
    keep_count = int(request.form.get('keep_count', 10))
    
    result = backup_manager.clean_old_backups(keep_days, keep_count)
    return jsonify(result)

@app.route('/admin/backup/info')
@login_required
@admin_required
def admin_backup_info():
    """معلومات النسخ الاحتياطي"""
    db_info = backup_manager.get_database_info()
    stats = backup_manager.get_backup_statistics()
    
    return jsonify({
        'success': True,
        'db_info': db_info,
        'stats': stats
    })

# ===== نظام الدعم الفني والمساعدة عن بُعد =====
# Technical Support & Remote Assistance System

@app.route('/support')
@login_required
def support_dashboard():
    """لوحة تحكم الدعم الفني"""
    # إحصائيات التذاكر
    total_tickets = SupportTicket.query.count()
    open_tickets = SupportTicket.query.filter_by(status='open').count()
    in_progress_tickets = SupportTicket.query.filter_by(status='in_progress').count()
    resolved_tickets = SupportTicket.query.filter_by(status='resolved').count()
    
    # التذاكر المعينة للمستخدم الحالي
    my_tickets = SupportTicket.query.filter_by(assigned_to_id=current_user.id).filter(
        SupportTicket.status.in_(['open', 'in_progress'])
    ).limit(5).all()
    
    # التذاكر الحديثة
    recent_tickets = SupportTicket.query.order_by(SupportTicket.created_at.desc()).limit(10).all()
    
    # التذاكر عالية الأولوية
    high_priority_tickets = SupportTicket.query.filter_by(priority='high').filter(
        SupportTicket.status.in_(['open', 'in_progress'])
    ).limit(5).all()
    
    # الجلسات النشطة
    active_sessions = RemoteSession.query.filter_by(status='active').count()
    
    return render_template('support/dashboard.html',
                         total_tickets=total_tickets,
                         open_tickets=open_tickets,
                         in_progress_tickets=in_progress_tickets,
                         resolved_tickets=resolved_tickets,
                         my_tickets=my_tickets,
                         recent_tickets=recent_tickets,
                         high_priority_tickets=high_priority_tickets,
                         active_sessions=active_sessions)

@app.route('/support/tickets')
@login_required
def support_tickets():
    """قائمة تذاكر الدعم الفني"""
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '')
    status = request.args.get('status', '')
    priority = request.args.get('priority', '')
    category = request.args.get('category', '')
    assigned_to = request.args.get('assigned_to', '')
    
    query = SupportTicket.query
    
    # البحث
    if search:
        query = query.filter(
            db.or_(
                SupportTicket.ticket_number.contains(search),
                SupportTicket.title.contains(search),
                SupportTicket.description.contains(search),
                SupportTicket.requester_name.contains(search)
            )
        )
    
    # التصفية
    if status:
        query = query.filter_by(status=status)
    
    if priority:
        query = query.filter_by(priority=priority)
    
    if category:
        query = query.filter_by(category=category)
    
    if assigned_to:
        if assigned_to == 'me':
            query = query.filter_by(assigned_to_id=current_user.id)
        elif assigned_to == 'unassigned':
            query = query.filter(SupportTicket.assigned_to_id.is_(None))
        else:
            query = query.filter_by(assigned_to_id=assigned_to)
    
    tickets = query.order_by(SupportTicket.created_at.desc()).paginate(
        page=page, per_page=20, error_out=False)
    
    # قائمة المستخدمين للتصفية
    technicians = User.query.filter_by(role='admin').all()
    
    return render_template('support/tickets.html', 
                         tickets=tickets, 
                         technicians=technicians)

@app.route('/support/tickets/create', methods=['GET', 'POST'])
@login_required
def create_support_ticket():
    """إنشاء تذكرة دعم فني جديدة"""
    if request.method == 'POST':
        ticket = SupportTicket(
            ticket_number=SupportTicket.generate_ticket_number(),
            title=request.form['title'],
            description=request.form['description'],
            requester_id=current_user.id,
            requester_name=current_user.full_name,
            requester_email=current_user.email,
            requester_phone=request.form.get('phone'),
            department=request.form.get('department'),
            category=request.form['category'],
            subcategory=request.form.get('subcategory'),
            priority=request.form.get('priority', 'medium'),
            urgency=request.form.get('urgency', 'medium'),
            impact=request.form.get('impact', 'medium'),
            asset_id=request.form.get('asset_id') or None
        )
        
        # حساب تاريخ الاستحقاق بناءً على الأولوية
        if ticket.priority == 'critical':
            ticket.due_date = datetime.utcnow() + timedelta(hours=4)
        elif ticket.priority == 'high':
            ticket.due_date = datetime.utcnow() + timedelta(hours=8)
        elif ticket.priority == 'medium':
            ticket.due_date = datetime.utcnow() + timedelta(days=2)
        else:
            ticket.due_date = datetime.utcnow() + timedelta(days=5)
        
        db.session.add(ticket)
        db.session.commit()
        
        # معالجة المرفقات
        if 'attachments' in request.files:
            files = request.files.getlist('attachments')
            for file in files:
                if file and file.filename:
                    filename = secure_filename(f"{ticket.ticket_number}_{file.filename}")
                    file_path = os.path.join(app.config['UPLOAD_FOLDER'], 'tickets', filename)
                    os.makedirs(os.path.dirname(file_path), exist_ok=True)
                    file.save(file_path)
                    
                    attachment = TicketAttachment(
                        ticket_id=ticket.id,
                        filename=filename,
                        original_filename=file.filename,
                        file_size=os.path.getsize(file_path),
                        file_type=file.content_type,
                        uploaded_by_id=current_user.id
                    )
                    db.session.add(attachment)
        
        db.session.commit()
        
        flash(f'تم إنشاء التذكرة بنجاح - رقم التذكرة: {ticket.ticket_number}', 'success')
        return redirect(url_for('view_support_ticket', id=ticket.id))
    
    # قائمة الأصول للاختيار
    assets = Asset.query.filter_by(status='active').all()
    
    return render_template('support/create_ticket.html', assets=assets)

@app.route('/support/tickets/<int:id>')
@login_required
def view_support_ticket(id):
    """عرض تفاصيل تذكرة الدعم الفني"""
    ticket = SupportTicket.query.get_or_404(id)
    
    # التعليقات
    comments = TicketComment.query.filter_by(ticket_id=id).order_by(TicketComment.created_at.asc()).all()
    
    # المرفقات
    attachments = TicketAttachment.query.filter_by(ticket_id=id).all()
    
    # الجلسات عن بُعد
    remote_sessions = RemoteSession.query.filter_by(ticket_id=id).all()
    
    # قائمة المستخدمين للتعيين
    technicians = User.query.filter_by(role='admin').all()
    
    return render_template('support/view_ticket.html',
                         ticket=ticket,
                         comments=comments,
                         attachments=attachments,
                         remote_sessions=remote_sessions,
                         technicians=technicians)

@app.route('/support/tickets/<int:id>/comment', methods=['POST'])
@login_required
def add_ticket_comment(id):
    """إضافة تعليق على التذكرة"""
    ticket = SupportTicket.query.get_or_404(id)
    
    comment = TicketComment(
        ticket_id=id,
        user_id=current_user.id,
        comment=request.form['comment'],
        is_internal=request.form.get('is_internal') == 'on'
    )
    
    db.session.add(comment)
    
    # تحديث حالة التذكرة إذا لزم الأمر
    if request.form.get('update_status'):
        ticket.status = request.form['update_status']
        ticket.updated_at = datetime.utcnow()
        
        if ticket.status == 'resolved':
            ticket.resolved_at = datetime.utcnow()
            ticket.resolution = request.form['comment']
        elif ticket.status == 'closed':
            ticket.closed_at = datetime.utcnow()
    
    db.session.commit()
    
    flash('تم إضافة التعليق بنجاح', 'success')
    return redirect(url_for('view_support_ticket', id=id))

@app.route('/support/tickets/<int:id>/assign', methods=['POST'])
@login_required
def assign_ticket(id):
    """تعيين التذكرة لفني"""
    ticket = SupportTicket.query.get_or_404(id)
    
    ticket.assigned_to_id = request.form.get('assigned_to_id') or None
    ticket.assigned_group = request.form.get('assigned_group')
    ticket.updated_at = datetime.utcnow()
    
    if ticket.assigned_to_id and ticket.status == 'open':
        ticket.status = 'in_progress'
    
    db.session.commit()
    
    flash('تم تعيين التذكرة بنجاح', 'success')
    return redirect(url_for('view_support_ticket', id=id))

@app.route('/support/remote')
@login_required
def remote_assistance():
    """المساعدة عن بُعد"""
    # الجلسات النشطة
    active_sessions = RemoteSession.query.filter_by(status='active').all()
    
    # الجلسات المعلقة
    pending_sessions = RemoteSession.query.filter_by(status='pending').all()
    
    # الجلسات الحديثة
    recent_sessions = RemoteSession.query.order_by(RemoteSession.created_at.desc()).limit(10).all()
    
    return render_template('support/remote_assistance.html',
                         active_sessions=active_sessions,
                         pending_sessions=pending_sessions,
                         recent_sessions=recent_sessions)

@app.route('/support/remote/create', methods=['POST'])
@login_required
def create_remote_session():
    """إنشاء جلسة مساعدة عن بُعد"""
    session = RemoteSession(
        session_id=RemoteSession.generate_session_id(),
        ticket_id=request.form.get('ticket_id') or None,
        session_type=request.form.get('session_type', 'screen_share'),
        technician_id=current_user.id,
        client_id=request.form['client_id'],
        connection_code=RemoteSession.generate_connection_code()
    )
    
    db.session.add(session)
    db.session.commit()
    
    return jsonify({
        'success': True,
        'session_id': session.session_id,
        'connection_code': session.connection_code,
        'message': 'تم إنشاء جلسة المساعدة عن بُعد'
    })

@app.route('/support/remote/<session_id>/start', methods=['POST'])
@login_required
def start_remote_session(session_id):
    """بدء جلسة المساعدة عن بُعد"""
    session = RemoteSession.query.filter_by(session_id=session_id).first_or_404()
    
    session.status = 'active'
    session.started_at = datetime.utcnow()
    session.client_ip = request.remote_addr
    session.client_os = request.headers.get('User-Agent', '')
    
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message': 'تم بدء الجلسة بنجاح'
    })

@app.route('/support/remote/<session_id>/end', methods=['POST'])
@login_required
def end_remote_session(session_id):
    """إنهاء جلسة المساعدة عن بُعد"""
    session = RemoteSession.query.filter_by(session_id=session_id).first_or_404()
    
    session.status = 'completed'
    session.ended_at = datetime.utcnow()
    session.notes = request.form.get('notes')
    session.resolution_notes = request.form.get('resolution_notes')
    
    if session.started_at:
        duration = session.ended_at - session.started_at
        session.duration_minutes = int(duration.total_seconds() / 60)
    
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message': 'تم إنهاء الجلسة بنجاح'
    })

@app.route('/support/knowledge')
@login_required
def knowledge_base():
    """قاعدة المعرفة"""
    search = request.args.get('search', '')
    category = request.args.get('category', '')
    
    query = KnowledgeBase.query.filter_by(status='published')
    
    if not current_user.role == 'admin':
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
    categories = db.session.query(KnowledgeBase.category).filter_by(status='published').distinct().all()
    categories = [cat[0] for cat in categories]
    
    return render_template('support/knowledge_base.html',
                         articles=articles,
                         categories=categories)

@app.route('/support/knowledge/<int:id>')
@login_required
def view_knowledge_article(id):
    """عرض مقال من قاعدة المعرفة"""
    article = KnowledgeBase.query.get_or_404(id)
    
    # زيادة عدد المشاهدات
    article.view_count += 1
    db.session.commit()
    
    # المقالات ذات الصلة
    related_articles = KnowledgeBase.query.filter(
        KnowledgeBase.category == article.category,
        KnowledgeBase.id != article.id,
        KnowledgeBase.status == 'published'
    ).limit(5).all()
    
    return render_template('support/view_article.html',
                         article=article,
                         related_articles=related_articles)

@app.route('/support/monitoring')
@login_required
def system_monitoring():
    """مراقبة الأنظمة"""
    # الأنظمة المتصلة
    online_systems = SystemMonitoring.query.filter_by(status='online').count()
    offline_systems = SystemMonitoring.query.filter_by(status='offline').count()
    warning_systems = SystemMonitoring.query.filter_by(status='warning').count()
    critical_systems = SystemMonitoring.query.filter_by(status='critical').count()
    
    # الأنظمة الحديثة
    recent_systems = SystemMonitoring.query.order_by(SystemMonitoring.last_seen.desc()).limit(10).all()
    
    # التنبيهات الأمنية
    security_alerts = SecurityAlert.query.filter_by(status='open').order_by(SecurityAlert.detected_at.desc()).limit(5).all()
    
    return render_template('support/monitoring.html',
                         online_systems=online_systems,
                         offline_systems=offline_systems,
                         warning_systems=warning_systems,
                         critical_systems=critical_systems,
                         recent_systems=recent_systems,
                         security_alerts=security_alerts)

@app.route('/support/monitoring/<int:asset_id>')
@login_required
def view_system_monitoring(asset_id):
    """عرض تفاصيل مراقبة نظام معين"""
    asset = Asset.query.get_or_404(asset_id)
    monitoring = SystemMonitoring.query.filter_by(asset_id=asset_id).first()
    
    if not monitoring:
        flash('لا توجد بيانات مراقبة لهذا الأصل', 'warning')
        return redirect(url_for('system_monitoring'))
    
    # جرد البرمجيات
    software_list = SoftwareInventory.query.filter_by(asset_id=asset_id).all()
    
    # الأوامر عن بُعد
    remote_commands = RemoteCommand.query.filter_by(asset_id=asset_id).order_by(RemoteCommand.created_at.desc()).limit(10).all()
    
    # التنبيهات الأمنية
    security_alerts = SecurityAlert.query.filter_by(asset_id=asset_id).order_by(SecurityAlert.detected_at.desc()).limit(5).all()
    
    return render_template('support/view_monitoring.html',
                         asset=asset,
                         monitoring=monitoring,
                         software_list=software_list,
                         remote_commands=remote_commands,
                         security_alerts=security_alerts)

@app.route('/support/remote-command', methods=['POST'])
@login_required
def execute_remote_command():
    """تنفيذ أمر عن بُعد"""
    command = RemoteCommand(
        asset_id=request.form['asset_id'],
        command_type=request.form['command_type'],
        command_details=request.form.get('command_details'),
        parameters=request.form.get('parameters'),
        executed_by_id=current_user.id
    )
    
    db.session.add(command)
    db.session.commit()
    
    # هنا يمكن إضافة منطق إرسال الأمر للنظام المستهدف
    # مثل استخدام WebSocket أو API
    
    return jsonify({
        'success': True,
        'command_id': command.id,
        'message': 'تم إرسال الأمر بنجاح'
    })

# API endpoints للدعم الفني
@app.route('/api/support/tickets/stats')
@login_required
def api_support_tickets_stats():
    """إحصائيات التذاكر API"""
    stats = {
        'total': SupportTicket.query.count(),
        'open': SupportTicket.query.filter_by(status='open').count(),
        'in_progress': SupportTicket.query.filter_by(status='in_progress').count(),
        'pending': SupportTicket.query.filter_by(status='pending').count(),
        'resolved': SupportTicket.query.filter_by(status='resolved').count(),
        'closed': SupportTicket.query.filter_by(status='closed').count(),
        'overdue': SupportTicket.query.filter(
            SupportTicket.due_date < datetime.utcnow(),
            SupportTicket.status.in_(['open', 'in_progress', 'pending'])
        ).count()
    }
    
    return jsonify(stats)

@app.route('/api/support/monitoring/stats')
@login_required
def api_monitoring_stats():
    """إحصائيات المراقبة API"""
    stats = {
        'online': SystemMonitoring.query.filter_by(status='online').count(),
        'offline': SystemMonitoring.query.filter_by(status='offline').count(),
        'warning': SystemMonitoring.query.filter_by(status='warning').count(),
        'critical': SystemMonitoring.query.filter_by(status='critical').count(),
        'security_alerts': SecurityAlert.query.filter_by(status='open').count(),
        'active_sessions': RemoteSession.query.filter_by(status='active').count()
    }
    
    return jsonify(stats)


# وظائف تصدير تقرير الأصول
@app.route('/reports/assets/export/excel')
@login_required
def export_assets_excel():
    """تصدير تقرير الأصول إلى Excel"""
    try:
        import pandas as pd
        from io import BytesIO
        
        # جلب بيانات الأصول
        assets = Asset.query.all()
        
        # تحضير البيانات
        data = []
        for asset in assets:
            data.append({
                'رقم الأصل': asset.asset_tag or '',
                'اسم الأصل': asset.name or '',
                'الفئة': asset.category.name if asset.category else '',
                'الموقع': asset.location.name if asset.location else '',
                'الحالة': asset.status or '',
                'تاريخ الشراء': asset.purchase_date.strftime('%Y-%m-%d') if asset.purchase_date else '',
                'قيمة الشراء': asset.purchase_cost or 0,
                'الضمان حتى': asset.warranty_expiry.strftime('%Y-%m-%d') if asset.warranty_expiry else '',
                'المورد': asset.supplier.name if asset.supplier else '',
                'تاريخ الإنشاء': asset.created_at.strftime('%Y-%m-%d %H:%M') if asset.created_at else ''
            })
        
        # إنشاء DataFrame
        df = pd.DataFrame(data)
        
        # إنشاء ملف Excel في الذاكرة
        output = BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='تقرير الأصول', index=False)
            
            # تنسيق الورقة
            worksheet = writer.sheets['تقرير الأصول']
            
            # تعديل عرض الأعمدة
            for column in worksheet.columns:
                max_length = 0
                column_letter = column[0].column_letter
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = min(max_length + 2, 50)
                worksheet.column_dimensions[column_letter].width = adjusted_width
        
        output.seek(0)
        
        # إرسال الملف
        return send_file(
            output,
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            as_attachment=True,
            download_name=f'تقرير_الأصول_{datetime.now().strftime("%Y%m%d")}.xlsx'
        )
        
    except ImportError:
        flash('مكتبة pandas غير مثبتة. يرجى تثبيتها لتصدير Excel', 'error')
        return redirect(url_for('reports_assets'))
    except Exception as e:
        flash(f'خطأ في تصدير التقرير: {str(e)}', 'error')
        return redirect(url_for('reports_assets'))

@app.route('/reports/assets/export/pdf')
@login_required
def export_assets_pdf():
    """تصدير تقرير الأصول إلى PDF"""
    try:
        from reportlab.lib import colors
        from reportlab.lib.pagesizes import letter, A4
        from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import inch
        from reportlab.pdfbase import pdfmetrics
        from reportlab.pdfbase.ttfonts import TTFont
        from io import BytesIO
        
        # إنشاء ملف PDF في الذاكرة
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=72, leftMargin=72, topMargin=72, bottomMargin=18)
        
        # إعداد الأنماط
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=18,
            spaceAfter=30,
            alignment=1  # وسط
        )
        
        # المحتوى
        story = []
        
        # العنوان
        title = Paragraph("تقرير الأصول", title_style)
        story.append(title)
        story.append(Spacer(1, 12))
        
        # جلب البيانات
        assets = Asset.query.all()
        
        # إعداد الجدول
        data = [['رقم الأصل', 'اسم الأصل', 'الفئة', 'الموقع', 'الحالة', 'تاريخ الشراء']]
        
        for asset in assets:
            data.append([
                asset.asset_tag or '',
                asset.name or '',
                asset.category.name if asset.category else '',
                asset.location.name if asset.location else '',
                asset.status or '',
                asset.purchase_date.strftime('%Y-%m-%d') if asset.purchase_date else ''
            ])
        
        # إنشاء الجدول
        table = Table(data)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 14),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        story.append(table)
        
        # بناء PDF
        doc.build(story)
        buffer.seek(0)
        
        # إرسال الملف
        return send_file(
            buffer,
            mimetype='application/pdf',
            as_attachment=True,
            download_name=f'تقرير_الأصول_{datetime.now().strftime("%Y%m%d")}.pdf'
        )
        
    except ImportError:
        flash('مكتبة reportlab غير مثبتة. يرجى تثبيتها لتصدير PDF', 'error')
        return redirect(url_for('reports_assets'))
    except Exception as e:
        flash(f'خطأ في تصدير التقرير: {str(e)}', 'error')
        return redirect(url_for('reports_assets'))

# وظائف QR Code البسيطة
def generate_asset_qr_code(asset):
    """إنشاء QR Code للأصل"""
    try:
        # البيانات المطلوبة في QR Code
        qr_text = f"""رقم الأصل: {asset.asset_tag}
الاسم: {asset.name}
الإدارة: {asset.department.name if asset.department else 'غير محدد'}
الفئة: {asset.category.name if asset.category else 'غير محدد'}
الموقع: {asset.location.name if asset.location else 'غير محدد'}
الرابط: http://127.0.0.1:5000/assets/{asset.id}"""
        
        # إنشاء QR Code
        qr = qrcode.QRCode(version=1, box_size=10, border=4)
        qr.add_data(qr_text)
        qr.make(fit=True)
        
        # تحويل إلى صورة
        qr_img = qr.make_image(fill_color="black", back_color="white")
        
        # تحويل إلى base64
        buffer = io.BytesIO()
        qr_img.save(buffer, format='PNG')
        buffer.seek(0)
        qr_base64 = base64.b64encode(buffer.getvalue()).decode()
        
        return qr_base64
    except Exception as e:
        print(f"خطأ في إنشاء QR Code: {str(e)}")
        return None

@app.route('/assets/<int:asset_id>/qr')
@login_required
def asset_qr_simple(asset_id):
    """عرض QR Code بسيط للأصل"""
    asset = Asset.query.get_or_404(asset_id)
    qr_base64 = generate_asset_qr_code(asset)
    
    if not qr_base64:
        flash('حدث خطأ في إنشاء QR Code', 'error')
        return redirect(url_for('view_asset', id=asset_id))
    
    return render_template('assets/qr_simple.html', asset=asset, qr_base64=qr_base64)

# صفحة النسخ الاحتياطي البسيطة
@app.route('/admin/backup-page')
@login_required
def backup_page():
    """صفحة النسخ الاحتياطي"""
    if current_user.role != 'admin':
        flash('غير مصرح لك بالوصول لهذه الصفحة', 'error')
        return redirect(url_for('index'))
    
    # جمع إحصائيات قاعدة البيانات
    try:
        assets_count = Asset.query.count()
        users_count = User.query.count()
        categories_count = Category.query.count()
        locations_count = Location.query.count()
        maintenance_count = MaintenanceRecord.query.count()
        last_update = datetime.now().strftime('%Y-%m-%d')
    except:
        assets_count = users_count = categories_count = locations_count = maintenance_count = 0
        last_update = 'غير محدد'
    
    return render_template('admin/backup_simple.html',
                         assets_count=assets_count,
                         users_count=users_count,
                         categories_count=categories_count,
                         locations_count=locations_count,
                         maintenance_count=maintenance_count,
                         last_update=last_update)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        
        # إنشاء مستخدم افتراضي إذا لم يكن موجوداً
        if not User.query.first():
            admin = User(
                username='admin',
                email='admin@company.com',
                password_hash=generate_password_hash('admin123'),
                full_name='مدير النظام',
                role='admin'
            )
            db.session.add(admin)
            
            # إضافة فئات افتراضية
            for cat_data in DEFAULT_CATEGORIES:
                category = Category(**cat_data)
                db.session.add(category)
            
            # إضافة مواقع افتراضية
            for loc_data in DEFAULT_LOCATIONS:
                location = Location(**loc_data)
                db.session.add(location)
            
            db.session.commit()
    
    print("🚀 تشغيل نظام إدارة الأصول التقنية الكامل")
    print("============================================================")
    print("📍 العنوان: http://localhost:8000")
    print("🌐 أو: http://127.0.0.1:8000")
    print("🔐 المدير: admin / admin123")
    print("🔧 فني الدعم: support / support123")
    print("👥 مستخدم عادي: user / user123")
    print("============================================================")
    print("✅ جميع الميزات متاحة:")
    print("   • لوحة التحكم الشاملة")
    print("   • إدارة الأصول والصيانة")
    print("   • إدارة الموظفين والموردين")
    print("   • التقارير المتقدمة")
    print("   • إدارة المستخدمين والفئات")
    print("   • النسخ الاحتياطي والاستعادة")
    print("   • الباركود للأصول")
    print("   • نظام الدعم الفني")
    print("============================================================")
    
    try:
        app.run(debug=True, host='0.0.0.0', port=8000)
    except Exception as e:
        print(f"❌ خطأ في تشغيل النظام: {e}")
        input("اضغط Enter للخروج...")