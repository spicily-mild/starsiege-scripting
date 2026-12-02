@echo off
rem cs_lint.bat: drag one or more .cs files, or a folder of them, onto this file.
rem It runs cs_lint.py (in this folder) on them and keeps the window open. Needs Python 3 (python.org).
setlocal
set "PY=python"
where py >nul 2>nul && set "PY=py -3"
if "%~1"=="" (
  echo Drag .cs files or a folder onto cs_lint.bat, or type:  python cs_lint.py mymap.cs
  echo.
  %PY% -I "%~dp0cs_lint.py" --version
) else (
  %PY% -I "%~dp0cs_lint.py" %*
)
if errorlevel 9009 echo Python was not found: install Python 3 from python.org and tick "Add python.exe to PATH".
echo.
pause
