@echo off
rem Lance Tokyo Vibes : serveur local + navigateur (le jeu ne marche pas en double-cliquant sur index.html).
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0..\tools\jouer.ps1"
if errorlevel 1 pause
