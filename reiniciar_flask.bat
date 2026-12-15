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
if not defined DATABASE_URL (
    echo ERRO: Configure DATABASE_URL antes de iniciar.
    exit /b 1
)
if not defined SECRET_KEY (
    echo ERRO: Configure SECRET_KEY antes de iniciar.
    exit /b 1
)
echo DATABASE_URL configurada!

echo.
echo Iniciando servidor Flask...
echo.
cd /d "%~dp0"
call .venv\Scripts\activate.bat
python main.py

pause
