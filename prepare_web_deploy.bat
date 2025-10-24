@echo off
chcp 65001 >nul
echo ========================================
echo    تحضير الملفات للاستضافة المشتركة
echo ========================================
echo.

echo [1/5] إنشاء مجلد النشر...
if not exist "web_deploy" mkdir web_deploy

echo.
echo [2/5] نسخ الملفات الأساسية...
copy app.py web_deploy\
copy wsgi.py web_deploy\
copy config.py web_deploy\
copy models.py web_deploy\
copy requirements.txt web_deploy\
copy .env web_deploy\
copy .htaccess web_deploy\

echo.
echo [3/5] نسخ المجلدات...
xcopy templates web_deploy\templates\ /E /I /Q
xcopy static web_deploy\static\ /E /I /Q
if exist "tickets" xcopy tickets web_deploy\tickets\ /E /I /Q

echo.
echo [4/5] نسخ ملفات الدعم...
copy support_routes.py web_deploy\
copy public_support.py web_deploy\
copy remote_control.py web_deploy\

echo.
echo [5/5] إنشاء ملف ZIP للرفع...
powershell Compress-Archive -Path "web_deploy\*" -DestinationPath "web_deploy_package.zip" -Force

echo.
echo ========================================
echo ✅ تم تحضير الملفات للنشر!
echo.
echo الملفات جاهزة في:
echo   📁 مجلد: web_deploy\
echo   📦 ملف ZIP: web_deploy_package.zip
echo.
echo خطوات النشر:
echo 1. ارفع web_deploy_package.zip إلى cPanel
echo 2. استخرج الملفات في public_html
echo 3. أنشئ Python App في cPanel
echo 4. ثبت المتطلبات: pip install -r requirements.txt
echo 5. أعد تشغيل التطبيق
echo.
echo بيانات الدخول:
echo   المدير: admin / admin123
echo   فني الدعم: support / support123
echo ========================================
pause
