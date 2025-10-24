#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
أداة تشخيص النظام
System Diagnosis Tool
"""

import sys
import os
import socket
import subprocess
import platform
from datetime import datetime

def check_python():
    """فحص Python"""
    print("🐍 فحص Python:")
    print(f"   الإصدار: {sys.version}")
    print(f"   المسار: {sys.executable}")
    return True

def check_flask():
    """فحص Flask"""
    print("\n🌶️  فحص Flask:")
    try:
        import flask
        print(f"   ✅ Flask مثبت - الإصدار: {flask.__version__}")
        return True
    except ImportError:
        print("   ❌ Flask غير مثبت")
        return False

def check_port():
    """فحص المنفذ 5000"""
    print("\n🔌 فحص المنفذ 5000:")
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(1)
        result = sock.connect_ex(('localhost', 5000))
        sock.close()
        
        if result == 0:
            print("   ⚠️  المنفذ 5000 مستخدم بالفعل")
            return False
        else:
            print("   ✅ المنفذ 5000 متاح")
            return True
    except Exception as e:
        print(f"   ❌ خطأ في فحص المنفذ: {e}")
        return False

def check_firewall():
    """فحص الجدار الناري"""
    print("\n🛡️  فحص الجدار الناري:")
    try:
        # محاولة الاتصال بـ Google للتأكد من الاتصال
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(3)
        result = sock.connect_ex(('8.8.8.8', 53))
        sock.close()
        
        if result == 0:
            print("   ✅ الاتصال بالإنترنت يعمل")
            return True
        else:
            print("   ⚠️  مشكلة في الاتصال")
            return False
    except Exception as e:
        print(f"   ❌ خطأ في فحص الاتصال: {e}")
        return False

def check_browser():
    """فحص المتصفح"""
    print("\n🌐 فحص المتصفح:")
    browsers = [
        ('chrome', 'Google Chrome'),
        ('firefox', 'Mozilla Firefox'),
        ('msedge', 'Microsoft Edge'),
        ('iexplore', 'Internet Explorer')
    ]
    
    found_browsers = []
    for browser_exe, browser_name in browsers:
        try:
            subprocess.run([browser_exe, '--version'], 
                         capture_output=True, timeout=2)
            found_browsers.append(browser_name)
            print(f"   ✅ {browser_name} متاح")
        except:
            pass
    
    if not found_browsers:
        print("   ⚠️  لم يتم العثور على متصفحات")
    
    return len(found_browsers) > 0

def test_simple_server():
    """اختبار خادم بسيط"""
    print("\n🚀 اختبار خادم بسيط:")
    
    try:
        from flask import Flask
        
        app = Flask(__name__)
        
        @app.route('/')
        def test():
            return "Server is working!"
        
        @app.route('/health')
        def health():
            return {"status": "OK", "time": datetime.now().isoformat()}
        
        print("   ✅ تم إنشاء الخادم بنجاح")
        print("   🔄 محاولة تشغيل الخادم...")
        
        # تشغيل الخادم في thread منفصل
        import threading
        import time
        
        def run_server():
            app.run(debug=False, host='127.0.0.1', port=5001, use_reloader=False)
        
        server_thread = threading.Thread(target=run_server, daemon=True)
        server_thread.start()
        
        # انتظار قليل للخادم ليبدأ
        time.sleep(2)
        
        # اختبار الاتصال
        try:
            import urllib.request
            response = urllib.request.urlopen('http://127.0.0.1:5001/')
            content = response.read().decode()
            
            if "Server is working!" in content:
                print("   ✅ الخادم يعمل بنجاح!")
                print("   📍 تم الاختبار على: http://127.0.0.1:5001")
                return True
            else:
                print("   ❌ الخادم لا يستجيب بشكل صحيح")
                return False
                
        except Exception as e:
            print(f"   ❌ فشل في الاتصال بالخادم: {e}")
            return False
            
    except Exception as e:
        print(f"   ❌ خطأ في إنشاء الخادم: {e}")
        return False

def generate_report():
    """إنشاء تقرير التشخيص"""
    print("=" * 60)
    print("🔍 تشخيص نظام إدارة الأصول التقنية")
    print("=" * 60)
    print(f"📅 التاريخ: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"💻 نظام التشغيل: {platform.system()} {platform.release()}")
    print(f"🏗️  المعمارية: {platform.architecture()[0]}")
    print(f"📁 المجلد الحالي: {os.getcwd()}")
    
    # تشغيل الفحوصات
    checks = [
        ("Python", check_python),
        ("Flask", check_flask),
        ("المنفذ", check_port),
        ("الشبكة", check_firewall),
        ("المتصفح", check_browser),
        ("الخادم", test_simple_server)
    ]
    
    results = []
    for name, check_func in checks:
        try:
            result = check_func()
            results.append((name, result))
        except Exception as e:
            print(f"\n❌ خطأ في فحص {name}: {e}")
            results.append((name, False))
    
    # النتائج النهائية
    print("\n" + "=" * 60)
    print("📊 ملخص التشخيص:")
    print("=" * 60)
    
    all_good = True
    for name, result in results:
        status = "✅ يعمل" if result else "❌ مشكلة"
        print(f"   {name}: {status}")
        if not result:
            all_good = False
    
    print("\n" + "=" * 60)
    if all_good:
        print("🎉 جميع الفحوصات نجحت!")
        print("💡 النظام يجب أن يعمل بشكل طبيعي")
        print("🌐 جرب فتح: http://localhost:5000")
    else:
        print("⚠️  تم اكتشاف مشاكل")
        print("💡 الحلول المقترحة:")
        
        if not results[1][1]:  # Flask
            print("   - ثبت Flask: pip install flask")
        
        if not results[2][1]:  # Port
            print("   - أغلق البرامج التي تستخدم المنفذ 5000")
            print("   - أو استخدم منفذ آخر مثل 8000")
        
        if not results[3][1]:  # Network
            print("   - تحقق من إعدادات الجدار الناري")
            print("   - تحقق من اتصال الإنترنت")
        
        if not results[4][1]:  # Browser
            print("   - ثبت متصفح حديث (Chrome, Firefox, Edge)")
        
        if not results[5][1]:  # Server
            print("   - تحقق من رسائل الخطأ أعلاه")
            print("   - جرب إعادة تشغيل الكمبيوتر")

def main():
    """الدالة الرئيسية"""
    try:
        generate_report()
    except KeyboardInterrupt:
        print("\n\n⏹️  تم إيقاف التشخيص")
    except Exception as e:
        print(f"\n❌ خطأ عام في التشخيص: {e}")
    
    print("\n📞 للمساعدة:")
    print("   - راجع رسائل الخطأ أعلاه")
    print("   - تأكد من تثبيت Python و Flask")
    print("   - جرب استخدام منفذ مختلف")
    
    input("\nاضغط Enter للخروج...")

if __name__ == '__main__':
    main()