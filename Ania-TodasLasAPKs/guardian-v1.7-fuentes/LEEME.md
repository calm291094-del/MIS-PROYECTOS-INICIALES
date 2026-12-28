# ANIA GUARDIÁN v1.7 — visor de capturas reescrito de raíz

**Archivo:** `Ania-Guardian-v1.7-APKLIS-APK-FINAL.apk` · versionCode **8** · versionName **1.7**
**Paquete:** com.aniaguardian.app · misma clave de la suite · minSdk 24 / target 34 (Android 7 → 14) · se instala encima conservando registro, ajustes, escucha y capturas privadas.

## Diagnóstico de la causa raíz (por qué la v1.6 fallaba de verdad)

**1 · El visor se colgaba / pantalla blanca — CRASH confirmado en el código.**
En `VisorCapturas` v1.6, el método `fila()` hacía `raiz.addView(fila)` **por dentro** y `mostrarLista()` volvía a añadir la MISMA vista dentro del ScrollView (`cuerpo.addView(fila(...))`). Una vista de Android no puede tener dos padres: la segunda `addView` lanza `IllegalStateException: The specified child already has a parent`. Con **cero** capturas el método salía antes (por eso "parecía funcionar vacío"); con **una o más** capturas el catch lo mandaba a la pantalla blanca de emergencia. Eso es exactamente "se cuelga o muestra en blanco". En v1.7 cada vista se añade UNA sola vez, por su contenedor (`filaDe()` ya no se auto-añade; verificado con grep: 0 `raiz.addView(fila…)` en código).

**2 · El toast falso "La foto se guardó en la galería" — encontrado y corregido.**
`MainActivity` (foto de prueba) mostraba "📸 Guardada en la galería (AniaGuardian)" aunque `Guardia.guardaFoto()` guarda en la carpeta PRIVADA de la app, nunca en la galería. Ahora dice "📸 Guardada DENTRO de la app (mírala en VER CAPTURAS)". Además se auditaron TODOS los toasts de la app: los de exportar/borrar ahora solo dicen "ok" si el resultado proviene de una operación verificada.

**3 · Exportación sin garantías — reescrita con el patrón correcto.**
`exportaAGaleria` antes hacía `insert` + escribir sin `IS_PENDING` y sin verificar nada después. Ahora: **IS_PENDING=1 → escribir por bloques (streaming, sin cargar el archivo en memoria) → IS_PENDING=0 → verificación real** (query de `SIZE` en MediaStore comparado con el tamaño del origen; en Android 9-, comparación de `length()` del archivo copiado). Si falla, devuelve "fallo: <motivo>" y queda en `Log.e` — el toast jamás dice éxito sin verificación. Nuevo `exportaADescargas` (Download/AniaGuardian) con el mismo patrón y verificación.

## Qué trae el visor v1.7 (reescrito completo)

