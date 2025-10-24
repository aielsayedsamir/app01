@echo off
chcp 65001 >nul
echo ========================================
echo         وثائق النشر على الويب
echo         Web Deployment Documentation
echo ========================================
echo.

echo الوثائق المتاحة / Available Documents:
echo.
echo === النسخ العربية المحدثة / Updated Arabic Versions ===
echo [1] دليل النشر الشامل (عربي محدث) - دليل_النشر_العربي_صحيح.pdf
echo [2] دليل حل المشاكل (عربي محدث) - دليل_حل_المشاكل_العربي_صحيح.pdf
echo.
echo === النسخ الإنجليزية / English Versions ===
echo [3] دليل النشر الشامل (إنجليزي) - Web_Deployment_Guide.pdf
echo [4] دليل حل المشاكل (إنجليزي) - Troubleshooting_Guide.pdf
echo.
echo === النسخ العربية القديمة / Old Arabic Versions ===
echo [5] دليل النشر العربي (قديم) - دليل_النشر_العربي.pdf
echo [6] دليل حل المشاكل العربي (قديم) - دليل_حل_المشاكل_العربي.pdf
echo.
echo === خيارات إضافية / Additional Options ===
echo [7] فتح مجلد الوثائق / Open docs folder
echo [8] إنشاء الوثائق مرة أخرى / Recreate documents
echo [9] عرض معلومات الوثائق / Show document info
echo [0] خروج / Exit
echo.

set /p choice="اختر رقم الوثيقة / Choose document number (0-9): "

if "%choice%"=="1" (
    echo فتح دليل النشر العربي المحدث...
    echo Opening updated Arabic deployment guide...
    start "" "docs\دليل_النشر_العربي_صحيح.pdf"
) else if "%choice%"=="2" (
    echo فتح دليل حل المشاكل العربي المحدث...
    echo Opening updated Arabic troubleshooting guide...
    start "" "docs\دليل_حل_المشاكل_العربي_صحيح.pdf"
) else if "%choice%"=="3" (
    echo فتح دليل النشر الإنجليزي...
    echo Opening English deployment guide...
    start "" "docs\Web_Deployment_Guide.pdf"
) else if "%choice%"=="4" (
    echo فتح دليل حل المشاكل الإنجليزي...
    echo Opening English troubleshooting guide...
    start "" "docs\Troubleshooting_Guide.pdf"
) else if "%choice%"=="5" (
    echo فتح دليل النشر العربي القديم...
    echo Opening old Arabic deployment guide...
    start "" "docs\دليل_النشر_العربي.pdf"
) else if "%choice%"=="6" (
    echo فتح دليل حل المشاكل العربي القديم...
    echo Opening old Arabic troubleshooting guide...
    start "" "docs\دليل_حل_المشاكل_العربي.pdf"
) else if "%choice%"=="7" (
    echo فتح مجلد الوثائق...
    echo Opening docs folder...
    start "" "docs"
) else if "%choice%"=="8" (
    echo إعادة إنشاء الوثائق...
    echo Recreating documents...
    call create_pdf_guide.bat
) else if "%choice%"=="9" (
    echo ========================================
    echo معلومات الوثائق / Document Information
    echo ========================================
    echo.
    echo النسخ العربية المحدثة / Updated Arabic Versions:
    echo • دليل النشر: شرح مفصل ومبسط لجميع طرق النشر
    echo • دليل المشاكل: حلول شاملة ومفصلة للمشاكل الشائعة
    echo • تحسينات: نصوص أوضح وتنسيق أفضل
    echo.
    echo النسخ الإنجليزية / English Versions:
    echo • Deployment Guide: Complete deployment methods
    echo • Troubleshooting: Comprehensive problem solutions
    echo.
    echo الإصدار / Version: 2.1.0 - محدث
    echo التاريخ / Date: 2025-08-14
    echo.
    echo تحذير مهم / Important Warning:
    echo كلمات المرور الافتراضية / Default Passwords:
    echo • admin / admin123 (غيّر فوراً / Change immediately)
    echo • support / support123 (غيّر فوراً / Change immediately)
    echo • user / user123 (غيّر فوراً / Change immediately)
    echo.
    echo توصية / Recommendation:
    echo استخدم النسخ العربية المحدثة للحصول على أفضل تجربة
    echo Use updated Arabic versions for the best experience
    echo.
) else if "%choice%"=="0" (
    echo وداعاً! / Goodbye!
    exit /b 0
) else (
    echo اختيار غير صحيح! / Invalid choice!
)

echo.
pause
