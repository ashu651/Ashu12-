#!/bin/bash

# AI Omega Ultra Trading Bot - Run Script
# This script starts the trading bot with proper environment setup

set -e  # Exit on any error

echo "🚀 AI Omega Ultra Trading Bot - Starting"
echo "========================================"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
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

print_header() {
    echo -e "${BLUE}[HEADER]${NC} $1"
}

# Check if virtual environment exists
check_venv() {
    if [ ! -d "venv" ]; then
        print_error "Virtual environment not found. Please run ./scripts/install.sh first."
        exit 1
    fi
}

# Activate virtual environment
activate_venv() {
    print_status "Activating virtual environment..."
    source venv/bin/activate
}

# Check configuration
check_config() {
    print_status "Checking configuration..."
    
    if [ ! -f "config/settings.yaml" ]; then
        print_error "Configuration file config/settings.yaml not found."
        exit 1
    fi
    
    if [ ! -f "config/env_secrets.yaml" ]; then
        print_error "Secrets file config/env_secrets.yaml not found."
        print_error "Please copy config/env_secrets.yaml.example to config/env_secrets.yaml and fill in your API keys."
        exit 1
    fi
    
    print_status "Configuration files found ✓"
}

# Check dependencies
check_dependencies() {
    print_status "Checking dependencies..."
    
    python3 -c "import pandas, numpy, sklearn, xgboost, lightgbm, tensorflow, torch" 2>/dev/null || {
        print_error "Some dependencies are missing. Please run ./scripts/install.sh"
        exit 1
    }
    
    print_status "Dependencies check passed ✓"
}

# Create log file with timestamp
setup_logging() {
    print_status "Setting up logging..."
    
    # Create logs directory if it doesn't exist
    mkdir -p logs
    
    # Create log file with timestamp
    LOG_FILE="logs/trader_$(date +%Y%m%d_%H%M%S).log"
    touch "$LOG_FILE"
    
    print_status "Logging to: $LOG_FILE"
}

# Display system information
show_system_info() {
    print_header "System Information"
    echo "📅 Date: $(date)"
    echo "🖥️  OS: $(uname -s)"
    echo "🐍 Python: $(python3 --version)"
    echo "📁 Working Directory: $(pwd)"
    echo "💾 Available Memory: $(free -h | grep '^Mem:' | awk '{print $7}' 2>/dev/null || echo 'N/A')"
    echo "💿 Available Disk: $(df -h . | tail -1 | awk '{print $4}')"
    echo ""
}

# Check if bot is already running
check_running() {
    if pgrep -f "main_trader.py" > /dev/null; then
        print_warning "Trading bot appears to be already running!"
        print_warning "PID: $(pgrep -f 'main_trader.py')"
        
        read -p "Do you want to stop the existing instance and start a new one? (y/N): " -n 1 -r
        echo ""
        if [[ $REPLY =~ ^[Yy]$ ]]; then
            print_status "Stopping existing instance..."
            pkill -f "main_trader.py"
            sleep 2
        else
            print_status "Exiting..."
            exit 0
        fi
    fi
}

# Pre-flight checks
preflight_checks() {
    print_header "Pre-flight Checks"
    
    # Check internet connectivity
    print_status "Checking internet connectivity..."
    if ! ping -c 1 google.com &> /dev/null; then
        print_error "No internet connection. Please check your network."
        exit 1
    fi
    print_status "Internet connectivity ✓"
    
    # Check if exchanges are accessible
    print_status "Checking exchange connectivity..."
    python3 -c "
import requests
try:
    response = requests.get('https://api.binance.com/api/v3/ping', timeout=5)
    print('Binance API accessible ✓')
except Exception as e:
    print('Binance API not accessible ❌')
    
try:
    response = requests.get('https://api.kucoin.com/api/v1/timestamp', timeout=5)
    print('KuCoin API accessible ✓')
except Exception as e:
    print('KuCoin API not accessible ❌')
"
    
    # Check API keys (basic validation)
    print_status "Validating API keys..."
    python3 -c "
import yaml
try:
    with open('config/env_secrets.yaml', 'r') as f:
        secrets = yaml.safe_load(f)
    
    required_keys = ['binance_api_key', 'binance_secret_key']
    missing_keys = [key for key in required_keys if not secrets.get(key)]
    
    if missing_keys:
        print(f'Missing API keys: {missing_keys}')
        exit(1)
    else:
        print('API keys present ✓')
except Exception as e:
    print(f'Error checking API keys: {e}')
    exit(1)
"
}

# Start the bot
start_bot() {
    print_header "Starting AI Trading Bot"
    
    # Start with different modes based on argument
    case "${1:-full}" in
        "full")
            print_status "Starting in full mode (trading + monitoring + interfaces)..."
            python3 src/main_trader.py --mode=full
            ;;
        "simulation")
            print_status "Starting in simulation mode (no real trading)..."
            python3 src/main_trader.py --mode=simulation
            ;;
        "data-only")
            print_status "Starting in data collection mode only..."
            python3 src/main_trader.py --mode=data-only
            ;;
        "backtest")
            print_status "Starting backtesting mode..."
            python3 src/main_trader.py --mode=backtest
            ;;
        *)
            print_error "Unknown mode: $1"
            print_error "Available modes: full, simulation, data-only, backtest"
            exit 1
            ;;
    esac
}

# Cleanup function
cleanup() {
    print_status "Cleaning up..."
    
    # Kill any remaining processes
    pkill -f "main_trader.py" 2>/dev/null || true
    
    print_status "Cleanup completed"
}

# Signal handlers
trap cleanup EXIT
trap 'print_status "Received interrupt signal, shutting down..."; cleanup; exit 1' INT TERM

# Show help
show_help() {
    echo "Usage: $0 [MODE]"
    echo ""
    echo "Modes:"
    echo "  full        - Full trading mode (default)"
    echo "  simulation  - Simulation mode (no real trading)"
    echo "  data-only   - Data collection only"
    echo "  backtest    - Backtesting mode"
    echo ""
    echo "Examples:"
    echo "  $0              # Start in full mode"
    echo "  $0 simulation   # Start in simulation mode"
    echo "  $0 backtest     # Start backtesting"
    echo ""
    echo "Environment variables:"
    echo "  DEBUG=1         # Enable debug mode"
    echo "  SKIP_CHECKS=1   # Skip pre-flight checks"
    echo ""
}

# Main function
main() {
    # Check for help flag
    if [[ "$1" == "-h" ]] || [[ "$1" == "--help" ]]; then
        show_help
        exit 0
    fi
    
    # Show system info
    show_system_info
    
    # Basic checks
    check_venv
    activate_venv
    check_config
    check_dependencies
    setup_logging
    
    # Check if already running
    check_running
    
    # Pre-flight checks (can be skipped with SKIP_CHECKS=1)
    if [[ "$SKIP_CHECKS" != "1" ]]; then
        preflight_checks
    fi
    
    # Start the bot
    print_status "All checks passed! Starting trading bot..."
    echo ""
    print_header "🚀 AI Omega Ultra Trading Bot Active 🚀"
    echo ""
    
    start_bot "$1"
}

# Run main function with all arguments
main "$@"