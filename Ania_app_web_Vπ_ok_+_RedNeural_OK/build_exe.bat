@echo off
echo Construyendo Ania Chatbot EXE...
echo.

echo Limpiando builds anteriores...
rmdir /s /q build 2>nul
rmdir /s /q dist 2>nul

echo Ejecutando PyInstaller...
pyinstaller --onefile --clean --noconsole ^
  --add-data "templates;templates" ^
  --add-data "static;static" ^
  --add-data "knowledge_base;knowledge_base" ^
  --add-data "model_h5;model_h5" ^
  --add-data "tasks.json;." ^
  --add-data "command_aliases.json;." ^
  --add-data "user_preferences.json;." ^
  --hidden-import=flask ^
  --hidden-import=flask_cors ^
  --hidden-import=tensorflow ^
  --hidden-import=tensorflow.keras ^
  --hidden-import=numpy ^
  --hidden-import=nltk ^
  --hidden-import=netifaces ^
  --hidden-import=uuid ^
  --exclude-module=tkinter ^
  --exclude-module=matplotlib ^
  --name "Ania_Chatbot" ^
  Ania_app_web.py

echo.
echo ¡Compilacion completada!
echo El ejecutable se encuentra en: dist\Ania_Chatbot.exe
echo.
pause