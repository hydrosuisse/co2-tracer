@echo off
rem Start the dashboard. Uses "python -m streamlit" so it works even if streamlit.exe is not on the PATH.
cd /d "%~dp0"
python -m streamlit run app.py %*
pause
