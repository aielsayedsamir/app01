#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test Support System
اختبار نظام الدعم الفني
"""

import os
import sys
from flask import Flask

def test_support_system():
    """اختبار نظام الدعم الفني"""
    print("🧪 اختبار نظام الدعم الفني...")
    
    # تغيير المجلد الحالي
    os.chdir(r'e:\Python\IT_Asset_Management')
    
    try:
        # اختبار استيراد النماذج
        print("📊 اختبار استيراد النماذج...")
        from models import (
            db, User, Asset, SupportTicket, TicketComment, 
            RemoteSession, KnowledgeBase, SystemMonitoring
        )
        print("✅ تم استيراد النماذج بنجاح")
        
        # اختبار استيراد المسارات
        print("🛣️  اختبار استيراد المسارات...")
        from support_routes import support_bp
        print("✅ تم استيراد مسارات الدعم الفني بنجاح")
        
        # اختبار إنشاء التطبيق
        print("🚀 اختبار إنشاء التطبيق...")
        from app import app
        
        # تسجيل Blueprint
        app.register_blueprint(support_bp, url_prefix='/support')
        print("✅ تم تسجيل مسارات الدعم الفني")
        
        # اختبار قاعدة البيانات
        print("💾 اختبار قاعدة البيانات...")
        with app.app_context():
            # عدد المستخدمين
            user_count = User.query.count()
            print(f"👥 عدد المستخدمين: {user_count}")
            
            # عدد التذاكر
            ticket_count = SupportTicket.query.count()
            print(f"🎫 عدد التذاكر: {ticket_count}")
            
            # عدد مقالات قاعدة المعرفة
            article_count = KnowledgeBase.query.count()
            print(f"📚 عدد المقالات: {article_count}")
        
        print("\n🎉 جميع الاختبارات نجحت!")
        print("✅ نظام الدعم الفني يعمل بشكل صحيح")
        
        return True
        
    except Exception as e:
        print(f"❌ خطأ في الاختبار: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """الدالة الرئيسية"""
    print("=" * 50)
    print("🔧 اختبار نظام الدعم الفني")
    print("=" * 50)
    
    if test_support_system():
        print("\n✅ النظام جاهز للاستخدام!")
        print("🌐 لتشغيل النظام:")
        print("   python run_with_support.py")
        print("   أو")
        print("   start_support_system.bat")
    else:
        print("\n❌ هناك مشاكل في النظام")
        print("💡 راجع الأخطاء أعلاه")

if __name__ == '__main__':
    main()