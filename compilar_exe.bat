@echo off
chcp 65001 >nul
echo ==========================================
echo  Compilando Calculadora a .exe...
echo ==========================================
echo.

where python >nul 2>nul
if errorlevel 1 (
    echo ERROR: no se encontro python en el PATH.
    exit /b 1
)

python -m PyInstaller --noconfirm --clean --onefile --windowed --name Calculadora --icon icono.ico --add-data "icono.ico;." main.py
if errorlevel 1 (
    echo.
    echo ERROR: la compilacion fallo.
    exit /b 1
)

if exist "dist\Calculadora.exe" (
    echo.
    echo OK: dist\Calculadora.exe
    echo El ejecutable es autocontenido; copialo donde quieras y doble clic.
) else (
    echo.
    echo ERROR: no se genero el ejecutable.
    exit /b 1
)