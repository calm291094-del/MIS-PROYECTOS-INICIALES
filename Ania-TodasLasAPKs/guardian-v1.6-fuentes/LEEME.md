# ANIA GUARDIÁN v1.6 — VER CAPTURAS ya muestra TODO dentro de la APK

**Archivo:** `Ania-Guardian-v1.6-APKLIS-APK-FINAL.apk` · versionCode **7** · versionName **1.6**
**Paquete:** com.aniaguardian.app · misma clave de la suite · se instala encima conservando registro, ajustes, escucha y capturas privadas.

## Lo que arregla esta versión (tu reporte)
**Antes:** al tocar VER CAPTURAS solo salía una lista en TEXTO y la manera de "verlas" era el botón EXPORTAR, que copiaba TODO a la galería de una vez. No se podía mirar nada sin mandarlo a la galería.

**Ahora (el modelo de Ania la asistente):** tocar VER CAPTURAS abre el **visor interno** — una pantalla de la propia APK donde:

- **Tocas un archivo y se ve o suena DENTRO de la app** — sin abrir la galería, sin exportar nada:
  - 📷 **fotos** se muestran a tamaño completo dentro de la APK (ajustadas por si son grandes).
  - 🎥 **videos** se reproducen aquí mismo, con barra de avance/pausa (reproductor nativo VideoView).
  - 🎙 **audios** suenan aquí mismo, también con barra de avance.
- Cada archivo dice su tamaño, fecha y estado: **🔒 solo aquí** o **📤 ya en la galería**.
- **Exportar pasa a ser una decisión tuya, archivo por archivo**: dentro del visor hay el botón **📤 EXPORTAR ESTE A LA GALERÍA** — solo ese archivo sale a Pictures/Music/Movies · AniaGuardian, la copia privada SIEMPRE se queda dentro. Ver un archivo **no exporta nada**.
- El botón global **EXPORTAR TODO** sigue existiendo por si quieres sacar todo lo pendiente de una vez.
- La lista se ordena videos → audios → fotos, del más nuevo al más viejo; al exportar uno, la pantalla se refresca (🔒 → 📤).

## Detalles del visor
- Botón **◀ VOLVER A LA LISTA** (y el botón atrás del móvil también vuelve a la lista).
- El video/audio se detiene al salir o al cambiar de archivo (sin sonidos fantasma).
- Mismo estilo oscuro de la app, con crédito **"v1.6 · solo creado por Carlos Andres Lorenzo Marro"** en el encabezado del visor, igual que en la pantalla principal.
- Si el visor tuviera cualquier problema, muestra un aviso claro en blanco con el error y recuerda que las capturas están a salvo dentro de la APK.

## Verificación antes de firmar
- Compilación 0 errores; dex contiene VisorCapturas con mostrarArchivo/mostrarLista/decodifica, VideoView + MediaController (video y audio dentro) y BitmapFactory (foto dentro).
- MainActivity llama a VisorCapturas desde VER CAPTURAS; la actividad está registrada en el manifiesto (exported=false, retrato).
- Crédito y textos v1.6 en el dex; todo lo de v1.5/v1.4 sigue: crédito del creador, video arreglado (CamcorderProfile), medios privados, exportaAGaleria/por archivo, exportaTodo, listaMedios.
- Firma apksigner v1+v2 OK · vc 7 / 1.6 · zip íntegro.

## Historial
| Versión | vc | Qué trajo |
|---|---|---|
| 1.4 | 5 | Video arreglado + medios privados + exportar a galería |
| 1.5 | 6 | Crédito del creador en la pantalla principal |
| **1.6** | **7** | **Visor interno: ver TODO dentro de la APK; exportar solo si tú decides, uno a uno** |
