[app]

# Título de la aplicación
title = Ania Chatbot Local

# Nombre del paquete (debe ser único)
package.name = anialocal

# Nombre del dominio
package.domain = com.ania

# Código fuente principal
source.dir = .

# Directorio con el icono
icon.filename = %(source.dir)s/icon.png

# Versión de la aplicación
version = 2.0.0

# Requerimientos
requirements = python3,kivy,requests,urllib3,chardet,idna,numpy

# Android SDK
android.api = 33
android.minapi = 21
android.sdk = 24
android.ndk = 23b
android.ndk_api = 21

# Permisos
android.permissions = INTERNET

# Características
android.features = 

# Comportamiento de la ventana
fullscreen = 0
orientation = portrait

# Log level
log_level = 2

# Comportamiento de la ventana
window.softinput_mode = resize

# Gráficos
graphics = opengl

# Comportamiento en segundo plano
android.allow_background = false

# Configuración de Buildozer
[buildozer]

# Directorio de salida
build_dir = ./.buildozer

# Log level de buildozer
log_level = 2

# Mensajes en la consola
warn_on_root = 1

# Configuración del empaquetado
android.accept_sdk_license = true
android.skip_update = false

# Incluir archivos de datos
# Asegúrate de incluir tus archivos JSON y el modelo H5
# source.include_exts = py,png,jpg,kv,atlas,json,h5,pkl