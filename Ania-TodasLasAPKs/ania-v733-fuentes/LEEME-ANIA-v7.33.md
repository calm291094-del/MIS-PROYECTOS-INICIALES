# ANIA v7.33 — Habilidades nuevas desde repositorios libres

**Archivo:** `Ania-v7.33-APKLIS-APK-FINAL.apk` — versionCode **43** · versionName **7.33**
**Firma:** certificado de la suite — se instala encima de la v7.32 y conserva todos tus datos.
**Método:** investigación de repositorios open source → técnicas portadas a módulos offline.

## Investigación aplicada (repositorios citados)

| Técnica | Repositorio / fuente | Licencia | Cómo lo usa Ania |
|---|---|---|---|
| Corrector ortográfico (edición distancia 1–2) | Peter Norvig, "How to Write a Spelling Corrector" + wolfgarbe/SymSpell (idea) | Dominio público / MIT | `ania-ortografia.js`: candidatos por borrado/transposición/sustitución/inserción |
| Léxico de frecuencia del español | hermitdave/FrequencyWords `es_50k` (OpenSubtitles2016) | CC-BY-SA-4.0 (datos) | 1461 palabras base embebidas (`ania-lexico.js`) |
| Detección de confusas/pares | languagetool-org/Languagetool (reglas estilo) | LGPL | 12 pares ES: haber/a ver, ay/hay/ahí, tubo/tuvo, sino/si no, valla/vaya, echo/hecho, mas/más... |
| Análisis de sentimiento AFINN con negaciones | axa-group/nlp.js (SentimentAnalyzer, soporta ES) + AFINN (F. Å. Nielsen) | MIT / ODbL | `ania-sentimiento.js`: léxico curado −5…+5, negaciones ×0.8 invertidas, intensificadores |
| Generador de QR standalone | kazuhikoarase/qrcode-generator | MIT | `static/js/vendor/qrcode.js` (56 KB), canvas → PNG descargable |
| Arquitectura de habilidades/intenciones | MycroftAI/mycroft-core, leon-ai/leon, rhasspy/rhasspy | Apache-2.0 / MIT / MIT | Patrón de intenciones del conector (misma idea que Adapt/IV3 de Ania) |
| Verificación de datos | axa-group/nlp.js docs v3/v4; páginas GitHub verificadas en línea | — | Formato y soporte ES del sentimiento confirmados |

## Los 5 módulos nuevos (todos offline)

1. **`ania-ortografia.js`** — revisor con tipos de hallazgo: ortografía (sugerencias Norvig), duplicadas, espacios, mayúscula, puntuación, confusas. `aplicaTodo` corrige lo seguro; confusas quedan para decisión humana. Aprende palabras (`localStorage ania_orto_vocab`). **Integrado en transcripciones**: botón ✍ REVISAR + panel con fixes por hallazgo + revisión automática tras cada dictado.
2. **`ania-sentimiento.js`** — AFINN-ES curado, historial de 60 registros, tendencia (media vs últimos 10), pestaña con lectura en vivo.
3. **`ania-conversor.js`** — 6 magnitudes, ~40 unidades (incluye arroba), parsing natural "10 c a f".
4. **`ania-matematica.js`** — shunting-yard: + − × ÷ ^ %, paréntesis, funciones (raiz, sin, cos, tan, log, ln, abs, round, floor, ceil, exp), pi/e, "N% de M".
5. **`ania-util.js`** — modal UTILIDADES (5 pestañas) + conector `ANIA_UTIL.intento` al inicio del pipeline del chat (por teclado y por VOZ): "revisa:", "corrige:", "aprende la palabra X", "como me siento", "me siento ...", "convierte X a Y", "calcula ...", "el N% de M", "genera un qr de X".

## Integraciones con lo existente
- Transcripciones: revisión ortográfica automática al dictar (panel `trRevision`).
- Notas → QR ("desde una nota"), chat → todos los módulos.
- El gancho va ANTES del anti-eco, igual que inventario/media/notas.

## Pruebas realizadas (antes de firmar)
Navegador automatizado con la web exacta de la APK:
- Ortografía: 8 hallazgos detectados (comoestas, avoir→sugerencias, manana→mañana, espacios, mayúscula, puntuación), corrección automática correcta, aprendizaje persistente (1461→1462 palabras, sobrevive a recargas).
- Sentimiento: "estoy muy feliz" → +6 (intensificador ×1.5 ✓), "no estoy triste" → inversión por negación ✓, "tengo mucha ansiedad por las deudas" → −8 ✓, respuestas empáticas ✓.
- Conversor: 3 kg→6.6139 lb ✓, 100 °F→37.78 °C ✓, 2 TB→2000 GB ✓, 10 millas→16.0934 km ✓.
- Cálculo: (3+4)×2=14 ✓, raíz de 144=12 ✓, 15% de 340=51 ✓, 2^10=1024 ✓, sin(pi/2)=1 ✓.
- QR: canvas 177×177 generado y descargable ✓.
- Transcripciones: panel con 8 hallazgos + botones de fix + auto-corrección ✓.
- Chat por voz: revisa:/corrige:/aprende/como me siento/me siento feliz/convierte/calcula/el 15% de 340/qr — 9 de 9 ✓ (tras 2 ajustes: calculadora incondicional y emoji doble).
- Regresión v7.32: música, notas, inventario — en verde ✓.
- APK: autocomprobación del zip, manifest 43/7.33, módulos+lexico+QR dentro, arsc alineado, firma verificada.

## Historial
| Versión | vc | Qué trajo |
|---|---|---|
| 7.31 | 41 | Inventario kardex + chat conectado + GGUF fuera (197→90 MB) |
| 7.32 | 42 | Música AIMP + vídeo MX + notas + puente AniaMedia |
| 7.33 | 43 | Ortografía + ánimo + unidades + cálculo + QR (investigación de repos libres) |
