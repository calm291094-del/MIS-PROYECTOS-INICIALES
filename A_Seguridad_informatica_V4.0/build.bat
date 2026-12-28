@echo off
REM Script de construcción para Windows
REM CySec Auditor v3.0 - Build Automation

setlocal enabledelayedexpansion

REM Colores
set RED=[91m
set GREEN=[92m
set YELLOW=[93m
set BLUE=[94m
set NC=[0m

echo %BLUE%=== CySec Auditor v3.0 - Windows Builder ===%NC%
echo.

REM Verificar Python
python --version >nul 2>&1
if errorlevel 1 (
    echo %RED%Error: Python no encontrado%NC%
    echo Por favor instale Python 3.8 o superior desde python.org
    pause
    exit /b 1
)

REM Verificar PyInstaller
python -c "import PyInstaller" 2>nul
if errorlevel 1 (
    echo %YELLOW%Instalando PyInstaller...%NC%
    pip install pyinstaller
)

REM Instalar dependencias
echo %YELLOW%Instalando dependencias...%NC%
pip install -r requirements.txt

REM Limpiar builds anteriores
echo %YELLOW%Limpiando builds anteriores...%NC%
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
if exist __pycache__ rmdir /s /q __pycache__
del /q *.spec *.log 2>nul

REM Construir con PyInstaller
echo %YELLOW%Construyendo ejecutable...%NC%
pyinstaller --clean --noconfirm spec_windows.spec

if errorlevel 1 (
    echo %RED%Error en la construcción%NC%
    pause
    exit /b 1
)

REM Crear directorio portable
echo %YELLOW%Creando versión portable...%NC%
mkdir "dist\CySecAuditor_Portable" 2>nul
xcopy "dist\CySecAuditor\*" "dist\CySecAuditor_Portable\" /E /I /Y

REM Copiar archivos adicionales
copy "README.md" "dist\CySecAuditor_Portable\" >nul 2>&1
copy "MANUAL.md" "dist\CySecAuditor_Portable\" >nul 2>&1

REM Crear batch de inicio
echo @echo off > "dist\CySecAuditor_Portable\Iniciar.bat"
echo echo Iniciando CySec Auditor v3.0... >> "dist\CySecAuditor_Portable\Iniciar.bat"
echo echo. >> "dist\CySecAuditor_Portable\Iniciar.bat"
echo start CySecAuditor.exe >> "dist\CySecAuditor_Portable\Iniciar.bat"
echo pause >> "dist\CySecAuditor_Portable\Iniciar.bat"

REM Comprimir en ZIP
echo %YELLOW%Creando archivo ZIP...%NC%
cd dist
"C:\Program Files\7-Zip\7z.exe" a -tzip CySecAuditor_v3.0_Windows_Portable.zip CySecAuditor_Portable\ >nul 2>&1
if errorlevel 1 (
    powershell Compress-Archive -Path CySecAuditor_Portable -DestinationPath CySecAuditor_v3.0_Windows_Portable.zip
)

cd ..

echo.
echo %GREEN%=== Construcción completada exitosamente! ===%NC%
echo.
echo Archivos generados:
echo   - %BLUE%dist\CySecAuditor\CySecAuditor.exe%NC% ^(ejecutable individual^)
echo   - %BLUE%dist\CySecAuditor_Portable\%NC% ^(carpeta portable^)
echo   - %BLUE%dist\CySecAuditor_v3.0_Windows_Portable.zip%NC% ^(paquete portable^)
echo.

REM Preguntar si abrir carpeta
set /p "open=¿Abrir carpeta de resultados? (S/N): "
if /i "!open!"=="S" (
    start dist
)

pause