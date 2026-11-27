#!/usr/bin/env bash
# ==============================================================================
# run_demo.sh - Interactive Streamlit Web Demo Launcher (Linux / macOS / WSL)
# ==============================================================================
cd "$(dirname "$0")"

echo "========================================================================="
echo "  STARTING 2-D DWT VLSI ARCHITECTURE INTERACTIVE WEB DEMO"
echo "  Based on IEEE TVLSI 2025 Architecture"
echo "========================================================================="

if ! command -v python3 &> /dev/null; then
    echo "[ERROR] python3 could not be found. Please install Python 3.8+."
    exit 1
fi

python3 -c "import streamlit, cv2, numpy, matplotlib" &> /dev/null
if [ $? -ne 0 ]; then
    echo "Installing required packages from requirements.txt..."
    python3 -m pip install -r requirements.txt
fi

echo ""
echo "Launching Streamlit Web App..."
python3 -m streamlit run app.py
