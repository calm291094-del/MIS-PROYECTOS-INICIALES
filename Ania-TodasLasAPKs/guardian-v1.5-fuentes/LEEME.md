# ANIA GUARDIÁN v1.5 — con el crédito de su creador

**Archivo:** `Ania-Guardian-v1.5-APKLIS-APK-FINAL.apk` · versionCode **6** · versionName **1.5**
**Paquete:** com.aniaguardian.app · misma clave de la suite · se instala encima conservando registro, ajustes y capturas privadas.

## Lo nuevo
- **Crédito del creador visible al abrir**: bajo el subtítulo de la pantalla principal ahora aparece, como en todas las apps de la suite, la línea **"solo creado por Carlos Andres Lorenzo Marro"**.
- El subtítulo refleja la versión real: **v1.5 · video arreglado · medios privados + exportar a galería**.

## Todo lo de la v1.4 sigue (verificado en el dex de esta versión)
- **🎥 Video que sí graba**: cámara por CameraInfo, perfil real del dispositivo (CamcorderProfile HIGH→LOW→mínimo), tamaño ajustado a lo que el codificador acepta, reintentos automáticos (con audio → sin audio → 320×240).
- **🔒 Medios DENTRO de la APK**: fotos, audios y videos en la carpeta privada `Android/data/com.aniaguardian.app/files/Guardian/fotos|audios|videos` — sin permisos, invisibles a otras apps, se borran con la desinstalación. También la escucha 24/7 y la foto al intruso.
- **📤 EXPORTAR A GALERÍA**: botón que copia a Pictures/Music/Movies · AniaGuardian vía MediaStore y marca lo ya exportado (sin duplicar). La copia privada siempre se conserva.
- **📂 VER CAPTURAS**: lista interna con tamaño, fecha y estado 🔒 privado / 📤 exportado.
- Anti-intruso por patrón fallado, escucha 24/7 por segmentos, administrador de dispositivo y diagnóstico.

## Pruebas realizadas antes de firmar
- Compilación completa 0 errores (javac JDK 17 → d8 → zip alineado → firma v1+v2).
- Dex verificado: crédito "Carlos Andres Lorenzo Marro" y texto v1.5 presentes; carpetaPrivada, guardaMedio, exportaAGaleria, exportaTodo, listaMedios, CamcorderProfile, eligeCamaraId y el botón EXPORTAR intactos.
- Badging: versionCode 6 / versionName 1.5, minSdk 24, targetSdk 34.

## Historial
| Versión | vc | Qué trajo |
|---|---|---|
| 1.3 | 4 | Estabilidad y diagnóstico |
| 1.4 | 5 | Video arreglado + medios privados + exportar a galería |
| **1.5** | **6** | **Crédito del creador en la pantalla principal** |
