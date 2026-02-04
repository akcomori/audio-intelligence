#!/bin/bash

################################################################################
# Audio Intelligence - Dashboard Launcher
# Starts the behavioral analysis dashboard server
#
# Usage: ./start-dashboard.sh [OPTIONS]
################################################################################

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../../" && pwd)"
DASHBOARD_DIR="${PROJECT_ROOT}/squads/behavioral-analysis/dashboard"
LOG_FILE="${PROJECT_ROOT}/logs/dashboard.log"

# Defaults
PORT=8000
HOST="localhost"
OPEN_BROWSER=false
VERBOSE=false
SERVER_TYPE="python"  # python or node

################################################################################
# Functions
################################################################################

print_header() {
    echo -e "${BLUE}╔════════════════════════════════════════════════════════════╗${NC}"
    echo -e "${BLUE}║ Audio Intelligence - Dashboard Launcher${NC}"
    echo -e "${BLUE}╚════════════════════════════════════════════════════════════╝${NC}"
}

print_usage() {
    cat << EOF
Usage: $(basename "$0") [OPTIONS]

OPTIONS:
  --port <PORT>                 Server port (default: 8000)
  --host <HOST>                 Server host (default: localhost)
  --open                        Open browser automatically
  --server <TYPE>               Server type: python or node (default: python)
  --verbose                     Verbose output
  --help                        Show this message

EXAMPLES:
  # Start dashboard on default port
  ./start-dashboard.sh

  # Start on port 3000 and open browser
  ./start-dashboard.sh --port 3000 --open

  # Start with Node.js server
  ./start-dashboard.sh --server node --open

EOF
}

log_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

log_debug() {
    if [ "$VERBOSE" = true ]; then
        echo -e "${BLUE}[DEBUG]${NC} $1"
    fi
}

check_port() {
    if lsof -Pi :$1 -sTCP:LISTEN -t >/dev/null 2>&1; then
        return 0
    else
        return 1
    fi
}

check_prerequisites() {
    log_info "Checking prerequisites..."

    case "$SERVER_TYPE" in
        python)
            if ! command -v python3 &> /dev/null; then
                log_error "Python 3 is not installed"
                exit 1
            fi
            log_debug "Python 3 found: $(python3 --version)"
            ;;
        node)
            if ! command -v node &> /dev/null; then
                log_warn "Node.js is not installed"
                log_info "Trying npm http-server..."
                if ! command -v npx &> /dev/null; then
                    log_error "Node.js and npm are not installed"
                    exit 1
                fi
            fi
            ;;
        *)
            log_error "Unknown server type: $SERVER_TYPE"
            exit 1
            ;;
    esac
}

check_dashboard() {
    log_info "Checking dashboard files..."

    if [ ! -d "$DASHBOARD_DIR" ]; then
        log_error "Dashboard directory not found: $DASHBOARD_DIR"
        exit 1
    fi

    local required_files=("index.html" "styles.css" "app.js" "config.yaml")
    for file in "${required_files[@]}"; do
        if [ ! -f "${DASHBOARD_DIR}/${file}" ]; then
            log_error "Missing dashboard file: $file"
            exit 1
        fi
    done

    log_debug "All dashboard files present"
}

setup_logging() {
    mkdir -p "$(dirname "$LOG_FILE")"
    log_debug "Log file: $LOG_FILE"
}

check_port_available() {
    if check_port $PORT; then
        log_warn "Port $PORT is already in use"
        log_info "Waiting for port to become available..."
        sleep 2
        if check_port $PORT; then
            log_error "Port $PORT is still in use"
            log_info "Try: lsof -i :$PORT"
            exit 1
        fi
    fi
}

start_python_server() {
    log_info "Starting Python HTTP server..."
    log_info "Server: http://${HOST}:${PORT}"
    echo ""

    cd "$DASHBOARD_DIR"
    python3 -m http.server $PORT --bind $HOST 2>&1 | tee -a "$LOG_FILE" &
    SERVER_PID=$!

    log_debug "Server PID: $SERVER_PID"
    echo $SERVER_PID > "${DASHBOARD_DIR}/.server.pid"

    # Wait for server to start
    sleep 2

    if ! ps -p $SERVER_PID > /dev/null; then
        log_error "Failed to start server"
        exit 1
    fi

    log_info "Server started successfully (PID: $SERVER_PID)"
}

