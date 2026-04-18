@echo off
set "PATH=C:\Program Files\nodejs;%PATH%"
cd /d "%~dp0"
"C:\Program Files\nodejs\npm.cmd" run dev -- --host 0.0.0.0
