@echo off
setlocal
set PROJECT_DIR=%~dp0

:: Verifica se o binário do gateway existe, se não, tenta compilar
if not exist "%PROJECT_DIR%gateway\sory.exe" (
    echo [GATEWAY] Compilando sistema nervoso (Go)...
    cd /d "%PROJECT_DIR%gateway"
    go build -o sory.exe
    cd /d "%PROJECT_DIR%"
)

:: Executa o gateway
"%PROJECT_DIR%gateway\sory.exe" %*
