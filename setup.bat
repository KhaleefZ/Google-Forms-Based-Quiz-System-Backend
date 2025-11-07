@echo off
echo Setting up Google Quiz Backend...

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo Python is not installed or not in PATH
    echo Please install Python 3.8 or higher
    pause
    exit /b 1
)

REM Create virtual environment
echo Creating virtual environment...
if not exist "venv" (
    python -m venv venv
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Upgrade pip
echo Upgrading pip...
python -m pip install --upgrade pip

REM Install dependencies
echo Installing dependencies...
pip install -r requirements.txt

REM Create credentials directory
if not exist "credentials" (
    echo Creating credentials directory...
    mkdir credentials
)

REM Copy sample credentials file
if not exist "credentials\service-account.json" (
    echo Creating sample service account file...
    echo { > credentials\service-account.json
    echo   "type": "service_account", >> credentials\service-account.json
    echo   "project_id": "your-project-id", >> credentials\service-account.json
    echo   "private_key_id": "your-private-key-id", >> credentials\service-account.json
    echo   "private_key": "your-private-key", >> credentials\service-account.json
    echo   "client_email": "your-service-account-email", >> credentials\service-account.json
    echo   "client_id": "your-client-id", >> credentials\service-account.json
    echo   "auth_uri": "https://accounts.google.com/o/oauth2/auth", >> credentials\service-account.json
    echo   "token_uri": "https://oauth2.googleapis.com/token" >> credentials\service-account.json
    echo } >> credentials\service-account.json
)

REM Check if .env exists
if not exist ".env" (
    echo .env file not found! Please create it from the template.
    echo Required environment variables:
    echo - MONGODB_URI
    echo - GOOGLE_CLIENT_ID
    echo - GOOGLE_CLIENT_SECRET
    echo - SMTP credentials
    pause
    exit /b 1
)

echo.
echo Setup completed successfully!
echo.
echo Next steps:
echo 1. Update the .env file with your actual credentials
echo 2. Replace credentials\service-account.json with your actual Google service account key
echo 3. Run 'run.bat' to start the server
echo.
pause