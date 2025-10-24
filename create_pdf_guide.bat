@echo off
chcp 65001 >nul
echo ========================================
echo       إنشاء دليل النشر PDF
echo ========================================
echo.

echo [1/3] تفعيل البيئة الافتراضية...
if exist "venv\Scripts\activate.bat" (
    call venv\Scripts\activate.bat
    echo ✅ تم تفعيل البيئة الافتراضية
) else (
    echo ⚠️ البيئة الافتراضية غير موجودة، سيتم استخدام Python العام
)

echo.
echo [2/3] إنشاء ملف PDF...
python -c "
import os
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, cm
from reportlab.lib import colors
from reportlab.lib.enums import TA_RIGHT, TA_CENTER, TA_LEFT
from datetime import datetime

# إنشاء مجلد docs
if not os.path.exists('docs'):
    os.makedirs('docs')

# إنشاء المستند
doc = SimpleDocTemplate('docs/Web_Deployment_Guide.pdf', pagesize=A4, rightMargin=2*cm, leftMargin=2*cm, topMargin=2*cm, bottomMargin=2*cm)

# الأنماط
styles = getSampleStyleSheet()
title_style = ParagraphStyle('Title', parent=styles['Title'], fontSize=24, spaceAfter=30, alignment=TA_CENTER, textColor=colors.darkblue)
heading_style = ParagraphStyle('Heading', parent=styles['Heading1'], fontSize=18, spaceAfter=20, spaceBefore=20, textColor=colors.darkgreen)
normal_style = ParagraphStyle('Normal', parent=styles['Normal'], fontSize=12, spaceAfter=12, leading=18)

# المحتوى
story = []
story.append(Paragraph('Web Deployment Guide', title_style))
story.append(Paragraph('IT Asset Management System', title_style))
story.append(Spacer(1, 0.5*inch))
story.append(Paragraph(f'Creation Date: {datetime.now().strftime(\"%Y-%m-%d\")}', normal_style))
story.append(Paragraph('Version: 2.0.0', normal_style))
story.append(PageBreak())

# المحتوى الرئيسي
content = [
    ('1. Introduction', 'This guide explains how to deploy the IT Asset Management System on the web with multiple deployment methods.'),
    ('2. Quick Start', 'For Railway: Create account → Connect GitHub → Deploy automatically'),
    ('3. Heroku Deployment', 'Run deploy_heroku.bat file for automatic deployment'),
    ('4. Shared Hosting', 'Run prepare_web_deploy.bat then upload to cPanel'),
    ('5. Security', 'Change SECRET_KEY and default passwords immediately'),
    ('6. Troubleshooting', 'Check error logs and verify database connections')
]

for title, desc in content:
    story.append(Paragraph(title, heading_style))
    story.append(Paragraph(desc, normal_style))
    story.append(Spacer(1, 0.2*inch))

# بناء المستند
doc.build(story)
print('✅ PDF created successfully: docs/Web_Deployment_Guide.pdf')
"

echo.
echo [3/3] التحقق من إنشاء الملف...
if exist "docs\Web_Deployment_Guide.pdf" (
    echo ✅ تم إنشاء ملف PDF بنجاح!
    echo 📁 الموقع: docs\Web_Deployment_Guide.pdf
) else (
    echo ❌ فشل في إنشاء ملف PDF
)

echo.
echo ========================================
pause
