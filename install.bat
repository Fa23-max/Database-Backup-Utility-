@echo off
REM Database Backup Utility Installation Script for Windows

echo 🚀 Installing Database Backup Utility...

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python is not installed. Please install Python 3.8 or higher.
    pause
    exit /b 1
)

echo ✅ Python is installed

REM Install dependencies
echo 📦 Installing dependencies...
pip install -r requirements.txt

REM Install the package
echo 🔧 Installing database backup utility...
pip install -e .

REM Create necessary directories
echo 📁 Creating backup directories...
if not exist backups mkdir backups
if not exist logs mkdir logs

REM Set up environment file if it doesn't exist
if not exist .env (
    echo ⚙️  Creating environment file...
    copy env.example .env
    echo 📝 Please edit .env file with your configuration
)

echo ✅ Installation completed successfully!
echo.
echo 📋 Next steps:
echo 1. Edit .env file with your database and cloud storage credentials
echo 2. Copy config.yaml.example to config.yaml and customize it
echo 3. Test the installation: python test_backup.py
echo 4. Run your first backup: python db_backup.py backup --help
echo.
echo 📚 Documentation: See README.md for detailed usage instructions
pause
