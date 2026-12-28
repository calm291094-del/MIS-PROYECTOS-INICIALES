# ANIA PRINCIPAL (com.aniaholguin.app) — estado del código y plan de reconstrucción

## Estado real del código (verificado en diciembre de 2026)

| Versión | versionCode | Qué hay |
|---|---|---|
| v7.28 | 38 | **CÓDIGO FUENTE COMPLETO recuperado** en `an_v728/` (web + puentes Java + scripts de construcción) |
| v7.29 | 39 | APK final disponible (200 MB); código recuperable con baksmali desde la APK |
| v7.30 | 40 | APK final disponible (197 MB, la última instalada); igual que arriba |

## Qué contiene `an_v728/` (copiado de CODIGO-FUENTE-ANIA-v7.28.zip)

```
web/            · index.html (dock Agenda, overlay AgendaViva, sección GGUF)
                · static/js/ania-juegos.js (zombiekalm, mugen 2.3.1, slime 1.4)
                · static/js/ania-agenda.js (módulo AgendaViva)
                · static/js/ania-gguf.js (Cerebro Local GGUF completo)
                · static/agendaviva/ · static/wllama/ (llama.cpp WASM: bundle + wasm)
agendaviva/     · copia independiente de AgendaViva (index.html + AVBridge.java + manifiesto + construye.sh)
java/           · GgugBridge.java → GgufBridge.java (puente nativo del cerebro local)
scripts/        · repack_v728.py, patch_dex_v728.py, fusiona_manual_v728.py
                · classes_nuevo28.dex (el dex parcheado que se inyectó en la APK)
```

Es un proyecto de **parcheo sobre APK base** (no Gradle): los scripts de `scripts/`
regeneran el dex con los puentes nuevos y lo inyectan en la APK firmada. La
interfaz completa vive en `web/` y se copia como assets.

## Cómo subir de v7.28 a v7.30+ con el código al día

1. **Recuperar el estado exacto de v7.30** (opción recomendada, 10 minutos):
   con baksmali (smali/baksmali 2.5.2, ya en el toolchain) sobre
   `Ania-v7.30-APKLIS-APK-FINAL.apk` se obtienen las clases smali completas;
   el HTML/JS de v7.30 está en los assets de esa misma APK (unzip). Con eso se
   reconstruye el workspace completo de v7.30.
2. **Continuar el desarrollo** desde `an_v728/` aplicando los cambios que se
   hicieron en v7.29/v7.30 (voz natural, vision, estabilidad — ver
   `APKLIS-v7.30.txt` y `LEEME-ANIA-v7.30.md` en esta carpeta).
3. **Firmar** siempre con el keystore `ania` (alias ania, clave ania2026) y
   versionCode incremental (la siguiente sería 41).
