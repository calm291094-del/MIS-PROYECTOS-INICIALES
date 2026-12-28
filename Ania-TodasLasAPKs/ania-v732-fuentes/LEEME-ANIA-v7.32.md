# ANIA v7.32 — Música, Vídeos y Notas integradas

**Archivo:** `Ania-v7.32-APKLIS-APK-FINAL.apk` — 89.8 MB · versionCode **42** · versionName **7.32**
**Firma:** certificado de la suite (SHA-1 `C043:B0F4:…`) — se instala encima y conserva todos tus datos.
**Manual completo:** `Ania-v7.32-Manual-Completo.pdf` (11 páginas, todo lo que hace la suite).

## Qué trajo esta versión

### 1. Música — reproductor tipo AIMP (`static/js/ania-musica.js`)
- Biblioteca automática: lee **toda la música del móvil** vía MediaStore (puente nativo nuevo **AniaMedia**, `com.ania.app.AniaMediaBridge` compilado a dex).
- Pestañas Biblioteca / Cola / EQ. Búsqueda instantánea dentro de la lista. "+ cola" añade detrás de la pista actual.
- Consola: anterior/pausa/play/siguiente, aleatorio, repetir (lista o pista), volumen.
- **MediaSession**: controles reales en pantalla de bloqueo y auriculares.
- **EQ de 3 bandas** con 5 presets (plano, bajo, vocal, rock, treble) vía WebAudio; velocidad 0.75×–2×; temporizador de sueño 15/30/60 min.
- Sin puente (escritorio/prueba): biblioteca demo con tonos sintetizados.

### 2. Vídeos — reproductor tipo MX Player (`static/js/ania-video.js`)
- Descubre **todas las carpetas con vídeos** (MediaStore, con fallback para Android ≤9) con nº de vídeos y peso.
- Gestos MX: doble toque ±10 s, barrido horizontal para buscar, vertical izquierda = brillo, derecha = volumen, deslizar abajo = cerrar.
- Pantalla completa estirada/ajustada, velocidad cíclica, **bloqueo táctil**, reanudación por vídeo (posición guardada cada 5 s).

### 3. Notas — tipo Notas de tareas (`static/js/ania-notas.js`)
- Notas múltiples con **color (6) + categoría + fijadas + búsqueda global** + exportación a .txt.
- **Ania aprende**: "mis notas", "qué dice la nota X", "busca en mis notas X", "nota: …", "borra la nota X" desde el chat.

### 4. Conector de chat/voz (`static/js/ania-media.js`)
- Gancho `ANIA_MEDIA.intento` al inicio del pipeline (antes del anti-eco, igual que el inventario): música, vídeo y notas responden y obedecen por teclado **y por voz**.

### 5. Nativo
- `AniaMediaBridge.java` (ECJ → D8 → baksmali → smali28 → classes_nuevo31.dex): `aniaMusica()` y `aniaVideos()` → JSON. Registrado como `"AniaMedia"` en MainActivity.smali. Reproducción con URI `content://` de MediaStore.

## Pruebas realizadas (antes de firmar)

Navegador automatizado con la interfaz exacta de la APK + puente simulado (mismo contrato JSON):
- **Música**: cargar biblioteca, tocar/pausar/siguiente/siguiente, estado correcto, EQ por preset, temporizador.
- **Vídeo**: carpetas, apertura, avance de demo, posición persistente (`demo:1: 3 s`), cierre.
- **Notas**: crear por chat y por UI, listar, buscar, citar; persistencia tras recargar.
- **Chat**: "pon música", "pon sin tiempo", "siguiente", "qué estás reproduciendo", "nota: … en la categoría casa", "mis notas", "pon el video tutorial".
- **Regresión**: inventario sigue respondiendo; el anti-eco no bloquea órdenes repetidas.
- **3 fallos reales encontrados y corregidos**: `render()` mal llamado en música, posición demo no guardada, y "pon el video X" secuestrado por música.
- APK: firma v1+v2 verificada, versionCode 42, puente y 4 módulos dentro, GGUF ausente.

## Historial
| Versión | vc | Qué trajo |
|---|---|---|
| 7.30 | 40 | Alarmas2 |
| 7.31 | 41 | Inventario kardex + chat conectado + GGUF fuera (197→90 MB) |
| 7.32 | 42 | Música AIMP + vídeo MX + notas + AniaMedia |

## Código fuente
`Ania-TodasLasAPKs-codigo.zip` → `ania-v732-fuentes/`: los 4 módulos JS, `patch_web_v732.py`,
`repack_v732.py`, `patch_dex_v732.py`, `AniaMediaBridge.java`, portada y manual PDF.
Para una v7.33: edita los módulos, corre `patch_web_v732.py`, `patch_dex_v732.py` y `repack_v732.py`.
