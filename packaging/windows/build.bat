@echo off
setlocal
cd /d "%~dp0..\.."
py -3.12 -m venv build\venv || goto :fail
call build\venv\Scripts\activate.bat
python -m pip install uv==0.8.17 || goto :fail
uv export --frozen --no-hashes --no-emit-project --extra desktop --extra ultron-desktop --extra browser -o build\requirements.txt || goto :fail
uv pip install -r build\requirements.txt pyinstaller==6.11.1 sherpa-onnx==1.12.40 || goto :fail
pushd frontend
call npx -y npm@11.19.0 ci || goto :fail
call npm run build || goto :fail
popd
if exist build\src rmdir /s /q build\src
xcopy src build\src /e /i /q >nul || goto :fail
python packaging\windows\patch_source.py || goto :fail
python -c "from PIL import Image; Image.open('assets/ultron-logo.png').convert('RGBA').save('build/ultron.ico')" || goto :fail
python -c "import openwakeword.utils as u; u.download_models()" || goto :fail
set HF_HOME=%CD%\build\hf
python -c "from faster_whisper import download_model as d; d('tiny.en'); d('base.en')" || goto :fail
set PYTHONPATH=%CD%\build\src;%CD%\packaging\windows
pyinstaller --noconfirm --clean --onedir --windowed --noupx --name Ultron --icon "%CD%\build\ultron.ico" --specpath build --distpath dist --workpath build\work --paths build\src --paths packaging\windows --collect-all ultron --collect-all openwakeword --collect-all faster_whisper --collect-all sherpa_onnx --collect-all ctranslate2 --collect-all edge_tts --collect-submodules uvicorn --collect-submodules pystray --hidden-import voices --hidden-import settings_gui --hidden-import scipy.signal --add-data "%CD%\build\hf;hf" --add-data "%CD%\configs;configs" packaging\windows\launcher.py || goto :fail
xcopy packaging\windows\voices dist\Ultron\voices /e /i /q >nul
> "dist\Ultron\Voice Settings.cmd" echo start "" "%%~dp0Ultron.exe" --settings
start /wait "" dist\Ultron\Ultron.exe --selftest
if errorlevel 1 goto :fail
echo BUILD OK: dist\Ultron\Ultron.exe
exit /b 0
:fail
echo BUILD FAILED
exit /b 1
