[app]

# Información básica de la aplicación
title = Ania Chatbot π
package.name = ania.chatbot.pi
package.domain = com.carloslorenzo
version = 1.0.0
android.numeric_version = 100
author = Carlos Lorenzo Marros

# Recursos visuales
icon.filename = assets/icon.png
presplash.filename = assets/splash.png
orientation = portrait
fullscreen = 0

# Código fuente
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,json,txt,ttf,otf,wav,mp3

# Requerimientos de Python
requirements = 
    python3,
    kivy==2.1.0,
    pillow>=9.0.0,
    pyjnius,
    android,
    openssl,
    requests,
    plyer

# Permisos de Android (solo los necesarios)
android.permissions = 
    INTERNET,
    ACCESS_NETWORK_STATE,
    ACCESS_WIFI_STATE,
    WRITE_EXTERNAL_STORAGE,
    READ_EXTERNAL_STORAGE,
    VIBRATE

# Configuración de Android
android.minapi = 21
android.api = 33
android.ndk = 23b
android.sdk = 33
android.arch = armeabi-v7a,arm64-v8a
android.private_storage = 100
android.bootstrap = sdl2
android.allow_background = 0

# Punto de entrada
android.entrypoint = org.kivy.android.PythonActivity

# Opciones de construcción
build.verbose = 1
build.dir = buildozer_build
build.cache = 1
build.clean_before_build = 1
build.timeout = 1800

# Python
python.version = 3
python.install_destination = private
python.optimize = 1

# Logcat para depuración
logcat = 
    *:S,
    python:D,
    python.stdout:D,
    python.stderr:D,
    SDL:D,
    KIVY:D