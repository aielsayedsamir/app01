#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
اختبار أساسي للنظام
Basic System Test
"""

from flask import Flask

app = Flask(__name__)

@app.route('/')
def hello():
    return '''
    <!DOCTYPE html>
    <html lang="ar" dir="rtl">
    <head>
        <meta charset="UTF-8">
        <title>اختبار النظام</title>
        <style>
            body {
                font-family: Arial, sans-serif;
                text-align: center;
                padding: 50px;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                min-height: 100vh;
                margin: 0;
            }
            .container {
                background: rgba(255,255,255,0.1);
                padding: 40px;
                border-radius: 15px;
                display: inline-block;
            }
            h1 { font-size: 3rem; margin-bottom: 20px; }
            p { font-size: 1.2rem; margin: 10px 0; }
            .success { color: #00ff00; font-weight: bold; }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🎉 النظام يعمل!</h1>
            <p class="success">✅ Flask يعمل بنجاح</p>
            <p class="success">✅ Python يعمل بنجاح</p>
            <p class="success">✅ الخادم يعمل بنجاح</p>
            <p>📍 العنوان: http://localhost:5000</p>
            <p>🚀 نظام إدارة الأصول التقنية</p>
        </div>
    </body>
    </html>
    '''

@app.route('/test')
def test():
    return "Test page working!"

if __name__ == '__main__':
    print("🚀 تشغيل اختبار أساسي...")
    print("📍 العنوان: http://localhost:5000")
    print("✅ إذا رأيت هذه الرسالة، فالنظام يعمل")
    
    try:
        app.run(debug=False, host='0.0.0.0', port=5000)
    except Exception as e:
        print(f"❌ خطأ: {e}")
        input("اضغط Enter للمتابعة...")