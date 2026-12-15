#!/bin/zsh
cd "$(dirname "$0")" || exit 1
exec .venv/bin/python -m streamlit run app.py --browser.serverAddress 127.0.0.1
