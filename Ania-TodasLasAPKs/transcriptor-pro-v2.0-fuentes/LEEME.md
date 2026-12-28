# ANIA TRANSCRIPTOR PRO v2.0 — compilación y pruebas

**APK:** `Ania-Transcriptor-Pro-v2.0-APKLIS-APK-FINAL.apk` · versionCode **6** · versionName **2.0**
**Paquete:** `com.ania.transcriptor` · misma clave `ania.keystore` → instala ENCIMA de la v1.4 conservando trabajos y diccionario · minSdk 24 (Android 7, se exige 8.0+) / target 34 (Android 14)
**Creador:** Carlos Andres Lorenzo Marro

## Qué es

App Android de dictado offline (Vosk español incluido en la APK, WebView sin internet) que ahora convierte la transcripción en **documentos estructurados**: 8 plantillas, formulario de metadatos, generación automática, historial local, PIN, y exportación a Word (.docx real), PDF (con títulos de sección y páginas), TXT y Markdown. La misma web funciona standalone en PC (`Ania-Transcriptor-Pro.html`).

## Estructura del proyecto

```
scripts/transcriptor_pro/
├── apk/                        ← proyecto Android completo
│   ├── AndroidManifest.xml     (vc 6 / 2.0 · RECORD_AUDIO · provider de exportos)
│   ├── ania.keystore           (clave de la suite — copiada de upload/)
│   ├── build.sh                (compila en 8 pasos, firma y verifica)
│   ├── res/                    (iconos mipmaps + strings "Ania Transcriptor Pro" + tema)
│   ├── src/com/ania/transcriptor/
│   │   ├── MainActivity.java   (WebView + permiso de micro — sin cambios, ya era correcto)
│   │   ├── Puente.java         (Vosk offline + DOCX + PDF v2.0 con títulos ■ + .md)
│   │   └── ArchivosTransProvider.java  (comparte los exportados; ahora también .md)
│   └── assets/
│       ├── model/vosk-es.zip   (modelo español 50 MB, va DENTRO de la APK)
│       └── www/                ← LA WEB PRO (todo offline, sin CDNs)
│           ├── index.html      (UI Pro + candado PIN + modales)
│           └── static/js/
│               ├── plantillas.js  (8 plantillas + generador, puro y probado)
│               ├── pro.js         (controlador: dictado, metadatos, historial, PIN, export)
│               ├── ortografia.js  (v1.4: revisión automática al dictar)
│               ├── ania-lexico.js (1461 palabras de frecuencia del español)
│               └── boot-reactor.js(reactor de runas de Ania)
├── test_plantillas.js          (97 comprobaciones Node de las 8 plantillas)
├── empaqueta.py                (genera el HTML standalone + paquete Windows)
└── base_v14/                   (respaldo de las fuentes de la v1.4)
```

## Compilar la APK (Linux con el toolchain de la suite)

```bash
cd /home/z/my-project/scripts/transcriptor_pro/apk
bash build.sh
```

Pasos que ejecuta (verifícalos en el código): aapt2 compile → aapt2 link (min 24 / target 34 / vc 6 / 2.0) → javac `--release 8` con vosk + jna → d8 (un dex) → zip de classes.dex → libvosk.so + libjnidispatch.so sin comprimir (STORED, arm64-v8a y armeabi-v7a) → zipalign 4 → apksigner con `ania.keystore` (pass `ania2026`) → verificación + badging. Salida: `download/Ania-Transcriptor-Pro-v2.0-APKLIS-APK-FINAL.apk` (~55 MB: 50 MB son el modelo de voz).

Requisitos del disco: `tools/jdk`, `tools/android/bt34/android-14` (aapt2, d8, zipalign, apksigner), `tools/android/android-34/android.jar`, `tools/deps/vosk_x` y `tools/deps/jna_x` (classes.jar + jni .so).

## Probar en dispositivo real (checklist de 5-10 min)

1. Instala encima de la v1.4 (no desinstales: conservas trabajos y diccionario). Abre "Ania Transcriptor Pro".
2. Toca el reactor para entrar. Debe verse el chip 🧩 Plantilla y el editor.
3. 🧩 Plantilla → "Acta de reunión de trabajo" → se abre Metadatos → rellena título/fecha/participantes/lugar → Guardar datos.
4. 🎙 DICTAR la primera vez prepara el modelo (20-40 s, solo una vez) y luego escucha. Habla una reunión inventada con decisiones y tareas ("se decidió…", "se encarga de…", "falta…").
5. ✨ GENERAR DOCUMENTO → el editor se convierte en el acta con secciones ■ ASUNTOS / DECISIONES / TAREAS / TRANSCRIPCIÓN COMPLETA. Corrige a mano lo que quieras.
6. 📕 PDF → confirmar → Compartir → WhatsApp/Gmail/cable: verifica que el PDF abre y tiene títulos morados y pie de página.
7. 📄 Word / 📝 TXT / 🔻 Markdown → mismos chequeos (el .md se llama `nombre.md`).
8. 📂 Historial → aparece el documento; ábrelo y bórralo.
9. ⚙ Ajustes → PIN 2580 → Guardar → mata la app → reabre: pide el PIN; entra con 2580 y con ⌫ prueba un PIN malo (debe rechazarlo). Quita el PIN si no lo quieres.
10. Ajustes → marca "limpiar el borrador de voz al exportar" → exporta → el borrador se limpia.
11. Modo avión y repite dictado + exportación: TODO funciona sin internet.
12. Voz con auriculares/bluetooth, y prueba en Android 8/9 y en un 13/14 si tienes varios móviles.

## Probar la web (PC o navegador)

- `download/Ania-Transcriptor-Pro.html` — un solo archivo, todo inline, sin CDN. En Windows usa el paquete `Ania-Transcriptor-Pro-Windows.zip` (INICIAR.bat la abre en ventana propia).
- Diferencia honesta: el dictado por voz (Vosk) es exclusivo de la APK; en PC escribes/pegas y usas plantillas, generación, historial, PIN y exportación (Word/TXT/MD descargan archivos; PDF por "Guardar como PDF" del diálogo de impresión).
- Pruebas automatizadas: `node test_plantillas.js` (97 comprobaciones: secciones, metadatos, Markdown, sin duplicados, sin undefined) y navegador con el flujo completo ya ejecutado (plantilla → metadatos → generar → historial → PIN malo/bueno → sin desbordes a 375px).

## Decisión de ingeniería (honestidad)

El PDF se genera con `android.graphics.pdf` (como la v1.4, probado en tu móvil) en vez del PrintManager: produce el archivo silenciosamente y lo comparte sin diálogos del sistema. jsPDF no se usó para no engordar la APK ni romper el 100% offline con fuentes embebidas. El "borrado de audios" es un ajuste que limpia borrador al exportar: el reconocimiento es en vivo y la app nunca guarda audios — se documentó así en la ficha.
