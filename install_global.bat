@echo off
setlocal
set "targetDir=C:\Users\Kayqu\OneDrive\Área de Trabalho\Python_Sory"

echo [SORY] Iniciando registro de comando GLOBAL...

:: 1. Garantir que o diretório existe
if not exist "%targetDir%" (
    echo [ERRO] Diretorio do projeto nao encontrado em %targetDir%
    pause
    exit /b
)

:: 2. Adicionar ao PATH do usuário via PowerShell (evita duplicatas e é mais seguro)
powershell -Command "$oldPath = [Environment]::GetEnvironmentVariable('Path', 'User'); if ($oldPath -notlike '*%targetDir%*') { [Environment]::SetEnvironmentVariable('Path', $oldPath + ';%targetDir%', 'User'); echo '[OK] Caminho adicionado ao PATH.' } else { echo '[AVISO] Caminho ja existe no PATH.' }"

echo.
echo [SUCESSO] Comando 'sory' agora eh global!
echo [!] IMPORTANTE: Feche todos os seus terminais (CMD/PowerShell) e abra-os novamente para as mudanças terem efeito.
echo.
pause
