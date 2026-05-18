cat > /home/mkf-pop/Bureau/bank_system/install_and_build.bat << 'FIN'
@echo off
chcp 65001 >nul
title Installation BankApp

echo ==========================================
echo    INSTALLATION BANK APP - WINDOWS
echo ==========================================
echo.

:: Vérifier si Python est installé
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERREUR] Python n'est pas installe !
    echo Telecharge-le sur : https://www.python.org/downloads/
    echo Coche "Add Python to PATH" pendant l'installation !
    pause
    exit /b 1
)

echo [OK] Python est installe
echo.

:: Installer les dependances
echo Installation des dependances...
pip install --upgrade pip
pip install pyinstaller cryptography Pillow

echo.
echo ==========================================
echo    DEPENDANCES INSTALLEES !
echo ==========================================
echo.

:: Build de l'application
echo Creation de BankApp.exe...
pyinstaller --onefile --noconsole --name="BankApp" ^
  --add-data="server;server" ^
  --add-data="client;client" ^
  --add-data="common;common" ^
  --add-data="database;database" ^
  --add-data="config.ini;." ^
  --add-data="logo.jpg;." ^
  --collect-all sqlite3 ^
  --collect-all cryptography ^
  --hidden-import=tkinter ^
  --hidden-import=tkinter.ttk ^
  --hidden-import=tkinter.scrolledtext ^
  --hidden-import=tkinter.messagebox ^
  --hidden-import=_tkinter ^
  --hidden-import=PIL ^
  --hidden-import=PIL.Image ^
  --hidden-import=PIL.ImageTk ^
  --hidden-import=socket ^
  --hidden-import=threading ^
  --hidden-import=json ^
  --hidden-import=datetime ^
  --hidden-import=hashlib ^
  --hidden-import=secrets ^
  --hidden-import=uuid ^
  --hidden-import=contextlib ^
  --hidden-import=dataclasses ^
  --hidden-import=typing ^
  --hidden-import=os ^
  --hidden-import=sys ^
  --hidden-import=time ^
  --hidden-import=subprocess ^
  main_app.py

echo.
if exist "dist\BankApp.exe" (
    echo ==========================================
    echo    SUCCES ! BankApp.exe est pret !
    echo    Emplacement : dist\BankApp.exe
    echo ==========================================
    start explorer dist
) else (
    echo [ERREUR] Le build a echoue.
)
pause
FIN

echo "✅ Fichier créé : install_and_build.bat"