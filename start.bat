@echo off
title Bank AI Onboarding Coach - Docker Mode
color 0B

echo.
echo  ============================================================
1: echo   Bank AI Onboarding Coach - Docker orqali ishga tushmoqda...
echo  ============================================================
echo.

:: Docker ishlayotganini tekshirish
docker info >nul 2>&1
if %errorlevel% neq 0 (
    echo [XATO] Docker topilmadi yoki ishga tushmagan!
    echo Iltimos, Docker Desktop'ni yoqing.
    pause
    exit /b
)

echo  [1/1] Docker konteynerlar ishga tushirilmoqda...
docker-compose up -d --build

echo.
echo  ============================================================
echo   Barcha servislar Docker ichida ishga tushdi!
echo  ============================================================
echo.
echo   Frontend  --^>  http://localhost:3000
echo   Backend   --^>  http://localhost:8000 (Local Dev faqat)
echo   AI Docs   --^>  http://localhost:8001/docs
echo.
echo   Loglarni ko'rish: docker-compose logs -f
echo   To'xtatish: docker-compose down
echo  ============================================================
echo.
pause
