#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
اختبار مباشر للوحة التحكم
"""

from app import app
from support_routes import load_tickets_from_files

def test_dashboard_function():
    """اختبار وظيفة لوحة التحكم مباشرة"""
    
    with app.app_context():
        print('🔍 اختبار وظيفة تحميل التذاكر...')
        
        # تحميل التذاكر
        tickets = load_tickets_from_files()
        
        print(f'📊 عدد التذاكر المحملة: {len(tickets)}')
        
        if tickets:
            for ticket in tickets:
                print(f'📋 تذكرة: {ticket.get("ticket_number")}')
                print(f'   العنوان: {ticket.get("title")}')
                print(f'   الحالة: {ticket.get("status")}')
                print(f'   الأولوية: {ticket.get("priority")}')
        
        # حساب الإحصائيات
        total_tickets = len(tickets)
        open_tickets = len([t for t in tickets if t.get('status') == 'open'])
        in_progress_tickets = len([t for t in tickets if t.get('status') == 'in_progress'])
        resolved_tickets = len([t for t in tickets if t.get('status') == 'resolved'])
        
        print('\n📈 الإحصائيات التي يجب أن تظهر في لوحة التحكم:')
        print(f'   إجمالي التذاكر: {total_tickets}')
        print(f'   التذاكر المفتوحة: {open_tickets}')
        print(f'   قيد المعالجة: {in_progress_tickets}')
        print(f'   المحلولة: {resolved_tickets}')
        
        if total_tickets > 0:
            print('\n✅ النظام يجب أن يعرض هذه الأرقام في لوحة التحكم!')
            print('✅ إذا كانت لا تزال تظهر 0، فهناك مشكلة في القالب أو الطريق')
        else:
            print('\n❌ لم يتم العثور على تذاكر')

if __name__ == '__main__':
    test_dashboard_function()