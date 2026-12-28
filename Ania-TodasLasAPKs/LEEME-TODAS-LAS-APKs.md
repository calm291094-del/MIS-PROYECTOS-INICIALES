# 🛡 SUITE ANIA — CÓDIGO DE LAS ÚLTIMAS VERSIONES DE TODAS LAS APKs

Este zip reúne el código de las últimas versiones de las APKs de la suite Ania.
El documento companion con la descripción detallada e ideas de mejora es
`Ania-APKs-descripcion-e-ideas.pdf` (va aparte, junto a este zip).

## Contenido

```
├── LEEME-TODAS-LAS-APKs.md            ← este archivo
├── guardian-v1.1/                     ← GUARDIÁN v1.1 — código completo (paquete com.aniaguardian.app, vc 2)
│   ├── apk/Ania-Guardian-v1.1-APKLIS-APK-FINAL.apk
│   ├── src/                           ← manifest, 6 clases Java, recursos, iconos, construir.py, FirmaApk.java
│   └── LEEME-GUARDIAN.md              ← estructura + diagnóstico real de la v1.0 + los 7 arreglos
├── ania-principal/                    ← ANIA PRINCIPAL (com.aniaholguin.app)
│   ├── an_v728/                       ← CÓDIGO FUENTE v7.28 recuperado (web + Java + scripts de parcheo)
│   ├── APKLIS-v7.30.txt               ← descripción publicada de la última versión
│   ├── LEEME-ANIA-v7.30.md            ← notas de la v7.30
│   └── LEEME-RECONSTRUCCION.md        ← estado del código por versión + plan baksmali para v7.29/7.30
└── herramientas/
    └── LEEME-TOOLCHAIN.md             ← aapt2/D8/apksig/JDK + cadena de build + firma de la suite
```

## Estado del código por APK (verificado)

| APK | Última versión | ¿Código? | Dónde |
|---|---|---|---|
| **Ania Guardián** (com.aniaguardian.app) | v1.7 (vc 8) | ✅ COMPLETO | `guardian-v1.7-fuentes/` — visor reescrito (secciones, eliminar/exportar verificados, EXIF, IS_PENDING); anterior en `guardian-v1.6-fuentes/` y `guardian-v1.5-fuentes/`; anteriores en `guardian-v1.4-fuentes/` y `guardian-v1.1/src/` |
| **Ania Transcriptor Pro** (com.ania.transcriptor) | v2.0 (vc 6) | ✅ COMPLETO | `transcriptor-pro-v2.0-fuentes/` — Pro: 8 plantillas, metadatos, historial, PIN, PDF con títulos, Markdown (web completa + fuentes); v1.4 en `transcriptor-v1.4-fuentes/` |
| **Ania principal** (com.aniaholguin.app) | v7.34 (vc 44) | ✅ PARCHE WEB COMPLETO | cambios v7.31-7.32 en `ania-v731-fuentes/` y `ania-v732-fuentes/` (inventario, música, vídeo, notas, puente AniaMedia); v7.34 (carpetas de música, reproductor nativo con MediaSession, ortografía en transcribir) en `ania-v734-fuentes/`; v7.28 completa en `ania-principal/an_v728/` |

## Cómo usar este paquete

- **Para retocar Guardián**: edita `guardian-v1.1/src/`, monta el toolchain según
  `herramientas/LEEME-TOOLCHAIN.md` y corre `construir.py` → sale la APK firmada
  que actualiza la instalada.
- **Para retocar Ania v7.31**: edita `ania-v731-fuentes/ania-inventario.js` o el
  index parcheado, corre `patch_web_v731.py` y `repack_v731.py` → v7.32 firmada.
- **Para retocar Transcriptor v1.4**: edita `transcriptor-v1.4-fuentes/` (web), corre `build.sh` → v1.4 firmada.
- **Para retocar Guardián v1.4**: edita `guardian-v1.4-fuentes/`, corre `construir.py` → v1.4 firmada.
- **Para recuperar el código exacto de la v7.30**: baksmali sobre la APK v7.30
  (ver plan en `ania-principal/LEEME-RECONSTRUCCION.md`).
- El keystore `ania` queda fuera a propósito (es el secreto de la suite).
