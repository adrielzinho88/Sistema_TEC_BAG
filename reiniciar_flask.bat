@echo off
echo ============================================================
echo REINICIANDO SERVIDOR FLASK - SISTEMA TEC BAG
echo ============================================================
echo.
echo Parando processos Python existentes...
taskkill /F /IM python.exe 2>nul
timeout /t 2 /nobreak >nul

echo.
echo Configurando variavel de ambiente DATABASE_URL...
set DATABASE_URL=postgresql://postgres:i7bu432026@localhost:5432/TEC_BAG.PSQL
echo DATABASE_URL configurada!

echo.
echo Iniciando servidor Flask...
echo.
cd /d "%~dp0"
call .venv\Scripts\activate.bat
python main.py

pause
