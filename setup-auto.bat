@echo off
chcp 65001 >nul
color 0A
title Setup SpamLog API + Ngrok

echo.
echo ============================================
echo    🚀 SETUP TỰ ĐỘNG SPAMLOG + NGROK
echo ============================================
echo.

REM ============================================
REM BƯỚC 1: Kiểm tra Python
REM ============================================
echo [1/6] Kiem tra Python...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo.
    echo [❌] Python CHUA duoc cai dat!
    echo.
    echo 👉 Lam nhu sau:
    echo    1. Mo Edge/Chrome tren VPS
    echo    2. Truy cap: https://www.python.org/downloads/
    echo    3. Tai va cai dat (NHớ TICK "Add Python to PATH")
    echo    4. Chay lai file nay
    echo.
    pause
    exit /b 1
)
echo [✅] Python OK
python --version

REM ============================================
REM BƯỚC 2: Kiểm tra Git
REM ============================================
echo.
echo [2/6] Kiem tra Git...
git --version >nul 2>&1
if %errorlevel% neq 0 (
    echo.
    echo [❌] Git CHUA duoc cai dat!
    echo.
    echo 👉 Lam nhu sau:
    echo    1. Truy cap: https://git-scm.com/download/win
    echo    2. Tai va cai dat (giu nguyen mac dinh)
    echo    3. Chay lai file nay
    echo.
    pause
    exit /b 1
)
echo [✅] Git OK
git --version

REM ============================================
REM BƯỚC 3: Clone/Pull code
REM ============================================
echo.
echo [3/6] Tai/Update code...
if not exist "api" (
    echo Dang clone code tu GitHub...
    git clone https://github.com/anndzj/SpamLogByTeelez.git temp_spamlog
    if %errorlevel% neq 0 (
        echo [❌] Loi clone code!
        pause
        exit /b 1
    )
    move temp_spamlog\* . >nul 2>&1
    move temp_spamlog\.* . >nul 2>&1
    rmdir temp_spamlog
    echo [✅] Da clone code xong!
) else (
    echo Dang cap nhat code...
    git pull origin main
    echo [✅] Da update code!
)

REM ============================================
REM BƯỚC 4: Cài dependencies
REM ============================================
echo.
echo [4/6] Cai dat dependencies...
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo [⚠️]  Co loi khi cai dat, thu lai...
    pip install flask gunicorn requests pycryptodome protobuf python-telegram-bot
)
echo [✅] Dependencies OK

REM ============================================
REM BƯỚC 5: Kiểm tra ngrok
REM ============================================
echo.
echo [5/6] Kiem tra Ngrok...
if not exist "ngrok.exe" (
    echo.
    echo [❌] Khong tim thay ngrok.exe!
    echo.
    echo 👉 Lam nhu sau:
    echo    1. Tai ngrok: https://bin.equinox.io/c/bNyj1mQVY4c/ngrok-v3-stable-windows-amd64.zip
    echo    2. Giai nen vao thu muc: %CD%
    echo    3. Dam bao co file: %CD%\ngrok.exe
    echo    4. Chay lai file nay
    echo.
    pause
    exit /b 1
)
echo [✅] Ngrok OK

REM ============================================
REM BƯỚC 6: Auth ngrok
REM ============================================
echo.
echo [6/6] Cau hinh Ngrok Auth Token...
ngrok config check >nul 2>&1
if %errorlevel% neq 0 (
    echo.
    echo [❗] Ngrok chua duoc auth!
    echo.
    echo 👉 Lam nhu sau:
    echo    1. Truy cap: https://dashboard.ngrok.com/get-started/your-authtoken
    echo    2. Copy Authtoken cua ban
    echo.
    set /p NGROK_TOKEN="    Dán token vao day: "
    echo.
    if "!NGROK_TOKEN!"=="" (
        echo [⚠️]  Bo qua auth, ngrok se bi gioi han
    ) else (
        ngrok config add-authtoken !NGROK_TOKEN!
        echo [✅] Da auth ngrok!
    )
) else (
    echo [✅] Ngrok da duoc auth!
)

REM ============================================
REM TẠO FILE RUN
REM ============================================
echo.
echo ============================================
echo    ✅ SETUP HOAN TAT!
echo ============================================
echo.

REM Tạo file run.bat
(
echo @echo off
echo chcp 65001 ^>nul
echo color 0A
echo title SpamLog API + Ngrok
echo.
echo echo ============================================
echo echo    🚀 KHOI DONG SPAMLOG API
echo echo ============================================
echo echo.
echo echo [1/2] Dang chay Flask API tren port 5000...
echo start /b python -m flask --app api.app run --host=0.0.0.0 --port=5000
echo timeout /t 3 /nobreak ^>nul
echo echo [2/2] Dang chay Ngrok...
echo echo.
echo echo 👉 URL cua ban se hien o duoi day:
echo echo.
echo ngrok http 5000
echo pause
) > run.bat

echo 📁 Da tao file: run.bat
echo.
echo ============================================
echo    🎉 ĐÃ SẴN SÀNG!
echo ============================================
echo.
echo 👉 ĐỂ CHẠY SERVER:
echo    1. Gõ: run.bat
echo    2. Doi 5 giay
echo    3. Copy URL ngrok hien ra
echo    4. Gửi URL cho bạn bè!
echo.
echo ============================================
echo.

set /p CHAY_NGAY="Ban co muon chay ngay bay gio khong? (Y/N): "
if /i "%CHAY_NGAY%"=="Y" (
    echo.
    echo 🚀 Đang khởi động...
    echo.
    start /b python -m flask --app api.app run --host=0.0.0.0 --port=5000
    timeout /t 3 /nobreak >nul
    ngrok http 5000
) else (
    echo 👉 Khi nào muốn chạy, gõ: run.bat
)

pause
