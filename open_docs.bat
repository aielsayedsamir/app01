@echo off
chcp 65001 >nul
echo ========================================
echo         وثائق النشر على الويب
echo ========================================
echo.

echo الوثائق المتاحة:
echo.
echo [1] دليل النشر الشامل (Web_Deployment_Guide.pdf)
echo [2] دليل حل المشاكل (Troubleshooting_Guide.pdf)
echo [3] فتح مجلد الوثائق
echo [4] إنشاء الوثائق مرة أخرى
echo [0] خروج
echo.

set /p choice="اختر رقم الوثيقة (0-4): "

if "%choice%"=="1" (
    echo فتح دليل النشر الشامل...
    start "" "docs\Web_Deployment_Guide.pdf"
) else if "%choice%"=="2" (
    echo فتح دليل حل المشاكل...
    start "" "docs\Troubleshooting_Guide.pdf"
) else if "%choice%"=="3" (
    echo فتح مجلد الوثائق...
    start "" "docs"
) else if "%choice%"=="4" (
    echo إعادة إنشاء الوثائق...
    call create_pdf_guide.bat
) else if "%choice%"=="0" (
    echo وداعاً!
    exit /b 0
) else (
    echo اختيار غير صحيح!
)

echo.
pause
