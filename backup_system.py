#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
نظام النسخ الاحتياطي المحسن لنظام إدارة الأصول التقنية
Enhanced Backup System for IT Asset Management
"""

import os
import sys
import sqlite3
import shutil
import json
import zipfile
from datetime import datetime, timedelta
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, send_file
from flask_login import login_required, current_user
from functools import wraps
from io import BytesIO

# إضافة المجلد الحالي إلى مسار Python
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def admin_required(f):
    """تحقق من صلاحيات المدير"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'admin':
            flash('ليس لديك صلاحية للوصول إلى هذه الصفحة', 'error')
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated_function

class BackupManager:
    """مدير النسخ الاحتياطي"""
    
    def __init__(self, app=None):
        self.app = app
        self.backup_dir = 'backups'
        self.ensure_backup_dir()
    
    def ensure_backup_dir(self):
        """التأكد من وجود مجلد النسخ الاحتياطي"""
        if not os.path.exists(self.backup_dir):
            os.makedirs(self.backup_dir)
    
    def find_database_file(self):
        """البحث عن ملف قاعدة البيانات"""
        possible_paths = [
            'instance/dev_it_assets.db',
            'instance/asset_management.db',
            'instance/it_assets.db',
            'instance/database.db',
            'dev_it_assets.db',
            'it_assets.db',
            'database.db',
            'assets.db'
        ]
        
        # البحث في المسارات المحتملة
        for path in possible_paths:
            if os.path.exists(path):
                return path
        
        # البحث في مجلد instance
        if os.path.exists('instance'):
            for filename in os.listdir('instance'):
                if filename.endswith('.db'):
                    return os.path.join('instance', filename)
        
        return None
    
    def get_database_info(self):
        """الحصول على معلومات قاعدة البيانات"""
        db_path = self.find_database_file()
        if not db_path:
            return None
        
        try:
            size = os.path.getsize(db_path)
            modified = datetime.fromtimestamp(os.path.getmtime(db_path))
            
            # فحص قاعدة البيانات
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            
            # عدد الجداول
            cursor.execute("SELECT COUNT(*) FROM sqlite_master WHERE type='table';")
            table_count = cursor.fetchone()[0]
            
            # فحص سلامة قاعدة البيانات
            cursor.execute("PRAGMA integrity_check;")
            integrity = cursor.fetchone()[0]
            
            conn.close()
            
            return {
                'path': db_path,
                'size': size,
                'modified': modified,
                'table_count': table_count,
                'integrity': integrity == 'ok'
            }
        except Exception as e:
            return {
                'path': db_path,
                'error': str(e)
            }
    
    def create_backup(self, backup_type='full'):
        """إنشاء نسخة احتياطية"""
        try:
            db_path = self.find_database_file()
            if not db_path:
                return {'success': False, 'message': 'لم يتم العثور على ملف قاعدة البيانات'}
            
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            
            if backup_type == 'full':
                return self._create_full_backup(db_path, timestamp)
            elif backup_type == 'sql':
                return self._create_sql_backup(db_path, timestamp)
            elif backup_type == 'copy':
                return self._create_copy_backup(db_path, timestamp)
            else:
                return {'success': False, 'message': 'نوع النسخة الاحتياطية غير مدعوم'}
                
        except Exception as e:
            return {'success': False, 'message': f'خطأ في إنشاء النسخة الاحتياطية: {str(e)}'}
    
    def _create_full_backup(self, db_path, timestamp):
        """إنشاء نسخة احتياطية كاملة (ZIP)"""
        backup_name = f'full_backup_{timestamp}.zip'
        backup_path = os.path.join(self.backup_dir, backup_name)
        
        with zipfile.ZipFile(backup_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            # إضافة قاعدة البيانات
            zipf.write(db_path, os.path.basename(db_path))
            
            # إضافة الملفات المرفوعة
            if os.path.exists('static/uploads'):
                for root, dirs, files in os.walk('static/uploads'):
                    for file in files:
                        file_path = os.path.join(root, file)
                        arcname = os.path.relpath(file_path, '.')
                        zipf.write(file_path, arcname)
            
            # إضافة معلومات النسخة الاحتياطية
            backup_info = {
                'type': 'full',
                'created_at': datetime.now().isoformat(),
                'database_path': db_path,
                'database_size': os.path.getsize(db_path),
                'version': '1.0'
            }
            
            zipf.writestr('backup_info.json', json.dumps(backup_info, ensure_ascii=False, indent=2))
        
        return {
            'success': True,
            'message': f'تم إنشاء النسخة الاحتياطية الكاملة: {backup_name}',
            'filename': backup_name,
            'path': backup_path,
            'size': os.path.getsize(backup_path)
        }
    
    def _create_sql_backup(self, db_path, timestamp):
        """إنشاء نسخة احتياطية SQL"""
        backup_name = f'sql_backup_{timestamp}.sql'
        backup_path = os.path.join(self.backup_dir, backup_name)
        
        conn = sqlite3.connect(db_path)
        
        with open(backup_path, 'w', encoding='utf-8') as f:
            # كتابة معلومات النسخة الاحتياطية
            f.write(f'-- نسخة احتياطية SQL لنظام إدارة الأصول التقنية\n')
            f.write(f'-- تاريخ الإنشاء: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}\n')
            f.write(f'-- مسار قاعدة البيانات: {db_path}\n\n')
            
            # تصدير البيانات
            for line in conn.iterdump():
                f.write(f'{line}\n')
        
        conn.close()
        
        return {
            'success': True,
            'message': f'تم إنشاء النسخة الاحتياطية SQL: {backup_name}',
            'filename': backup_name,
            'path': backup_path,
            'size': os.path.getsize(backup_path)
        }
    
    def _create_copy_backup(self, db_path, timestamp):
        """إنشاء نسخة احتياطية بالنسخ المباشر"""
        backup_name = f'copy_backup_{timestamp}.db'
        backup_path = os.path.join(self.backup_dir, backup_name)
        
        shutil.copy2(db_path, backup_path)
        
        return {
            'success': True,
            'message': f'تم إنشاء النسخة الاحتياطية: {backup_name}',
            'filename': backup_name,
            'path': backup_path,
            'size': os.path.getsize(backup_path)
        }
    
    def list_backups(self):
        """قائمة النسخ الاحتياطية"""
        backups = []
        
        if not os.path.exists(self.backup_dir):
            return backups
        
        for filename in os.listdir(self.backup_dir):
            if filename.endswith(('.db', '.sql', '.zip')):
                file_path = os.path.join(self.backup_dir, filename)
                
                try:
                    stat = os.stat(file_path)
                    backup_info = {
                        'filename': filename,
                        'size': stat.st_size,
                        'created_at': datetime.fromtimestamp(stat.st_ctime),
                        'modified_at': datetime.fromtimestamp(stat.st_mtime),
                        'type': self._get_backup_type(filename),
                        'path': file_path
                    }
                    
                    # معلومات إضافية للنسخ الكاملة
                    if filename.endswith('.zip'):
                        backup_info.update(self._get_zip_info(file_path))
                    
                    backups.append(backup_info)
                except Exception as e:
                    continue
        
        # ترتيب حسب تاريخ الإنشاء (الأحدث أولاً)
        backups.sort(key=lambda x: x['created_at'], reverse=True)
        
        return backups
    
    def _get_backup_type(self, filename):
        """تحديد نوع النسخة الاحتياطية"""
        if filename.startswith('full_backup_') and filename.endswith('.zip'):
            return 'full'
        elif filename.startswith('sql_backup_') and filename.endswith('.sql'):
            return 'sql'
        elif filename.startswith('copy_backup_') and filename.endswith('.db'):
            return 'copy'
        else:
            return 'unknown'
    
    def _get_zip_info(self, zip_path):
        """الحصول على معلومات الملف المضغوط"""
        try:
            with zipfile.ZipFile(zip_path, 'r') as zipf:
                file_count = len(zipf.namelist())
                
                # قراءة معلومات النسخة الاحتياطية إذا كانت موجودة
                if 'backup_info.json' in zipf.namelist():
                    info_data = zipf.read('backup_info.json')
                    backup_info = json.loads(info_data.decode('utf-8'))
                    return {
                        'file_count': file_count,
                        'backup_info': backup_info
                    }
                else:
                    return {'file_count': file_count}
        except:
            return {}
    
    def restore_backup(self, filename):
        """استعادة نسخة احتياطية"""
        try:
            backup_path = os.path.join(self.backup_dir, filename)
            
            if not os.path.exists(backup_path):
                return {'success': False, 'message': 'ملف النسخة الاحتياطية غير موجود'}
            
            backup_type = self._get_backup_type(filename)
            
            if backup_type == 'full':
                return self._restore_full_backup(backup_path)
            elif backup_type == 'sql':
                return self._restore_sql_backup(backup_path)
            elif backup_type == 'copy':
                return self._restore_copy_backup(backup_path)
            else:
                return {'success': False, 'message': 'نوع النسخة الاحتياطية غير مدعوم'}
                
        except Exception as e:
            return {'success': False, 'message': f'خطأ في استعادة النسخة الاحتياطية: {str(e)}'}
    
    def _restore_full_backup(self, backup_path):
        """استعادة نسخة احتياطية كاملة"""
        current_db = self.find_database_file()
        if not current_db:
            return {'success': False, 'message': 'لم يتم العثور على قاعدة البيانات الحالية'}
        
        # إنشاء نسخة أمان
        safety_backup = self._create_safety_backup(current_db)
        
        try:
            with zipfile.ZipFile(backup_path, 'r') as zipf:
                # استخراج قاعدة البيانات
                db_files = [f for f in zipf.namelist() if f.endswith('.db')]
                if not db_files:
                    return {'success': False, 'message': 'لا توجد قاعدة بيانات في النسخة الاحتياطية'}
                
                # استخراج قاعدة البيانات
                zipf.extract(db_files[0], 'temp_restore')
                temp_db = os.path.join('temp_restore', db_files[0])
                
                # استبدال قاعدة البيانات الحالية
                shutil.move(temp_db, current_db)
                
                # تنظيف المجلد المؤقت
                shutil.rmtree('temp_restore', ignore_errors=True)
                
                # استخراج الملفات المرفوعة
                upload_files = [f for f in zipf.namelist() if f.startswith('static/uploads/')]
                for file in upload_files:
                    zipf.extract(file, '.')
            
            return {
                'success': True,
                'message': f'تم استعادة النسخة الاحتياطية الكاملة بنجاح. نسخة الأمان: {safety_backup}'
            }
            
        except Exception as e:
            # استعادة نسخة الأمان في حالة الفشل
            if safety_backup and os.path.exists(safety_backup):
                shutil.copy2(safety_backup, current_db)
            return {'success': False, 'message': f'فشل في الاستعادة: {str(e)}'}
    
    def _restore_sql_backup(self, backup_path):
        """استعادة نسخة احتياطية SQL"""
        current_db = self.find_database_file()
        if not current_db:
            return {'success': False, 'message': 'لم يتم العثور على قاعدة البيانات الحالية'}
        
        # إنشاء نسخة أمان
        safety_backup = self._create_safety_backup(current_db)
        
        try:
            # إنشاء قاعدة بيانات جديدة
            temp_db = 'temp_restore.db'
            conn = sqlite3.connect(temp_db)
            
            # قراءة وتنفيذ SQL
            with open(backup_path, 'r', encoding='utf-8') as f:
                sql_script = f.read()
                conn.executescript(sql_script)
            
            conn.close()
            
            # استبدال قاعدة البيانات الحالية
            shutil.move(temp_db, current_db)
            
            return {
                'success': True,
                'message': f'تم استعادة النسخة الاحتياطية SQL بنجاح. نسخة الأمان: {safety_backup}'
            }
            
        except Exception as e:
            # تنظيف الملفات المؤقتة
            if os.path.exists('temp_restore.db'):
                os.remove('temp_restore.db')
            
            # استعادة نسخة الأمان في حالة الفشل
            if safety_backup and os.path.exists(safety_backup):
                shutil.copy2(safety_backup, current_db)
            
            return {'success': False, 'message': f'فشل في الاستعادة: {str(e)}'}
    
    def _restore_copy_backup(self, backup_path):
        """استعادة نسخة احتياطية بالنسخ المباشر"""
        current_db = self.find_database_file()
        if not current_db:
            return {'success': False, 'message': 'لم يتم العثور على قاعدة البيانات الحالية'}
        
        # إنشاء نسخة أمان
        safety_backup = self._create_safety_backup(current_db)
        
        try:
            # استبدال قاعدة البيانات
            shutil.copy2(backup_path, current_db)
            
            return {
                'success': True,
                'message': f'تم استعادة النسخة الاحتياطية بنجاح. نسخة الأمان: {safety_backup}'
            }
            
        except Exception as e:
            # استعادة نسخة الأمان في حالة الفشل
            if safety_backup and os.path.exists(safety_backup):
                shutil.copy2(safety_backup, current_db)
            
            return {'success': False, 'message': f'فشل في الاستعادة: {str(e)}'}
    
    def _create_safety_backup(self, db_path):
        """إنشاء نسخة أمان قبل الاستعادة"""
        try:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            safety_name = f'safety_backup_{timestamp}.db'
            safety_path = os.path.join(self.backup_dir, safety_name)
            
            shutil.copy2(db_path, safety_path)
            return safety_name
        except:
            return None
    
    def delete_backup(self, filename):
        """حذف نسخة احتياطية"""
        try:
            backup_path = os.path.join(self.backup_dir, filename)
            
            if not os.path.exists(backup_path):
                return {'success': False, 'message': 'الملف غير موجود'}
            
            os.remove(backup_path)
            return {'success': True, 'message': 'تم حذف النسخة الاحتياطية بنجاح'}
            
        except Exception as e:
            return {'success': False, 'message': f'خطأ في الحذف: {str(e)}'}
    
    def clean_old_backups(self, keep_days=30, keep_count=10):
        """تنظيف النسخ الاحتياطية القديمة"""
        try:
            backups = self.list_backups()
            
            # ترتيب حسب التاريخ (الأحدث أولاً)
            backups.sort(key=lambda x: x['created_at'], reverse=True)
            
            deleted_count = 0
            cutoff_date = datetime.now() - timedelta(days=keep_days)
            
            # الاحتفاظ بعدد معين من النسخ الحديثة
            for i, backup in enumerate(backups):
                if i < keep_count:  # الاحتفاظ بأحدث النسخ
                    continue
                
                # حذف النسخ القديمة
                if backup['created_at'] < cutoff_date:
                    result = self.delete_backup(backup['filename'])
                    if result['success']:
                        deleted_count += 1
            
            return {'success': True, 'deleted_count': deleted_count}
            
        except Exception as e:
            return {'success': False, 'message': f'خطأ في التنظيف: {str(e)}'}
    
    def get_backup_statistics(self):
        """إحصائيات النسخ الاحتياطية"""
        try:
            backups = self.list_backups()
            
            total_count = len(backups)
            total_size = sum(backup['size'] for backup in backups)
            
            # تصنيف حسب النوع
            type_counts = {}
            for backup in backups:
                backup_type = backup['type']
                type_counts[backup_type] = type_counts.get(backup_type, 0) + 1
            
            # أحدث نسخة احتياطية
            latest_backup = backups[0] if backups else None
            
            return {
                'total_count': total_count,
                'total_size': total_size,
                'type_counts': type_counts,
                'latest_backup': latest_backup,
                'backup_dir_size': self._get_dir_size(self.backup_dir)
            }
            
        except Exception as e:
            return {'error': str(e)}
    
    def _get_dir_size(self, directory):
        """حساب حجم المجلد"""
        total_size = 0
        try:
            for dirpath, dirnames, filenames in os.walk(directory):
                for filename in filenames:
                    filepath = os.path.join(dirpath, filename)
                    total_size += os.path.getsize(filepath)
        except:
            pass
        return total_size

# إنشاء مثيل مدير النسخ الاحتياطي
backup_manager = BackupManager()

def format_file_size(size_bytes):
    """تنسيق حجم الملف"""
    if size_bytes == 0:
        return "0 B"
    
    size_names = ["B", "KB", "MB", "GB"]
    i = 0
    while size_bytes >= 1024 and i < len(size_names) - 1:
        size_bytes /= 1024.0
        i += 1
    
    return f"{size_bytes:.1f} {size_names[i]}"

def get_backup_type_name(backup_type):
    """الحصول على اسم نوع النسخة الاحتياطية"""
    type_names = {
        'full': 'نسخة كاملة',
        'sql': 'نسخة SQL',
        'copy': 'نسخة مباشرة',
        'unknown': 'غير معروف'
    }
    return type_names.get(backup_type, backup_type)