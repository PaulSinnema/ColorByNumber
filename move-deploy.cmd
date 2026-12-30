@echo off
rem Moves deploy.yml to the folder where GitHub Actions looks for it
cd /d "%~dp0"
if not exist "deploy.yml" (
    echo deploy.yml staat niet in %cd%. Er is niets verplaatst.
    pause
    exit /b 1
)
if not exist ".github\workflows" mkdir ".github\workflows"
move /Y "deploy.yml" ".github\workflows\deploy.yml"
if errorlevel 1 (
    echo Verplaatsen is mislukt.
) else (
    echo Klaar: .github\workflows\deploy.yml
)
pause
