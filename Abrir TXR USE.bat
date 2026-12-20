@echo off
rem Abre o TXR USE (editor de save do Tokyo Xtreme Racer).
rem Procura um Python que ja tenha o customtkinter; se nenhum tiver, instala.
cd /d "%~dp0"

for %%P in ("py -3.13" "py -3" "python") do (
    %%~P -c "import customtkinter" >nul 2>&1 && (
        %%~P gui.py
        goto :fim
    )
)

echo customtkinter nao encontrado. Instalando...
py -3 -m pip install customtkinter 2>nul || python -m pip install customtkinter
for %%P in ("py -3" "python") do (
    %%~P -c "import customtkinter" >nul 2>&1 && (
        %%~P gui.py
        goto :fim
    )
)
echo.
echo Nao foi possivel iniciar. Instale o Python 3 (python.org) e rode: pip install customtkinter
pause
goto :eof

:fim
if errorlevel 1 (
    echo.
    echo O programa terminou com erro. Veja a mensagem acima.
    pause
)
