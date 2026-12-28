# ANIA TRANSCRIPTOR v1.4 — el dictado que ahora corrige contigo

**Archivo:** `Ania-Transcriptor-v1.4-APKLIS-APK-FINAL.apk` · versionCode **5** · versionName **1.4**
**Paquete:** com.ania.transcriptor · firma: misma clave de la suite (ania.keystore)
**Base:** v1.3 (Vosk español offline + exportación Word/PDF/TXT) — se instala encima sin perder trabajos.

## Qué se implementó (portado de Ania v7.33)

### ✍ Ortografía: el diccionario que señala errores
- **Revisor integrado al editor**: botón **✍ REVISAR** + **revisión automática tras cada frase dictada**.
- Señala y corrige con un toque: ortografía dudosa con sugerencias, palabras repetidas ("de de"), espacios dobles, mayúscula inicial, punto final y pares de confusión (haber/a ver, ay, tubo/tuvo, sino/si no, valla/vaya, echo/hecho, mas/más, *-cion*).
- Corrección automática de lo seguro ("corrige el texto"); las confusas las decides tú.
- **Aprende palabras** tuyas (nombres propios, términos técnicos): "aprende la palabra X" y jamás la señalará de nuevo; se guardan en el teléfono y sobreviven a reinicios.
- Motor: algoritmo de Peter Norvig (edición distancia 1–2, idea SymSpell/MIT) sobre **1461 palabras de frecuencia del español** de hermitdave/FrequencyWords (CC-BY-SA-4.0, OpenSubtitles2016) + vocabulario cubano de la suite + tus palabras.

### 🗣 Comandos de voz nuevos (además de los de v1.3)
- "revisa el texto" / "revisa todo" → análisis con panel de correcciones.
- "corrige el texto" / "corrige todo" → aplica las correcciones automáticas.
- "aprende la palabra X" → enseña una palabra al diccionario.

### 🔧 Arreglos de dictado
- **Espacio tras punto**: antes el dictado pegaba palabras ("muchoasere"); ahora tras punto/signo siempre va espacio.
- **Coma pegada**: "…bola, gracias" en vez de "…bola , gracias".

## Pruebas realizadas (antes de firmar)
Navegador automatizado con la web exacta de la APK y el puente simulado:
- Dictado con errores → panel con 6 hallazgos (comoestas, avoir→sugerencias, manana→mañana, espacios, puntuación) ✓
- Corrección por toque y "corregir lo automático" ✓
- Voz: "revisa el texto", "corrige el texto", "aprende la palabra kalmioptra" (repetir → "ya la sé") ✓
- Persistencia del vocabulario aprendido tras recargar ✓ (1461→1462)
- Espacio tras punto y coma pegada ✓
- Regresión v1.3: exportación Word/PDF/TXT, trabajos, diccionario de reconocimiento — intactos ✓
- APK: versionCode 5 / versionName 1.4 verificada, firma apksigner OK, vosk-es.zip + libvosk.so dentro, sin internet ni GGUF.

## Historial
| Versión | vc | Qué trajo |
|---|---|---|
| 1.1 | 2 | Despertar con el toque en el reactor de runas |
| 1.3 | 4 | Mejoras de exportación y estabilidad |
| **1.4** | **5** | **Ortografía con revisión automática, comandos de voz, palabras aprendidas, arreglos de dictado** |
