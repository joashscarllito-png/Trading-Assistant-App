@echo off
cd /d "%~dp0"
set "PATH=C:\Program Files\nodejs;%PATH%"
if exist node_modules rd /s /q node_modules
"C:\Program Files\nodejs\npm.cmd" install
