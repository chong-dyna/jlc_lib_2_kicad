@echo off
setlocal EnableExtensions EnableDelayedExpansion
chcp 65001 >nul

echo ===============================================
echo   JLC2KiCadLib Environment Precheck ^& Launcher
echo ===============================================

:: --- Set default library root (adjust if needed) ---
set "DEFAULT_LIBROOT=C:\Users\zc242\Documents\KiCad\JLC_Lib"

:: --- Choose Python launcher ---
set "PYCMD=python"
where py >nul 2>&1 && set "PYCMD=py"

:: --- Check Python availability ---
%PYCMD% --version >nul 2>&1
if errorlevel 1 (
  echo [Error] Python not found. Please install Python 3.8+ and retry.
  pause
  exit /b 1
)

:: --- Check pip ---
%PYCMD% -m pip --version >nul 2>&1
if errorlevel 1 (
  echo [Error] pip not found. Please repair the Python installation and ensure pip works.
  pause
  exit /b 1
)

:: --- Check JLC2KiCadLib ---
%PYCMD% -m pip show JLC2KiCadLib >nul 2>&1
if errorlevel 1 (
  echo JLC2KiCadLib not detected, installing...
  %PYCMD% -m pip install -U JLC2KiCadLib
  if errorlevel 1 (
    echo [Error] Failed to install JLC2KiCadLib. Check network access or permissions.
    pause
    exit /b 1
  )
)

:: --- Ensure default directory structure exists ---
if not exist "%DEFAULT_LIBROOT%" mkdir "%DEFAULT_LIBROOT%"
if not exist "%DEFAULT_LIBROOT%\symbol" mkdir "%DEFAULT_LIBROOT%\symbol"
if not exist "%DEFAULT_LIBROOT%\footprint" mkdir "%DEFAULT_LIBROOT%\footprint"
if not exist "%DEFAULT_LIBROOT%\footprint\packages3d" mkdir "%DEFAULT_LIBROOT%\footprint\packages3d"

echo.
echo Precheck complete. Default library root: %DEFAULT_LIBROOT%
echo.

:: --- Run Python importer with the default library root ---
%PYCMD% "%~dp0jlc_import.py" --default-libroot "%DEFAULT_LIBROOT%"
if errorlevel 1 (
  echo.
  echo [Notice] Errors occurred while running the importer. Review the output above.
  pause
  exit /b 1
)

echo.
echo Done. In KiCad add:
echo  - Symbol library:  [lib_root]\symbol\[library_name].kicad_sym
echo  - Footprint library:  [lib_root]\footprint\*.kicad_mod (nickname suggestion: footprint)
echo.
pause
endlocal

