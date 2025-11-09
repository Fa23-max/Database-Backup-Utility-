#!/bin/bash

# Database Backup Utility Installation Script

set -e

echo "🚀 Installing Database Backup Utility..."

# Check if Python 3.8+ is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

# Check Python version
PYTHON_VERSION=$(python3 -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
REQUIRED_VERSION="3.8"

if [ "$(printf '%s\n' "$REQUIRED_VERSION" "$PYTHON_VERSION" | sort -V | head -n1)" != "$REQUIRED_VERSION" ]; then
    echo "❌ Python 3.8 or higher is required. Current version: $PYTHON_VERSION"
    exit 1
fi

echo "✅ Python version check passed: $PYTHON_VERSION"

# Install dependencies
echo "📦 Installing dependencies..."
pip3 install -r requirements.txt

# Install the package
echo "🔧 Installing database backup utility..."
pip3 install -e .

# Create necessary directories
echo "📁 Creating backup directories..."
mkdir -p backups
mkdir -p logs

# Set up environment file if it doesn't exist
if [ ! -f .env ]; then
    echo "⚙️  Creating environment file..."
    cp env.example .env
    echo "📝 Please edit .env file with your configuration"
fi

# Make scripts executable
chmod +x db_backup.py
chmod +x test_backup.py

echo "✅ Installation completed successfully!"
echo ""
echo "📋 Next steps:"
echo "1. Edit .env file with your database and cloud storage credentials"
echo "2. Copy config.yaml.example to config.yaml and customize it"
echo "3. Test the installation: python3 test_backup.py"
echo "4. Run your first backup: python3 db_backup.py backup --help"
echo ""
echo "📚 Documentation: See README.md for detailed usage instructions"
