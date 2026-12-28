# buildozer.spec
[app]
title = Ania GGUF
package.name = ania_gguf
package.domain = com.ania
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,json,gguf
version = 4.0
requirements = python3,kivy,kivymd,pyjnius,android
orientation = portrait
fullscreen = 0
android.permissions = INTERNET,VIBRATE,WAKE_LOCK
android.api = 30
android.minapi = 21
android.sdk = 24
android.ndk = 23b
p4a.branch = master
ios.kivy_ios_url = https://github.com/kivy/kivy-ios
ios.kivy_ios_branch = master
android.accept_sdk_license = True