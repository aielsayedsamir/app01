#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
أداة إعادة تشغيل نظام إدارة الأصول التقنية
IT Asset Management System Restart Tool
"""

import os
import sys
import psutil
import time
import subprocess
from datetime import datetime

def find_system_processes():
    """البحث عن عمليات النظام"""
    print("🔍 البحث عن عمليات النظام...")
    
    system_processes = []
    for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
        try:
            cmdline = ' '.join(proc.info['cmdline']) if proc.info['cmdline'] else ''
            if ('app.py' in cmdline or 'start_system.py' in cmdline) and 'python' in proc.info['name'].lower():
                system_processes.append({
                    'pid': proc.info['pid'],
                    'name': proc.info['name'],
                    'cmdline': cmdline
                })
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    
    return system_processes

def stop_system_processes():
    """إيقاف عمليات النظام"""
    processes = find_system_processes()
    
    if not processes:
        print("✅ لا توجد عمليات نظام قيد التشغيل")
        return True
    
    print(f"🛑 إيقاف {len(processes)} عملية...")
    
    stopped_count = 0
    for proc in processes:
        try:
            print(f"   إيقاف PID {proc['pid']}: {proc['name']}")
            psutil.Process(proc['pid']).terminate()
            stopped_count += 1
        except (psutil.NoSuchProcess, psutil.AccessDenied) as e:
            print(f"   ⚠️ لا يمكن إيقاف PID {proc['pid']}: {e}")
    
    # انتظار إيقاف العمليات
    print("⏳ انتظار إيقاف العمليات...")
    time.sleep(3)
    
    # فحص العمليات المتبقية
    remaining = find_system_processes()
    if remaining:
        print(f"🔥 إجبار إيقاف {len(remaining)} عملية متبقية...")
        for proc in remaining:
            try:
                psutil.Process(proc['pid']).kill()
                print(f"   ✅ تم إجبار إيقاف PID {proc['pid']}")
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
        
        time.sleep(2)
    
    print(f"✅ تم إيقاف {stopped_count} عملية")
    return True

def check_port_5000():
    """فحص المنفذ 5000"""
    print("🌐 فحص المنفذ 5000...")
    
    try:
        connections = psutil.net_connections()
        port_users = []
        
        for conn in connections:
            if conn.laddr and conn.laddr.port == 5000:
                try:
                    proc = psutil.Process(conn.pid) if conn.pid else None
                    port_users.append({
                        'pid': conn.pid,
                        'process': proc.name() if proc else 'Unknown'
                    })
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    pass
        
        if port_users:
            print(f"⚠️ المنفذ 5000 مستخدم من قبل {len(port_users)} عملية")
            for user in port_users:
                print(f"   PID: {user['pid']}, العملية: {user['process']}")
            return False
        else:
            print("✅ المنفذ 5000 متاح")
            return True
            
    except Exception as e:
        print(f"❌ خطأ في فحص المنفذ: {e}")
        return False

def clean_temp_files():
    """تنظيف الملفات المؤقتة"""
    print("🧹 تنظيف الملفات المؤقتة...")
    
    temp_patterns = [
        '*.pyc',
        '__pycache__',
        '*.log',
        'crash_*.json'
    ]
    
    cleaned = 0
    for pattern in temp_patterns:
        if pattern == '__pycache__':
            # حذف مجلدات __pycache__
            for root, dirs, files in os.walk('.'):
                if '__pycache__' in dirs:
                    pycache_path = os.path.join(root, '__pycache__')
                    try:
                        import shutil
                        shutil.rmtree(pycache_path)
                        print(f"   ✅ حذف {pycache_path}")
                        cleaned += 1
                    except Exception as e:
                        print(f"   ⚠️ لا يمكن حذف {pycache_path}: {e}")
        else:
            # حذف الملفات بالنمط المحدد
            import glob
            files = glob.glob(pattern)
            for file in files:
                try:
                    os.remove(file)
                    print(f"   ✅ حذف {file}")
                    cleaned += 1
                except Exception as e:
                    print(f"   ⚠️ لا يمكن حذف {file}: {e}")
    
    print(f"✅ تم تنظيف {cleaned} ملف/مجلد")

def start_system():
    """بدء تشغيل النظام"""
    print("🚀 بدء تشغيل النظام...")
    
    try:
        # تشغيل النظام في عملية منفصلة
        process = subprocess.Popen(
            [sys.executable, 'start_system.py'],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            creationflags=subprocess.CREATE_NEW_CONSOLE if os.name == 'nt' else 0
        )
        
        print(f"✅ تم بدء تشغيل النظام - PID: {process.pid}")
        
        # انتظار قليل للتأكد من بدء التشغيل
        time.sleep(3)
        
        # فحص حالة العملية
        if process.poll() is None:
            print("✅ النظام يعمل بنجاح")
            return True
        else:
            print("❌ فشل في تشغيل النظام")
            return False
            
    except Exception as e:
        print(f"❌ خطأ في تشغيل النظام: {e}")
        return False

def main():
    """الدالة الرئيسية"""
    print("🔄 أداة إعادة تشغيل نظام إدارة الأصول التقنية")
    print("=" * 60)
    print(f"⏰ الوقت: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)
    
    # تغيير المجلد إلى مجلد النظام
    script_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(script_dir)
    
    steps = [
        ("إيقاف العمليات الحالية", stop_system_processes),
        ("فحص المنفذ 5000", check_port_5000),
        ("تنظيف الملفات المؤقتة", clean_temp_files),
        ("بدء تشغيل النظام", start_system)
    ]
    
    success_count = 0
    for step_name, step_func in steps:
        print(f"\n📋 {step_name}...")
        try:
            if step_func():
                print(f"✅ {step_name} - نجح")
                success_count += 1
            else:
                print(f"❌ {step_name} - فشل")
        except Exception as e:
            print(f"❌ {step_name} - خطأ: {e}")
    
    print("\n" + "=" * 60)
    print(f"📊 النتيجة: {success_count}/{len(steps)} خطوات نجحت")
    
    if success_count == len(steps):
        print("🎉 تم إعادة تشغيل النظام بنجاح!")
        print("\n📋 معلومات الدخول:")
        print("   🌐 الرابط: http://127.0.0.1:5000")
        print("   👤 المستخدم: admin")
        print("   🔑 كلمة المرور: admin123")
    else:
        print("⚠️ حدثت مشاكل أثناء إعادة التشغيل")
        print("\n💡 جرب:")
        print("   - إعادة تشغيل الكمبيوتر")
        print("   - تشغيل الأداة كمدير")
        print("   - فحص مضاد الفيروسات")
    
    print("=" * 60)

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n⏹️ تم إيقاف العملية بواسطة المستخدم")
    except Exception as e:
        print(f"\n❌ خطأ غير متوقع: {e}")
        import traceback
        traceback.print_exc()