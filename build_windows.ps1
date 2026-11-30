$ErrorActionPreference = "Stop"
py -3.11 -m venv .venv
& .\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt pyinstaller
pyinstaller --clean --onefile --name XxKOCMOCxX-Remote host.py
Write-Host "Built: dist\XxKOCMOCxX-Remote.exe"
