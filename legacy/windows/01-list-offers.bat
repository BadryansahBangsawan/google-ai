@echo off
chcp 65001 >nul
title List offers (no purchase)
cd /d "%~dp0..\.."
set PYTHONIOENCODING=utf-8
echo ============================================
echo   List Plan A offer metadata (NO purchase)
echo ============================================
python ultra0.py --catalog-only
echo.
pause