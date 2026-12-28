# ANIA GUARDIÁN v1.3 — código fuente completo (reconstruible)

**Paquete:** `com.aniaguardian.app` · versionCode 4 · versionName 1.3 · minSdk 24 · targetSdk 34
**APK final:** `apk/Ania-Guardian-v1.3-APKLIS-APK-FINAL.apk` (38 KB, firmada con el keystore `ania`)
**Actualiza directamente a la v1.0/v1.1 instalada** (mismo paquete, mismo certificado: huella C043:B0F4:…).

## Qué cambió en v1.2 y v1.3 (corrige la pantalla negra de la v1.1)

1. **Escudo anti-cierre v2**: si una excepción mata el HILO DE LA INTERFAZ, se
   devuelve al sistema (aviso visible + reinicio automático de la app) — la v1.1
   lo tragaba y eso congelaba la app en pantalla negra. En hilos de fondo sigue
   evitando el cierre (los servicios usan la misma regla).
2. **Pantalla de emergencia**: si algo falla al dibujar la interfaz, se muestra
   una pantalla blanca con el error y el registro — jamás una pantalla negra.
3. **Botón 🩺 DIAGNÓSTICO**: comprueba en el propio móvil Android/API, preferencias,
   permisos de cámara y micrófono, cámaras visibles, administrador, espacio libre y galería.
4. `onResume` refresca el panel; los colores de barra/navegación van en try/catch
   (algunos fabricantes lanzan ahí).
5. **v1.3 — el bug REAL de la pantalla negra**: el helper `boton()` ya añadía cada
   botón al layout y onCreate lo VOLVÍA a añadir (7 dobles altas) →
   `IllegalStateException: The specified child already has a parent`. La v1.1 lo
   tragaba en silencio (pantalla negra congelada) y la v1.2 lo mostraba en la
   pantalla de emergencia. Corregido: una sola alta por vista.
6. **Prueba automática en JVM** (`test_jvm/`): la app se ejecuta de verdad contra
   stubs de Android que aplican la regla exacta del padre único — onCreate,
   diagnóstico, foto completa (camera2→galería), audio, video, admin y escucha:
   los 8 bloques en verde antes de firmar la APK.

## Estructura

```
src/
├── app/src/main/
│   ├── AndroidManifest.xml                  ← permisos, servicios con foregroundServiceType, admin, BOOT
│   ├── java/com/aniaguardian/app/
│   │   ├── Guardia.java                     ← utilidades: guardar a galería (MediaStore), log
│   │   ├── MainActivity.java                ← panel + escudo v2 + interfaz de emergencia + diagnóstico
│   │   ├── EscuchaService.java              ← escucha 24/7 (FGS microphone, segmentos de 5 min)
│   │   ├── IntrusoService.java              ← foto al intruso (FGS camera, vigía 15 s)
│   │   ├── GuardiaAdmin.java                ← DeviceAdminReceiver: cuenta patrones fallidos
│   │   └── ArranqueReceiver.java            ← repone la escucha tras reiniciar
│   └── res/
│       ├── xml/admin_policies.xml           ← políticas del administrador (watch-login, force-lock)
│       └── mipmap-*/ic_launcher.png         ← icono (escudo cian, generado)
├── gen_iconos.py                            ← genera los iconos con PIL
├── construir.py                             ← CADENA COMPLETA: aapt2 → javac → d8 → zip alineado → apksig
└── FirmaApk.java                            ← firma v1+v2 con apksig y verifica
```

## Cómo compilarla de nuevo

1. Toolchain (ver `herramientas/LEEME-TOOLCHAIN.md`): aapt2, android.jar (API 34), r8/D8, apksig y un JDK 21.
2. Editar `construir.py`: rutas `T` (tools), `KEYSTORE` y `SALIDA` apuntan al sandbox; ajústalas a tu máquina.
3. `python3 gen_iconos.py && python3 construir.py` → sale la APK firmada y verificada.

## Diagnóstico real de la v1.0 (verificado descompilando su manifiesto)

La v1.0 YA declaraba `foregroundServiceType` (0xC0, cámara+micrófono combinados) y
los permisos FOREGROUND_SERVICE_MICROPHONE/CAMERA — su manifiesto era correcto.
Los cierres venían de los **flujos sin proteger**: MediaRecorder sin try/catch ni
reintentos, permisos pedidos de uno en uno (doble callback que arrancaba y paraba
la grabación), cámara ocupada sin manejar, sin vigilantes de cierre y sin escudo
global de excepciones. La v1.1 conserva el manifiesto correcto de la v1.0 y añade
los 7 mecanismos anti-cierre en el código.

## Los 7 mecanismos anti-cierre de la v1.1

1. Servicios con `foregroundServiceType="camera|microphone"` (mantenidos de la v1.0).
2. Permisos FOREGROUND_SERVICE_MICROPHONE y FOREGROUND_SERVICE_CAMERA (mantenidos).
3. Todo MediaRecorder en try/catch con reintentos (audio con ajustes mínimos; video reintenta sin audio).
4. Cámara ocupada → mensaje claro, sin cierre.
5. Permisos pedidos en una sola tanda por acción (evita callbacks dobles).
6. Vigías de 15 s que cierran la cámara si no responde.
7. Escudo anti-cierre global (UncaughtExceptionHandler que registra y avisa sin matar el proceso).

## Notas

- Los archivos se guardan en `Pictures/AniaGuardian`, `Music/AniaGuardian`, `Movies/AniaGuardian`.
- En Android ≤9 se pide WRITE_EXTERNAL_STORAGE; en 10+ se usa MediaStore (sin permiso de escritura).
- La escucha 24/7 usa notificación IMPORTANCE_MIN (invisible en la barra).
- El foto-al-intruso puede ser frenado por Android 14 si el servicio arranca 100 % en segundo plano; el código lo registra y sigue.
