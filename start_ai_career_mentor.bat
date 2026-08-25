@echo off

cd /d "C:\Users\LENOVO\Desktop\MIS PROJE"

echo =====================================
echo AI Career Mentor Baslatiliyor...
echo =====================================

REM Foundry Server arka planda başlat
start "" /MIN cmd /c "foundry server start --port 52502"

REM Server'ın açılması için bekle
timeout /t 8 /nobreak >nul

REM Modelleri yükle
foundry model load phi-4-mini >nul
foundry model load qwen3-embedding-0.6b >nul

REM AI Career Mentor'u başlat
cls
python career_rag.py

pause