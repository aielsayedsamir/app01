#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
اختبار وظائف تصدير التقارير
"""

import requests
import sys
import os

def test_export_endpoints():
    """اختبار جميع endpoints التصدير"""
    base_url = "http://127.0.0.1:5000"
    
    # قائمة endpoints للاختبار
    endpoints = [
        "/reports/maintenance/export/excel",
        "/reports/maintenance/export/pdf", 
        "/reports/assets/export/excel",
        "/reports/assets/export/pdf"
    ]
    
    print("🧪 اختبار endpoints التصدير...")
    print("=" * 50)
    
    # بيانات تسجيل الدخول
    login_data = {
        'username': 'admin',
        'password': 'admin123'
    }
    
    # إنشاء session
    session = requests.Session()
    
    try:
        # تسجيل الدخول
        print("🔐 تسجيل الدخول...")
        login_response = session.post(f"{base_url}/login", data=login_data)
        
        if login_response.status_code != 200:
            print("❌ فشل في تسجيل الدخول")
            return False
        
        print("✅ تم تسجيل الدخول بنجاح")
        
        # اختبار كل endpoint
        for endpoint in endpoints:
            print(f"\n🔍 اختبار: {endpoint}")
            
            try:
                response = session.get(f"{base_url}{endpoint}", timeout=30)
                
                if response.status_code == 200:
                    # التحقق من نوع المحتوى
                    content_type = response.headers.get('content-type', '')
                    
                    if 'excel' in endpoint and 'spreadsheet' in content_type:
                        print(f"✅ Excel endpoint يعمل - Content-Type: {content_type}")
                    elif 'pdf' in endpoint and 'pdf' in content_type:
                        print(f"✅ PDF endpoint يعمل - Content-Type: {content_type}")
                    else:
                        print(f"⚠️  Endpoint يعمل لكن Content-Type غير متوقع: {content_type}")
                        
                elif response.status_code == 302:
                    print("⚠️  تم إعادة التوجيه - قد يكون هناك خطأ في التصدير")
                else:
                    print(f"❌ خطأ HTTP {response.status_code}")
                    
            except requests.exceptions.Timeout:
                print("⏰ انتهت مهلة الاتصال")
            except Exception as e:
                print(f"❌ خطأ: {str(e)}")
        
        print("\n" + "=" * 50)
        print("✅ انتهى الاختبار")
        return True
        
    except Exception as e:
        print(f"❌ خطأ عام: {str(e)}")
        return False

if __name__ == "__main__":
    success = test_export_endpoints()
    sys.exit(0 if success else 1)