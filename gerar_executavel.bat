@echo off
REM ============================================================
REM  Gerador do executavel - Calculadora de Metragem Linear
REM  Duplo-clique neste arquivo para criar o .exe automaticamente.
REM  Requisito: Python instalado (https://www.python.org/downloads/
REM  - marque "Add python.exe to PATH" durante a instalacao).
REM ============================================================

setlocal
cd /d "%~dp0"

echo Verificando o Python...
where python >nul 2>nul
if errorlevel 1 (
    echo.
    echo [ERRO] Python nao foi encontrado no seu computador.
    echo Instale o Python em https://www.python.org/downloads/
    echo Durante a instalacao, marque a opcao "Add python.exe to PATH".
    echo Depois rode este arquivo novamente.
    echo.
    pause
    exit /b 1
)

echo Instalando dependencias (pypdf, reportlab, pyinstaller, pywin32)...
python -m pip install --upgrade pip >nul
python -m pip install -r requirements.txt
if errorlevel 1 (
    echo [ERRO] Falha ao instalar as dependencias.
    pause
    exit /b 1
)

REM Corrige um bug comum do pywin32 que causa o erro
REM "EndUpdateResourceW: A area de dados transferida... e muito pequena"
python -m pip install --upgrade pywin32 >nul
for /f "delims=" %%p in ('python -c "import sysconfig,os;print(os.path.join(sysconfig.get_paths()[\"scripts\"],\"pywin32_postinstall.py\"))"') do set "PYWIN32FIX=%%p"
if exist "%PYWIN32FIX%" (
    python "%PYWIN32FIX%" -install >nul 2>nul
)

echo.
echo Gerando o executavel (pode levar 1-2 minutos)...
echo Se o seu antivirus/Windows Defender estiver ativo, ele pode travar
echo esse processo. Se der erro, adicione esta pasta como excecao no
echo antivirus e rode este arquivo novamente.
echo.
python -m PyInstaller --noconfirm --onefile --windowed --noupx ^
    --name "CalculadoraDeArtes" ^
    main.py

if errorlevel 1 (
    echo.
    echo [ERRO] Falha ao gerar o executavel.
    echo Causas mais comuns e solucoes:
    echo  1) Antivirus/Windows Defender bloqueando o PyInstaller:
    echo     adicione esta pasta como excecao e tente novamente.
    echo  2) Rode este arquivo como Administrador (botao direito ^>
    echo     Executar como administrador^).
    echo  3) Apague as pastas "build" e "dist" desta pasta e tente de novo.
    pause
    exit /b 1
)

echo.
echo Copiando o executavel para a pasta atual...
copy /Y "dist\CalculadoraDeArtes.exe" "CalculadoraDeArtes.exe" >nul

echo.
echo ============================================================
echo  Pronto! O arquivo CalculadoraDeArtes.exe foi criado nesta pasta.
echo  Voce pode dar duplo-clique nele para abrir o programa.
echo ============================================================
echo.
pause
