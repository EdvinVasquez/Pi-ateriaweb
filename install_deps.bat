@echo off
REM Crear y activar un virtualenv, luego instalar dependencias (Windows)
python -m venv .venv
ncall .venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r Piñateriaweb\requirements.txt
echo Dependencias instaladas. Activa el virtualenv con: .venv\Scripts\activate
pause