- **Tres secciones con encabezado, SIEMPRE visibles**: 📷 FOTOS · 🎥 VIDEOS · 🎙 AUDIOS, cada una con contador, ordenadas de lo más reciente a lo más viejo DENTRO de cada sección. Una sección vacía muestra **"Sin elementos"** dentro de la sección — nunca se oculta ni rompe el layout.
- **Clasificación real por MIME/extensión** (`Guardia.mimeDe`: image/*, video/*, audio/*; la carpeta solo desempata).
- **Acciones por ítem, visibles y tocables** (no long-press): en cada fila y en cada pantalla de vista hay **🗑 ELIMINAR** (diálogo de confirmación; borra el archivo privado Y sus copias exportadas en galería/Descargas; refresca la lista; verifica que se borró) y **⬆️ EXPORTAR A DESCARGAS** (Download/AniaGuardian, verificado por tamaño). El visor conserva **📤 EXPORTAR A LA GALERÍA** (Pictures/Music/Movies · AniaGuardian) y **EXPORTAR TODO**.
- **Fotos bien vistas**: decodificación en hilo de fondo, `inSampleSize` según el ancho de pantalla, **reintentos ante OutOfMemoryError** (escala doble hasta 4 intentos) y **orientación EXIF** corregida (`android.media.ExifInterface`, framework, sin dependencias).
- **Video y audio DENTRO de la APK**: reproductor nativo con MediaController (avance/pausa), auto-play al abrir, error manejado con mensaje, `stopPlayback()` en salir/destruir, pausa en `onPause`.
- **Toda la I/O en hilo de fondo** (un solo `ExecutorService`); la UI se toca solo en el hilo principal; el executor se cierra en `onDestroy`.
- Atrás (botón del sistema) vuelve de la vista a la lista. Crédito "v1.7 · solo creado por Carlos Andres Lorenzo Marro".

## Notas técnicas honestas

- **No hay RecyclerView/Glide/Coil/FileProvider en esta app**: Ania Guardián se construye SIN Gradle ni dependencias (aapt2 + d8 + apksigner, UI 100% programática). Añadir androidx requeriría rehacer todo el sistema de build; el equivalente correcto aquí es LinearLayout dentro de ScrollView (en el volumen real de capturas de esta app es el diseño adecuado) y las utilidades del framework (ExifInterface, BitmapFactory, MediaStore). Los toasts/verificaciones reales no dependen de eso.
- **Permisos**: el visor lee SOLO almacenamiento específico de la app (`getExternalFilesDir`) — **no necesita ni un permiso** (esa es la forma correcta en Android 7→14: app-specific storage no requiere READ_EXTERNAL_STORAGE ni READ_MEDIA_*). Las exportaciones son inserciones de ítems PROPIOS en MediaStore (tampoco requieren permiso en Android 10+; en Android 9- usa WRITE_EXTERNAL_STORAGE, ya declarado y pedido por la app). El flujo de permisos runtime existente de MainActivity usa la API clásica (requestPermissions) porque no hay androidx; funciona en 7→14.
- **onActivityResult / FileProvider**: no aplican — no se abre ninguna cámara externa ni se comparten URIs entre apps; la exportación escribe directamente en Descargas/galería.
- **Android 9- (API 24-28)**: exports a carpetas públicas (Pictures/Movies/Music/Download · AniaGuardian) con verificación de tamaño; el borrado de copias usa archivos directos.

## Verificación antes de firmar (lo que se comprobó aquí)

1. Compilación: 0 errores (javac 7 fuentes, API 34); firmada apksigner v1+v2 OK.
2. Dex (11/11 comprobaciones): visor reescrito, secciones + "Sin elementos", exportaADescargas/borraCaptura/olvidaExportado/mimeDe, `is_pending`, `Downloads`/AniaGuardian, ExifInterface, toast honesto "Guardada DENTRO de la app", diálogo "Eliminar captura", crédito, v1.7, y TODO lo de v1.6/1.4 sigue (CamcorderProfile, medios privados, anti-intruso, escucha 24/7).
3. Anti-doble-padre: grep confirma que ninguna fila se auto-añade; 24 addView revisados uno a uno (cada vista, un solo padre).
4. Sin TODO/FIXME/placeholder (los 2 matches eran la palabra española "TODO" y un comentario histórico).
5. `leeTodo` (carga completa en memoria) eliminada — hoy todo es streaming por bloques.
6. versionCode 8 / versionName 1.7 en badging; zip íntegro; resources.arsc sin comprimir y alineado a 4.

## Checklist de pruebas manuales en tu móvil (5-10 min)

**Visor / secciones**
1. Abre la app → 📂 VER CAPTURAS → deben verse las TRES secciones con encabezado y contador (📷 FOTOS · 🎥 VIDEOS · 🎙 AUDIOS), aunque alguna esté vacía ("Sin elementos").
2. Toca una foto → se ve derecha (gira el móvil… ojo: la app es retrato fijo; verifica orientación correcta de la imagen). ◀ VOLVER A LA LISTA y botón atrás funcionan.
3. Toca un video → se reproduce DENTRO de la APK con barra de avance; pausa y sigue. Vuelve atrás: sin sonido fantasma.
4. Toca un audio → suena igual. Pon otro: el anterior se detiene.

**Acciones por ítem**
5. En una fila: toca ⬆️ → toast "ok: … → Download/AniaGuardian" SOLO si de verdad quedó; abre la app Archivos/Descargas → AniaGuardian y confirma tamaño igual al mostrado.
6. En el visor de un ítem: 📤 EXPORTAR A LA GALERÍA → galería → álbum AniaGuardian (Pictures/Music/Movies). El estado de la fila pasa a "📤 exportada".
7. Toca 🗑 → aparece confirmación → Eliminar → toast "ok: … borrado"; el ítem desaparece de la lista y (si lo habías exportado) también de galería/Descargas. Con "Cancelar" no borra nada.
8. Exporta un archivo DOS veces: la segunda puede crear "nombre-1" (MediaStore) — es comportamiento del sistema, no error.

**Toast honesto**
9. Toma una foto de prueba → debe decir "📸 Guardada DENTRO de la app…" y NO "en la galería"; la foto aparece en VER CAPTURAS.

**Robustez**
10. Mata la app desde multitarea y reabre VER CAPTURAS (reinicio limpio). Deniega permisos de cámara/micrófono: la app lo dice en claro; el visor sigue funcionando (no necesita permisos). Con muchas capturas grandes: la lista abre rápido (I/O en fondo) y ninguna foto debe cerrar la app (OOM con reintentos).

## Historial
| Versión | vc | Qué trajo |
|---|---|---|
| 1.4 | 5 | Video arreglado + medios privados + exportar a galería |
| 1.5 | 6 | Crédito del creador en la pantalla principal |
| 1.6 | 7 | Visor interno (tenía el crash de doble addView) |
| **1.7** | **8** | **Visor reescrito de raíz: secciones, eliminar/exportar por ítem verificados, EXIF, OOM-retry, I/O en fondo, toast honesto, IS_PENDING correcto** |