start_node_server() {
    log_info "Starting Node.js HTTP server..."
    log_info "Server: http://${HOST}:${PORT}"
    echo ""

    cd "$DASHBOARD_DIR"

    if command -v http-server &> /dev/null; then
        http-server -p $PORT -a $HOST 2>&1 | tee -a "$LOG_FILE" &
    else
        npx http-server -p $PORT -a $HOST 2>&1 | tee -a "$LOG_FILE" &
    fi

    SERVER_PID=$!
    log_debug "Server PID: $SERVER_PID"
    echo $SERVER_PID > "${DASHBOARD_DIR}/.server.pid"

    sleep 2

    if ! ps -p $SERVER_PID > /dev/null; then
        log_error "Failed to start server"
        exit 1
    fi

    log_info "Server started successfully (PID: $SERVER_PID)"
}

open_browser() {
    local url="http://${HOST}:${PORT}"

    log_info "Opening browser: $url"

    if [[ "$OSTYPE" == "darwin"* ]]; then
        open "$url"
    elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
        if command -v xdg-open &> /dev/null; then
            xdg-open "$url"
        elif command -v firefox &> /dev/null; then
            firefox "$url" &
        elif command -v chromium &> /dev/null; then
            chromium "$url" &
        else
            log_warn "Could not open browser automatically"
            log_info "Visit manually: $url"
        fi
    else
        log_warn "Could not open browser on this OS"
        log_info "Visit manually: $url"
    fi
}

show_status() {
    echo ""
    echo -e "${BLUE}════════════════════════════════════════════════════════════${NC}"
    echo -e "${GREEN}Dashboard is running!${NC}"
    echo -e "${BLUE}════════════════════════════════════════════════════════════${NC}"
    echo ""
    echo "Access the dashboard:"
    echo "  URL: http://${HOST}:${PORT}"
    echo ""
    echo "Features:"
    echo "  ✓ View person profiles"
    echo "  ✓ Start new analyses"
    echo "  ✓ View behavioral insights"
    echo "  ✓ Export data"
    echo ""
    echo "Next steps:"
    echo "  1. Start a new analysis: Click 'New Analysis' button"
    echo "  2. Upload audio file"
    echo "  3. Select analysis frameworks (DISC, MBTI, Enneagram)"
    echo "  4. View results in real-time"
    echo ""
    echo "Logs: $LOG_FILE"
    echo ""
    echo "Press Ctrl+C to stop the server"
    echo -e "${BLUE}════════════════════════════════════════════════════════════${NC}"
    echo ""
}

cleanup() {
    echo ""
    log_info "Shutting down dashboard..."

    if [ -f "${DASHBOARD_DIR}/.server.pid" ]; then
        PID=$(cat "${DASHBOARD_DIR}/.server.pid")
        if ps -p $PID > /dev/null 2>&1; then
            kill $PID 2>/dev/null || true
            log_info "Server stopped"
        fi
        rm -f "${DASHBOARD_DIR}/.server.pid"
    fi

    log_info "Goodbye!"
}

################################################################################
# Main Script
################################################################################

main() {
    print_header
    echo ""

    # Parse arguments
    while [[ $# -gt 0 ]]; do
        case $1 in
            --port)
                PORT="$2"
                shift 2
                ;;
            --host)
                HOST="$2"
                shift 2
                ;;
            --server)
                SERVER_TYPE="$2"
                shift 2
                ;;
            --open)
                OPEN_BROWSER=true
                shift
                ;;
            --verbose)
                VERBOSE=true
                shift
                ;;
            --help)
                print_usage
                exit 0
                ;;
            *)
                log_error "Unknown option: $1"
                print_usage
                exit 1
                ;;
        esac
    done

    # Setup
    trap cleanup EXIT
    setup_logging
    check_prerequisites
    check_dashboard
    check_port_available

    # Start server
    case "$SERVER_TYPE" in
        python)
            start_python_server
            ;;
        node)
            start_node_server
            ;;
    esac

    # Open browser if requested
    if [ "$OPEN_BROWSER" = true ]; then
        sleep 1
        open_browser
    fi

    # Show status
    show_status

    # Keep running
    wait $SERVER_PID 2>/dev/null || true
}

# Run main function
main "$@"
