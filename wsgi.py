#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
WSGI Entry Point for Production Deployment
نقطة دخول WSGI للنشر في الإنتاج
"""

import os
import sys
from dotenv import load_dotenv

# تحميل متغيرات البيئة
load_dotenv()

# إضافة المجلد الحالي إلى مسار Python
sys.path.insert(0, os.path.dirname(__file__))

from app import app

# تطبيق إعدادات الإنتاج
app.config['DEBUG'] = False
app.config['TESTING'] = False

if __name__ == "__main__":
    app.run()
