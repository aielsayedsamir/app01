@echo off
chcp 65001 >nul
echo ========================================
echo         وثائق النشر على الويب
echo         Web Deployment Documentation
echo         الإصدار النهائي مع النسخ النصية
echo ========================================
echo.

echo الوثائق المتاحة / Available Documents:
echo.
echo === النسخ النصية العربية (الأفضل) / Arabic Text Versions (Best) ===
echo [1] دليل النشر العربي (نصي) - دليل_النشر_العربي_نصي.txt
echo [2] دليل حل المشاكل العربي (نصي) - دليل_حل_المشاكل_العربي_نصي.txt
echo.
echo === النسخ PDF العربية المحدثة / Updated Arabic PDF Versions ===
echo [3] دليل النشر العربي (PDF محدث) - دليل_النشر_العربي_صحيح.pdf
echo [4] دليل حل المشاكل العربي (PDF محدث) - دليل_حل_المشاكل_العربي_صحيح.pdf
echo.
echo === النسخ الإنجليزية / English Versions ===
echo [5] دليل النشر الشامل (إنجليزي) - Web_Deployment_Guide.pdf
echo [6] دليل حل المشاكل (إنجليزي) - Troubleshooting_Guide.pdf
echo.
echo === النسخ PDF العربية القديمة (للمرجع) / Old Arabic PDF Versions ===
echo [7] دليل النشر العربي (PDF قديم) - دليل_النشر_العربي.pdf
echo [8] دليل حل المشاكل العربي (PDF قديم) - دليل_حل_المشاكل_العربي.pdf
echo.
echo === خيارات إضافية / Additional Options ===
echo [9] فتح مجلد الوثائق / Open docs folder
echo [10] عرض معلومات الوثائق / Show document info
echo [11] إنشاء الوثائق مرة أخرى / Recreate documents
echo [0] خروج / Exit
echo.

set /p choice="اختر رقم الوثيقة / Choose document number (0-11): "

if "%choice%"=="1" (
    echo فتح دليل النشر العربي النصي...
    echo Opening Arabic deployment guide (text version)...
    start notepad "docs\دليل_النشر_العربي_نصي.txt"
) else if "%choice%"=="2" (
    echo فتح دليل حل المشاكل العربي النصي...
    echo Opening Arabic troubleshooting guide (text version)...
    start notepad "docs\دليل_حل_المشاكل_العربي_نصي.txt"
) else if "%choice%"=="3" (
    echo فتح دليل النشر العربي PDF المحدث...
    echo Opening updated Arabic deployment guide (PDF)...
    start "" "docs\دليل_النشر_العربي_صحيح.pdf"
) else if "%choice%"=="4" (
    echo فتح دليل حل المشاكل العربي PDF المحدث...
    echo Opening updated Arabic troubleshooting guide (PDF)...
    start "" "docs\دليل_حل_المشاكل_العربي_صحيح.pdf"
) else if "%choice%"=="5" (
    echo فتح دليل النشر الإنجليزي...
    echo Opening English deployment guide...
    start "" "docs\Web_Deployment_Guide.pdf"
) else if "%choice%"=="6" (
    echo فتح دليل حل المشاكل الإنجليزي...
    echo Opening English troubleshooting guide...
    start "" "docs\Troubleshooting_Guide.pdf"
) else if "%choice%"=="7" (
    echo فتح دليل النشر العربي PDF القديم...
    echo Opening old Arabic deployment guide (PDF)...
    start "" "docs\دليل_النشر_العربي.pdf"
) else if "%choice%"=="8" (
    echo فتح دليل حل المشاكل العربي PDF القديم...
    echo Opening old Arabic troubleshooting guide (PDF)...
    start "" "docs\دليل_حل_المشاكل_العربي.pdf"
) else if "%choice%"=="9" (
    echo فتح مجلد الوثائق...
    echo Opening docs folder...
    start "" "docs"
) else if "%choice%"=="10" (
    echo ========================================
    echo معلومات الوثائق / Document Information
    echo ========================================
    echo.
    echo 🌟 النسخ النصية العربية (الأفضل):
    echo • تعرض النصوص العربية بشكل مثالي
    echo • يمكن نسخها وتعديلها بسهولة
    echo • تفتح في Notepad أو أي محرر نصوص
    echo • حجم صغير وسرعة في التحميل
    echo.
    echo 📄 النسخ PDF العربية المحدثة:
    echo • تعرض النصوص العربية بشكل صحيح
    echo • تنسيق جميل ومنظم
    echo • مناسبة للطباعة
    echo.
    echo 📚 النسخ الإنجليزية:
    echo • وثائق شاملة باللغة الإنجليزية
    echo • تعمل بشكل مثالي
    echo.
    echo الإصدار / Version: 2.1.0 - النهائي مع النسخ النصية
    echo التاريخ / Date: 2025-01-14
    echo.
    echo ⚠️ تحذير مهم / Important Warning:
    echo كلمات المرور الافتراضية / Default Passwords:
    echo • admin / admin123 (غيّر فوراً / Change immediately)
    echo • support / support123 (غيّر فوراً / Change immediately)
    echo • user / user123 (غيّر فوراً / Change immediately)
    echo.
    echo 🎯 التوصية / Recommendation:
    echo استخدم النسخ النصية العربية للحصول على أفضل تجربة
    echo Use Arabic text versions for the best experience
    echo.
) else if "%choice%"=="11" (
    echo إعادة إنشاء الوثائق...
    echo Recreating documents...
    if exist create_pdf_guide.bat (
        call create_pdf_guide.bat
    ) else (
        echo ملف إنشاء الوثائق غير موجود
        echo Document creation file not found
    )
) else if "%choice%"=="0" (
    echo وداعاً! / Goodbye!
    exit /b 0
) else (
    echo اختيار غير صحيح! / Invalid choice!
)

echo.
pause
