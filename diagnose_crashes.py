#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
أداة تشخيص أعطال نظام إدارة الأصول التقنية
IT Asset Management System Crash Diagnosis Tool
"""

import os
import sys
import psutil
import traceback
import logging
from datetime import datetime
import sqlite3
import json

# إعداد نظام التسجيل
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('crash_diagnosis.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

def check_system_resources():
    """فحص موارد النظام"""
    logger.info("🔍 فحص موارد النظام...")
    
    try:
        # فحص الذاكرة
        memory = psutil.virtual_memory()
        logger.info(f"💾 الذاكرة المتاحة: {memory.available / (1024**3):.2f} GB")
        logger.info(f"💾 استخدام الذاكرة: {memory.percent}%")
        
        if memory.percent > 90:
            logger.warning("⚠️ استخدام الذاكرة مرتفع جداً!")
            return False
        
        # فحص المعالج
        cpu_percent = psutil.cpu_percent(interval=1)
        logger.info(f"🖥️ استخدام المعالج: {cpu_percent}%")
        
        if cpu_percent > 95:
            logger.warning("⚠️ استخدام المعالج مرتفع جداً!")
            return False
        
        # فحص مساحة القرص
        disk = psutil.disk_usage('.')
        free_gb = disk.free / (1024**3)
        logger.info(f"💿 المساحة المتاحة: {free_gb:.2f} GB")
        
        if free_gb < 1:
            logger.warning("⚠️ مساحة القرص منخفضة!")
            return False
        
        return True
        
    except Exception as e:
        logger.error(f"❌ خطأ في فحص موارد النظام: {e}")
        return False

def check_python_processes():
    """فحص عمليات Python"""
    logger.info("🐍 فحص عمليات Python...")
    
    python_processes = []
    for proc in psutil.process_iter(['pid', 'name', 'cmdline', 'memory_info', 'cpu_percent']):
        try:
            if 'python' in proc.info['name'].lower():
                python_processes.append({
                    'pid': proc.info['pid'],
                    'name': proc.info['name'],
                    'cmdline': ' '.join(proc.info['cmdline']) if proc.info['cmdline'] else '',
                    'memory_mb': proc.info['memory_info'].rss / (1024*1024),
                    'cpu_percent': proc.info['cpu_percent']
                })
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    
    logger.info(f"📊 عدد عمليات Python: {len(python_processes)}")
    
    for proc in python_processes:
        logger.info(f"   PID: {proc['pid']}, الذاكرة: {proc['memory_mb']:.1f}MB, المعالج: {proc['cpu_percent']}%")
        if 'app.py' in proc['cmdline'] or 'start_system.py' in proc['cmdline']:
            logger.info(f"   🎯 عملية النظام: {proc['cmdline']}")
    
    # فحص العمليات المعلقة
    hanging_processes = [p for p in python_processes if p['cpu_percent'] == 0 and p['memory_mb'] > 50]
    if hanging_processes:
        logger.warning(f"⚠️ عمليات Python معلقة: {len(hanging_processes)}")
        for proc in hanging_processes:
            logger.warning(f"   PID {proc['pid']}: {proc['cmdline']}")
    
    return python_processes

def check_database_integrity():
    """فحص سلامة قاعدة البيانات"""
    logger.info("🗄️ فحص سلامة قاعدة البيانات...")
    
    db_files = [
        'instance/dev_it_assets.db',
        'instance/asset_management.db',
        'dev_it_assets.db',
        'it_assets.db'
    ]
    
    for db_file in db_files:
        if os.path.exists(db_file):
            logger.info(f"📁 فحص قاعدة البيانات: {db_file}")
            try:
                conn = sqlite3.connect(db_file)
                cursor = conn.cursor()
                
                # فحص سلامة قاعدة البيانات
                cursor.execute("PRAGMA integrity_check;")
                result = cursor.fetchone()
                
                if result[0] == 'ok':
                    logger.info("✅ قاعدة البيانات سليمة")
                else:
                    logger.error(f"❌ مشكلة في قاعدة البيانات: {result[0]}")
                    return False
                
                # فحص الجداول
                cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
                tables = cursor.fetchall()
                logger.info(f"📊 عدد الجداول: {len(tables)}")
                
                # فحص حجم قاعدة البيانات
                file_size = os.path.getsize(db_file) / (1024*1024)
                logger.info(f"📏 حجم قاعدة البيانات: {file_size:.2f} MB")
                
                conn.close()
                return True
                
            except Exception as e:
                logger.error(f"❌ خطأ في فحص قاعدة البيانات {db_file}: {e}")
                return False
    
    logger.warning("⚠️ لم يتم العثور على قاعدة بيانات")
    return False

def check_port_conflicts():
    """فحص تضارب المنافذ"""
    logger.info("🌐 فحص تضارب المنافذ...")
    
    try:
        connections = psutil.net_connections()
        port_5000_users = []
        
        for conn in connections:
            if conn.laddr and conn.laddr.port == 5000:
                try:
                    proc = psutil.Process(conn.pid) if conn.pid else None
                    port_5000_users.append({
                        'pid': conn.pid,
                        'process': proc.name() if proc else 'Unknown',
                        'status': conn.status
                    })
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    port_5000_users.append({
                        'pid': conn.pid,
                        'process': 'Unknown',
                        'status': conn.status
                    })
        
        if port_5000_users:
            logger.info(f"🔌 المنفذ 5000 مستخدم من قبل {len(port_5000_users)} عملية:")
            for user in port_5000_users:
                logger.info(f"   PID: {user['pid']}, العملية: {user['process']}, الحالة: {user['status']}")
            
            if len(port_5000_users) > 1:
                logger.warning("⚠️ تضارب في المنفذ 5000!")
                return False
        else:
            logger.info("✅ المنفذ 5000 متاح")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ خطأ في فحص المنافذ: {e}")
        return False

def check_file_permissions():
    """فحص صلاحيات الملفات"""
    logger.info("🔐 فحص صلاحيات الملفات...")
    
    critical_files = [
        'app.py',
        'models.py',
        'config.py',
        'instance',
        'static',
        'templates'
    ]
    
    for file_path in critical_files:
        if os.path.exists(file_path):
            try:
                # فحص القراءة
                if os.access(file_path, os.R_OK):
                    logger.info(f"✅ {file_path} - قابل للقراءة")
                else:
                    logger.error(f"❌ {file_path} - غير قابل للقراءة")
                    return False
                
                # فحص الكتابة للمجلدات
                if os.path.isdir(file_path):
                    if os.access(file_path, os.W_OK):
                        logger.info(f"✅ {file_path} - قابل للكتابة")
                    else:
                        logger.warning(f"⚠️ {file_path} - غير قابل للكتابة")
                
            except Exception as e:
                logger.error(f"❌ خطأ في فحص صلاحيات {file_path}: {e}")
                return False
        else:
            logger.warning(f"⚠️ الملف غير موجود: {file_path}")
    
    return True

def test_import_modules():
    """اختبار استيراد المكتبات"""
    logger.info("📦 اختبار استيراد المكتبات...")
    
    required_modules = [
        'flask',
        'flask_sqlalchemy',
        'flask_login',
        'werkzeug',
        'qrcode',
        'reportlab',
        'sqlite3',
        'datetime',
        'os',
        'json'
    ]
    
    failed_imports = []
    
    for module in required_modules:
        try:
            __import__(module)
            logger.info(f"✅ {module}")
        except ImportError as e:
            logger.error(f"❌ {module}: {e}")
            failed_imports.append(module)
        except Exception as e:
            logger.error(f"❌ {module}: خطأ غير متوقع - {e}")
            failed_imports.append(module)
    
    if failed_imports:
        logger.error(f"❌ فشل في استيراد: {', '.join(failed_imports)}")
        return False
    
    return True

def test_app_startup():
    """اختبار بدء تشغيل التطبيق"""
    logger.info("🚀 اختبار بدء تشغيل التطبيق...")
    
    try:
        # محاولة استيراد التطبيق
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        
        from app import app, db
        from models import User, Asset, Category
        
        logger.info("✅ تم استيراد التطبيق بنجاح")
        
        # اختبار إنشاء context
        with app.app_context():
            logger.info("✅ تم إنشاء application context")
            
            # اختبار الاتصال بقاعدة البيانات
            try:
                user_count = User.query.count()
                logger.info(f"✅ الاتصال بقاعدة البيانات ناجح - عدد المستخدمين: {user_count}")
            except Exception as e:
                logger.error(f"❌ خطأ في الاتصال بقاعدة البيانات: {e}")
                return False
        
        return True
        
    except Exception as e:
        logger.error(f"❌ خطأ في بدء تشغيل التطبيق: {e}")
        logger.error(f"تفاصيل الخطأ:\n{traceback.format_exc()}")
        return False

def generate_crash_report():
    """إنشاء تقرير شامل عن الأعطال"""
    logger.info("📋 إنشاء تقرير الأعطال...")
    
    report = {
        'timestamp': datetime.now().isoformat(),
        'system_resources': check_system_resources(),
        'python_processes': check_python_processes(),
        'database_integrity': check_database_integrity(),
        'port_conflicts': check_port_conflicts(),
        'file_permissions': check_file_permissions(),
        'module_imports': test_import_modules(),
        'app_startup': test_app_startup()
    }
    
    # حفظ التقرير
    with open('crash_report.json', 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    
    logger.info("💾 تم حفظ تقرير الأعطال في crash_report.json")
    
    # ملخص النتائج
    passed_tests = sum(1 for key, value in report.items() 
                      if key != 'timestamp' and key != 'python_processes' and value)
    total_tests = len(report) - 2  # استثناء timestamp و python_processes
    
    logger.info(f"📊 ملخص التشخيص: {passed_tests}/{total_tests} اختبارات نجحت")
    
    if passed_tests == total_tests:
        logger.info("🎉 لا توجد مشاكل واضحة!")
    else:
        logger.warning("⚠️ تم اكتشاف مشاكل تحتاج إلى حل")
    
    return report

def suggest_solutions(report):
    """اقتراح حلول للمشاكل المكتشفة"""
    logger.info("💡 اقتراح الحلول...")
    
    solutions = []
    
    if not report['system_resources']:
        solutions.append("🔧 أغلق البرامج غير الضرورية لتوفير موارد النظام")
    
    if not report['database_integrity']:
        solutions.append("🔧 احذف قاعدة البيانات وأعد إنشاءها: del instance\\*.db")
    
    if not report['port_conflicts']:
        solutions.append("🔧 أوقف العمليات التي تستخدم المنفذ 5000")
    
    if not report['file_permissions']:
        solutions.append("🔧 تأكد من صلاحيات الملفات والمجلدات")
    
    if not report['module_imports']:
        solutions.append("🔧 أعد تثبيت المكتبات: pip install -r requirements.txt")
    
    if not report['app_startup']:
        solutions.append("🔧 تحقق من أخطاء الكود في ملف app.py")
    
    # فحص العمليات المتعددة
    python_procs = report['python_processes']
    app_processes = [p for p in python_procs if 'app.py' in p.get('cmdline', '')]
    if len(app_processes) > 1:
        solutions.append("🔧 أوقف العمليات المتكررة للتطبيق")
    
    if solutions:
        logger.info("🛠️ الحلول المقترحة:")
        for i, solution in enumerate(solutions, 1):
            logger.info(f"   {i}. {solution}")
    else:
        logger.info("✅ لا توجد حلول مطلوبة")
    
    return solutions

def main():
    """الدالة الرئيسية"""
    print("🔍 أداة تشخيص أعطال نظام إدارة الأصول التقنية")
    print("=" * 60)
    
    # تغيير المجلد إلى مجلد النظام
    script_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(script_dir)
    
    # إنشاء تقرير الأعطال
    report = generate_crash_report()
    
    # اقتراح الحلول
    solutions = suggest_solutions(report)
    
    print("\n" + "=" * 60)
    print("📋 تم إنشاء تقرير التشخيص")
    print("📁 الملفات المُنشأة:")
    print("   - crash_diagnosis.log (سجل التشخيص)")
    print("   - crash_report.json (تقرير مفصل)")
    print("=" * 60)

if __name__ == '__main__':
    try:
        main()
    except Exception as e:
        print(f"❌ خطأ في أداة التشخيص: {e}")
        traceback.print_exc()