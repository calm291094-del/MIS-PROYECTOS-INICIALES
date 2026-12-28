# ANIA v7.30 — arreglo de la notificación + mapa blindado offline

**Archivo:** `Ania-v7.30-APKLIS-APK-FINAL.apk` (197 MB)
**Paquete:** `com.aniaholguin.app` · versionCode **40** · versionName **7.30**
**Firma:** la de siempre (instala encima de la 7.29 sin desinstalar). SHA-256 `E11D:23C9:E328:6E60:DDBF:32D5:4D37:5AAE:4B18:B1E9:E173:9AFB:2D2F:1E80:4F3D:750F`

## Qué se arregló en v7.30

### 1 · La notificación "Ania comprobando la puerta…" ya no se queda pegada
**Causa raíz encontrada leyendo el código nativo:** el servicio de la foto anti-intruso (`ProtegeService`) tenía un mecanismo de seguridad de 8 segundos, pero **solo se activaba después de que la cámara respondiera**. Si la cámara nunca respondía (móvil bloqueado, cámara ocupada por otra app, MIUI/Huawei frenando el arranque de la cámara), el servicio quedaba en primer plano para siempre y la notificación con el icono no se iba nunca.

Tres arreglos en el servicio:
- **Vigía nuevo de 15 segundos**: se activa SIEMPRE al iniciar el servicio, sin importar qué pase con la cámara. A los 15 s apaga el servicio y la notificación sí o sí (clase nueva `ProtegeService$Vigia` en el dex).
- **Canal en importancia MIN** (antes LOW): mientras dura la comprobación ya no aparece ni el iconito en la barra de estado — la foto de intruso sigue funcionando exactamente igual.
- **START_NOT_STICKY**: si el sistema mata el servicio a medias, ya no lo revive con un intento viejo que re-mostraba la notificación.

### 2 · El mapa ya no puede volver a mostrar 403 ni "error de api"
**Lo que dice la auditoría:** el mapa de Ania es 100% offline desde v7.26 (tiles de Cuba + mapa del mundo de 241 países dibujados en canvas, cero URLs online — se comprobó módulo por módulo). Los errores que veías venían de restos de versiones viejas o de cualquier intento suelto de red dentro del WebView.

**Arreglo definitivo (a nivel nativo):** el WebView de Ania ahora **bloquea y responde vacía en local toda petición http/https externa** (`shouldInterceptRequest`). Es técnicamente imposible que la pantalla vuelva a enseñar un 403 o un "error de api": el mapa solo puede cargar lo que vive dentro de la APK. Las funciones que sí usan internet a propósito (respaldo a TU GitHub, modo PC) no pasan por el WebView y siguen igual.

Además: se quitó el botón "🌐 ONLINE" muerto que quedaba oculto en el mapa y se aclararon los mensajes.

### 3 · Auditoría completa de la APK (todo revisado antes de entregar)

| Chequeo | Resultado |
|---|---|
| Sintaxis de los 43 módulos JS (node --check) | ✓ 0 errores |
| Placeholders/TODO/símbolos rotos | ✓ 0 |
| Índice de tiles vs archivos reales | ✓ 2.741 tiles indexados (Cuba + Holguín z8–z16) |
| Clases nuevas en el dex (Vigia · shouldInterceptRequest · AniaExporta) | ✓ |
| Modelo GGUF SmolLM2-135M (100 MB) dentro de la APK | ✓ |
| Motor wllama (llama.cpp WASM) + modelos de visión (tflite) | ✓ |
| Vosk español (voz offline) | ✓ |
| Manifiesto 40 / 7.30, misma firma | ✓ |
| ZIP íntegro · arsc alineado | ✓ |
| Cero recursos externos cargados por el WebView | ✓ bloqueados además |

## Todo lo que trae (resumen de v7.29 + v7.30)
- 🧠 Cerebro neuronal **incluido** (SmolLM2-135M · Q4_K_M · un toque en Ajustes → Cerebro Local GGUF)
- 📤 **Exportar** fotos/vídeos/audios ocultos a la galería del móvil
- ✨ Arranque sin cartelito de versión
- 🗺 Mapa de Cuba + mundo **offline garantizado por diseño**
- 🛡 Anti-intrusos (foto al patrón mal) · escucha 24/7 · Agendaviva · 20 juegos · directorio ETECSA · visión por cámara

## Instalación
Se instala ENCIMA de la 7.29/7.28 (mismo paquete y firma): no pierdes memoria, agenda, alarmas ni el cerebro local (el modelo va dentro de la APK). Tras instalar, abre Ania y prueba: "abre el mapa" y FOTO DE PRUEBA en Protección.
