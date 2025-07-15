#!/bin/bash

# AI Omega Ultra Trading Bot - Installation Script
# This script installs all dependencies and sets up the environment

set -e  # Exit on any error

echo "🚀 AI Omega Ultra Trading Bot - Installation"
echo "============================================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if Python 3.8+ is installed
check_python() {
    print_status "Checking Python version..."
    
    if ! command -v python3 &> /dev/null; then
        print_error "Python 3 is not installed. Please install Python 3.8 or higher."
        exit 1
    fi
    
    python_version=$(python3 -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
    required_version="3.8"
    
    if [[ $(echo "$python_version < $required_version" | bc -l) -eq 1 ]]; then
        print_error "Python $required_version or higher is required. Current version: $python_version"
        exit 1
    fi
    
    print_status "Python $python_version detected ✓"
}

# Check if pip is installed
check_pip() {
    print_status "Checking pip..."
    
    if ! command -v pip3 &> /dev/null; then
        print_error "pip3 is not installed. Please install pip3."
        exit 1
    fi
    
    print_status "pip3 is available ✓"
}

# Create virtual environment
create_venv() {
    print_status "Creating virtual environment..."
    
    if [ ! -d "venv" ]; then
        python3 -m venv venv
        print_status "Virtual environment created ✓"
    else
        print_warning "Virtual environment already exists"
    fi
}

# Activate virtual environment
activate_venv() {
    print_status "Activating virtual environment..."
    source venv/bin/activate
    print_status "Virtual environment activated ✓"
}

# Upgrade pip
upgrade_pip() {
    print_status "Upgrading pip..."
    pip install --upgrade pip
    print_status "pip upgraded ✓"
}

# Install Python dependencies
install_dependencies() {
    print_status "Installing Python dependencies..."
    print_warning "This may take several minutes..."
    
    pip install -r requirements.txt
    print_status "Python dependencies installed ✓"
}

# Install system dependencies (Linux/macOS)
install_system_deps() {
    print_status "Installing system dependencies..."
    
    if [[ "$OSTYPE" == "linux-gnu"* ]]; then
        # Linux
        if command -v apt-get &> /dev/null; then
            sudo apt-get update
            sudo apt-get install -y build-essential python3-dev libffi-dev libssl-dev
        elif command -v yum &> /dev/null; then
            sudo yum install -y gcc python3-devel libffi-devel openssl-devel
        elif command -v dnf &> /dev/null; then
            sudo dnf install -y gcc python3-devel libffi-devel openssl-devel
        fi
    elif [[ "$OSTYPE" == "darwin"* ]]; then
        # macOS
        if command -v brew &> /dev/null; then
            brew install openssl libffi
        else
            print_warning "Homebrew not found. Please install manually if needed."
        fi
    fi
    
    print_status "System dependencies installed ✓"
}

# Create necessary directories
create_directories() {
    print_status "Creating directories..."
    
    mkdir -p data
    mkdir -p logs
    mkdir -p models
    mkdir -p dashboards
    mkdir -p tests
    
    print_status "Directories created ✓"
}

# Set up configuration files
setup_config() {
    print_status "Setting up configuration files..."
    
    # Create secrets file from template if it doesn't exist
    if [ ! -f "config/env_secrets.yaml" ]; then
        cp config/env_secrets.yaml config/env_secrets.yaml.example
        print_warning "Please edit config/env_secrets.yaml with your API keys"
    fi
    
    print_status "Configuration files ready ✓"
}

# Install TA-Lib (optional but recommended)
install_talib() {
    print_status "Installing TA-Lib..."
    
    if [[ "$OSTYPE" == "linux-gnu"* ]]; then
        # Linux
        wget http://prdownloads.sourceforge.net/ta-lib/ta-lib-0.4.0-src.tar.gz
        tar -xzf ta-lib-0.4.0-src.tar.gz
        cd ta-lib/
        ./configure --prefix=/usr
        make
        sudo make install
        cd ..
        rm -rf ta-lib ta-lib-0.4.0-src.tar.gz
        pip install TA-Lib
    elif [[ "$OSTYPE" == "darwin"* ]]; then
        # macOS
        if command -v brew &> /dev/null; then
            brew install ta-lib
            pip install TA-Lib
        else
            print_warning "Homebrew not found. Skipping TA-Lib installation."
        fi
    else
        print_warning "TA-Lib installation skipped for this OS"
    fi
    
    print_status "TA-Lib installation completed ✓"
}

# Set up pre-commit hooks
setup_precommit() {
    print_status "Setting up pre-commit hooks..."
    
    pip install pre-commit
    pre-commit install
    
    print_status "Pre-commit hooks installed ✓"
}

# Download sample data
download_sample_data() {
    print_status "Downloading sample data..."
    
    # This would download sample data files
    # For now, we'll create empty files
    touch data/historical_data.csv
    touch data/macro_data.csv
    touch data/sentiment_data.csv
    
    print_status "Sample data files created ✓"
}

# Main installation function
main() {
    print_status "Starting installation process..."
    
    # Check prerequisites
    check_python
    check_pip
    
    # Install system dependencies
    install_system_deps
    
    # Set up Python environment
    create_venv
    activate_venv
    upgrade_pip
    install_dependencies
    
    # Set up project structure
    create_directories
    setup_config
    
    # Optional installations
    install_talib
    setup_precommit
    download_sample_data
    
    print_status "Installation completed successfully! 🎉"
    echo ""
    echo "Next steps:"
    echo "1. Edit config/env_secrets.yaml with your API keys"
    echo "2. Run: ./scripts/run.sh"
    echo "3. Check the Telegram bot and dashboard"
    echo ""
    echo "For help: python3 src/main_trader.py --help"
}

# Run main function
main "$@"