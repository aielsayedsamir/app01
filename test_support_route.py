#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
اختبار مباشر لطريق الدعم الفني
"""

from app import app
from flask_login import login_user
from models import User

def test_support_dashboard():
    """اختبار طريق لوحة تحكم الدعم"""
    
    with app.test_client() as client:
        with app.app_context():
            print('🔍 اختبار طريق لوحة تحكم الدعم...')
            
            # الحصول على المدير
            admin = User.query.filter_by(username='admin').first()
            if not admin:
                print('❌ المدير غير موجود')
                return
            
            # محاكاة تسجيل الدخول
            with client.session_transaction() as sess:
                sess['_user_id'] = str(admin.id)
                sess['_fresh'] = True
            
            # اختبار الطريق
            response = client.get('/support/dashboard')
            
            print(f'📊 كود الاستجابة: {response.status_code}')
            
            if response.status_code == 200:
                content = response.get_data(as_text=True)
                
                # البحث عن الإحصائيات
                if 'إجمالي التذاكر' in content:
                    print('✅ عنوان "إجمالي التذاكر" موجود')
                
                if 'تذاكر مفتوحة' in content:
                    print('✅ عنوان "تذاكر مفتوحة" موجود')
                
                # البحث عن الأرقام
                if '1' in content:
                    print('✅ الرقم 1 موجود في الصفحة')
                
                # البحث عن رقم التذكرة
                if 'PUB-20250813' in content:
                    print('✅ رقم التذكرة موجود!')
                elif 'تنشيط أوفيش' in content:
                    print('✅ عنوان التذكرة موجود!')
                else:
                    print('⚠️ لم يتم العثور على تفاصيل التذكرة في المحتوى')
                
                # حفظ المحتوى للفحص
                with open('dashboard_content.html', 'w', encoding='utf-8') as f:
                    f.write(content)
                print('📄 تم حفظ محتوى الصفحة في dashboard_content.html')
                
            else:
                print(f'❌ خطأ في الطريق: {response.status_code}')
                if response.status_code == 500:
                    print('خطأ خادم داخلي - تحقق من الأخطاء')

if __name__ == '__main__':
    test_support_dashboard()