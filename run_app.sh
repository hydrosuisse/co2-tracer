#!/bin/sh
# Start the dashboard (macOS/Linux)
cd "$(dirname "$0")"
python3 -m streamlit run app.py "$@"
