@echo off
chcp 65001 >nul
title Construir app Claude Uso
cd /d "%~dp0"
echo.
echo  ==== Construyendo la app "Claude Uso" ====
echo  (Cierra el widget actual antes de seguir: clic derecho ^> Salir)
echo.
pause

set PY=py -3
where py >nul 2>nul || set PY=python

echo [1/4] Instalando herramientas...
%PY% -m pip install --upgrade pyinstaller
%PY% -m pip install --upgrade curl_cffi

echo [2/4] Creando ClaudeUso.exe...
%PY% -m PyInstaller --noconfirm --clean --onefile --windowed --name ClaudeUso --icon assets\robot.ico claude_uso.pyw
if not exist "dist\ClaudeUso.exe" (
  echo.
  echo  ERROR: no se pudo crear el .exe. Toma una captura de esta ventana.
  pause
  exit /b 1
)

echo [3/4] Instalando en %LOCALAPPDATA%\ClaudeUso ...
if not exist "%LOCALAPPDATA%\ClaudeUso" mkdir "%LOCALAPPDATA%\ClaudeUso"
copy /y "dist\ClaudeUso.exe" "%LOCALAPPDATA%\ClaudeUso\ClaudeUso.exe" >nul
copy /y "assets\robot.ico" "%LOCALAPPDATA%\ClaudeUso\robot.ico" >nul

echo [4/4] Creando accesos directos (Escritorio, Menu Inicio, Inicio de Windows)...
powershell -NoProfile -ExecutionPolicy Bypass -Command ^
 "$exe=Join-Path $env:LOCALAPPDATA 'ClaudeUso\ClaudeUso.exe'; $s=New-Object -ComObject WScript.Shell;" ^
 "foreach($dir in @([Environment]::GetFolderPath('Desktop'), [Environment]::GetFolderPath('Programs'), [Environment]::GetFolderPath('Startup'))){" ^
 " $l=$s.CreateShortcut((Join-Path $dir 'Claude Uso.lnk')); $l.TargetPath=$exe; $l.WorkingDirectory=(Split-Path $exe); $l.IconLocation=$exe; $l.Save() }"

rem Quita el lanzador antiguo de la carpeta de Inicio (lo reemplaza el acceso directo nuevo)
if exist "%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\iniciar_claude_uso.pyw" del "%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\iniciar_claude_uso.pyw"

echo.
echo  Listo. Abriendo Claude Uso...
start "" "%LOCALAPPDATA%\ClaudeUso\ClaudeUso.exe"
timeout /t 4 >nul
