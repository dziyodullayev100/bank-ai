Write-Host ""
Write-Host " ============================================================" -ForegroundColor Cyan
Write-Host "  Bank AI Onboarding Coach - Ishga tushirilmoqda..." -ForegroundColor Yellow
Write-Host " ============================================================" -ForegroundColor Cyan
Write-Host ""

# Backend
Write-Host " [1/3] Backend (FastAPI) port 8000 ishga tushirilmoqda..." -ForegroundColor Green
Start-Process powershell -ArgumentList "-NoExit -Command `"cd 'd:\Bank AI\backend'; uvicorn main:app --host 0.0.0.0 --port 8000 --reload`"" -WindowStyle Normal

Start-Sleep -Seconds 2

# AI Service
Write-Host " [2/3] AI Service (RAG + Quiz) port 8001 ishga tushirilmoqda..." -ForegroundColor Green
Start-Process powershell -ArgumentList "-NoExit -Command `"cd 'd:\Bank AI\ai_service'; uvicorn main:app --host 0.0.0.0 --port 8001 --reload`"" -WindowStyle Normal

Start-Sleep -Seconds 2

# Frontend
Write-Host " [3/3] Frontend (React + Vite) port 3000 ishga tushirilmoqda..." -ForegroundColor Green
Start-Process powershell -ArgumentList "-NoExit -Command `"cd 'd:\Bank AI\frontend'; npm run dev`"" -WindowStyle Normal

Start-Sleep -Seconds 3

Write-Host ""
Write-Host " ============================================================" -ForegroundColor Cyan
Write-Host "  Barcha servislar ishga tushdi!" -ForegroundColor Green
Write-Host " ============================================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "  Frontend  -->  http://localhost:3000" -ForegroundColor White
Write-Host "  Backend   -->  http://localhost:8000" -ForegroundColor White
Write-Host "  AI Docs   -->  http://localhost:8001/docs" -ForegroundColor White
Write-Host ""
