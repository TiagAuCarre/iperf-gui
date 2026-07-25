@echo off
title Script iPerf3 - Serveur ou Client
echo ================================
echo     Script de test iPerf3
echo ================================
echo.

:choix
set /p mode="Mode (serveur ou client) ? [s/c] : "
if /i "%mode%"=="s" goto serveur
if /i "%mode%"=="c" goto client
echo Option invalide. Tape s ou c.
goto choix

:serveur
echo.
echo Lancement du serveur iPerf3...
iperf3.exe -s
pause
exit

:client
echo.
set /p ip="Adresse IP du serveur : "
set /p streams="Nombre de flux (-P) : "
set /p reverse="Mode reverse (-R) ? [o/n] : "

set rev=
if /i "%reverse%"=="o" set rev=-R

echo.
echo Lancement de la commande :
echo iperf3.exe -c %ip% -P %streams% %rev%
echo.
iperf3.exe -c %ip% -P %streams% %rev%
pause
exit
