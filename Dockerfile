FROM python:3.11-slim

# تثبيت المتطلبات النظام
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

# إنشاء مستخدم غير root
RUN useradd --create-home --shell /bin/bash app

# تعيين مجلد العمل
WORKDIR /app

# نسخ ملفات المتطلبات
COPY requirements.txt .

# تثبيت المتطلبات
RUN pip install --no-cache-dir -r requirements.txt

# نسخ التطبيق
COPY . .

# إنشاء المجلدات المطلوبة
RUN mkdir -p logs static/uploads tickets

# تغيير ملكية الملفات
RUN chown -R app:app /app

# التبديل للمستخدم غير root
USER app

# تعريض المنفذ
EXPOSE 5000

# تشغيل التطبيق
CMD ["gunicorn", "--config", "gunicorn.conf.py", "wsgi:app"]
