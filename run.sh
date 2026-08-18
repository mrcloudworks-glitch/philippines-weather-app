#!/usr/bin/env bash
# ─────────────────────────────────────────────────────────────────
# PhilWeather — One-Click Launcher
# Automatically sets up virtual environment, installs dependencies,
# and launches the Streamlit weather app.
# ─────────────────────────────────────────────────────────────────
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

VENV_DIR="$SCRIPT_DIR/venv"
APP_FILE="app.py"
PORT=8501

# ─── Colors ──────────────────────────────────────────────────────
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m'

info()  { echo -e "${CYAN}[INFO]${NC} $1"; }
ok()    { echo -e "${GREEN}[OK]${NC} $1"; }
warn()  { echo -e "${YELLOW}[WARN]${NC} $1"; }
err()   { echo -e "${RED}[ERROR]${NC} $1"; }

# ─── Check Python ────────────────────────────────────────────────
info "Checking for Python 3..."

PYTHON_CMD=""
for cmd in python3 python; do
    if command -v "$cmd" &>/dev/null; then
        version=$("$cmd" --version 2>&1 | grep -oE '[0-9]+\.[0-9]+')
        major=$(echo "$version" | cut -d. -f1)
        minor=$(echo "$version" | cut -d. -f2)
        if [ "$major" -ge 3 ] && [ "$minor" -ge 9 ]; then
            PYTHON_CMD="$cmd"
            break
        fi
    fi
done

if [ -z "$PYTHON_CMD" ]; then
    err "Python 3.9+ is required but not found."
    err "Please install Python from https://www.python.org/downloads/"
    exit 1
fi

ok "Found $($PYTHON_CMD --version)"

# ─── Check pip ───────────────────────────────────────────────────
info "Checking for pip..."
if ! "$PYTHON_CMD" -m pip --version &>/dev/null; then
    err "pip is not installed."
    err "Run: $PYTHON_CMD -m ensurepip --upgrade"
    exit 1
fi
ok "pip is available"

# ─── Create Virtual Environment ──────────────────────────────────
if [ ! -d "$VENV_DIR" ]; then
    info "Creating virtual environment..."
    "$PYTHON_CMD" -m venv "$VENV_DIR"
    ok "Virtual environment created at $VENV_DIR"
else
    ok "Virtual environment already exists"
fi

# ─── Activate Virtual Environment ────────────────────────────────
info "Activating virtual environment..."
# shellcheck source=/dev/null
source "$VENV_DIR/bin/activate"
ok "Virtual environment activated"

# ─── Install/Update Dependencies ─────────────────────────────────
info "Installing dependencies from requirements.txt..."
pip install --upgrade pip --quiet
pip install -r requirements.txt --quiet
ok "All dependencies installed"

# ─── Launch Application ──────────────────────────────────────────
echo ""
echo -e "${GREEN}╔══════════════════════════════════════════════════╗${NC}"
echo -e "${GREEN}║        🌏 PhilWeather — Starting Up...           ║${NC}"
echo -e "${GREEN}╚══════════════════════════════════════════════════╝${NC}"
echo ""

# Try to open browser after a delay
(
    sleep 4
    if command -v xdg-open &>/dev/null; then
        xdg-open "http://localhost:$PORT" 2>/dev/null || true
    elif command -v open &>/dev/null; then
        open "http://localhost:$PORT" 2>/dev/null || true
    fi
) &

exec streamlit run "$APP_FILE" \
    --server.port "$PORT" \
    --server.headless false \
    --browser.gatherUsageStats false \
    --theme.base "dark" \
    --theme.primaryColor "#2196F3" \
    --theme.backgroundColor "#0B0E17" \
    --theme.secondaryBackgroundColor "#141926" \
    --theme.textColor "#E0E0E0"
