#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Simple Start Script
سكريبت تشغيل مبسط
"""

import os
import sys

def main():
    """تشغيل النظام بشكل مبسط"""
    print("🚀 تشغيل نظام إدارة الأصول التقنية مع الدعم الفني")
    print("=" * 60)
    
    # تغيير المجلد
    os.chdir(r'e:\Python\IT_Asset_Management')
    
    # تشغيل النظام
    try:
        print("📍 العنوان: http://localhost:5000")
        print("🔐 المدير: admin / admin123")
        print("🔧 فني الدعم: support / support123")
        print("👥 مستخدم عادي: user / user123")
        print("=" * 60)
        
        # استيراد وتشغيل التطبيق
        from app import app
        app.run(debug=True, host='0.0.0.0', port=5000)
        
    except KeyboardInterrupt:
        print("\n👋 تم إيقاف النظام")
    except Exception as e:
        print(f"❌ خطأ: {e}")

if __name__ == '__main__':
    main()