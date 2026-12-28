#!/usr/bin/env python3
# ═══════════════════════════════════════════════════════════════════
#  PATCH GUARDIÁN v1.4 (vc 5)
#   1 · VIDEO ARREGLADO: cámara elegida por CameraInfo (no por índice),
#       tamaños/fps/bitrate desde CamcorderProfile (HIGH→LOW→mínimo),
#       tamaño recortado a getSupportedVideoSizes.
#   2 · MEDIOS DENTRO DE LA APK: fotos/audios/videos en
#       Android/data/com.aniaguardian.app/files/Guardian/{fotos,audios,videos}
#       (privado, sin permisos, se borra con la app) — como hace Ania.
#   3 · EXPORTAR A GALERÍA: botón que copia a Pictures/Movies/Music/
#       AniaGuardian vía MediaStore, marcando lo ya exportado.
# ═══════════════════════════════════════════════════════════════════
import re, sys

SRC = '/home/z/my-project/scripts/guardian_v11/app/src/main/'
F = 0

def rep(ruta, viejo, nuevo, nombre):
    global F
    p = SRC + ruta
    s = open(p, encoding='utf-8').read()
    if nuevo.strip() and nuevo.strip() in s:
        print('·', nombre, '(ya aplicado)')
        return
    n = s.count(viejo)
    if n != 1:
        print('⚠', nombre, ':', n, 'apariciones'); F += 1; return
    open(p, 'w', encoding='utf-8').write(s.replace(viejo, nuevo))
    print('✓', nombre)

def rep_todos(ruta, viejo, nuevo, nombre):
    global F
    p = SRC + ruta
    s = open(p, encoding='utf-8').read()
    n = s.count(viejo)
    if n == 0 and nuevo in s:
        print('·', nombre, '(ya aplicado, x' + str(s.count(nuevo)) + ')')
        return
    open(p, 'w', encoding='utf-8').write(s.replace(viejo, nuevo))
    print('✓', nombre, 'x' + str(n))

# ═══════════ Guardia.java: almacenamiento privado + exportación ═══════════
G = 'java/com/aniaguardian/app/Guardia.java'

# guardaFoto → privado
rep(G,
"""    /**
     * Guarda bytes (una foto) en la galería pública:
     * Pictures/AniaGuardian en Android 10+, ruta directa en 9 o menos.
     * Devuelve mensaje legible, nunca lanza.
     */
    public static String guardaFoto(Context ctx, byte[] datos) {
        try {
            if (Build.VERSION.SDK_INT >= 29) {
                ContentValues cv = new ContentValues();
                String nom = "ania_foto_" + ahora() + ".jpg";
                cv.put(MediaStore.Images.Media.DISPLAY_NAME, nom);
                cv.put(MediaStore.Images.Media.MIME_TYPE, "image/jpeg");
                cv.put(MediaStore.Images.Media.RELATIVE_PATH,
                        Environment.DIRECTORY_PICTURES + "/" + CARPETA);
                Uri uri = ctx.getContentResolver().insert(
                        MediaStore.Images.Media.EXTERNAL_CONTENT_URI, cv);
                if (uri == null) return "fallo: la galería no aceptó la foto";
                OutputStream os = ctx.getContentResolver().openOutputStream(uri);
                os.write(datos);
                os.flush();
                os.close();
                return "ok: " + nom;
            }
            File dir = new File(Environment.getExternalStoragePublicDirectory(
                    Environment.DIRECTORY_PICTURES), CARPETA);
            if (!dir.exists()) dir.mkdirs();
            File f = new File(dir, "ania_foto_" + ahora() + ".jpg");
            FileOutputStream fo = new FileOutputStream(f);
            fo.write(datos);
            fo.flush();
            fo.close();
            return "ok: " + nom;
        } catch (Throwable t) {
            return "fallo: " + resumen(t);
        }
    }""",
"""    /**
     * v1.4 · Carpeta PRIVADA de la app (Android/data/.../files/Guardian).
     * Los medios viven DENTRO de la aplicación: sin permisos, privados,
     * y desaparecen si desinstalas — como el modelo de voz de Ania.
     */
    public static File carpetaPrivada(Context ctx, String sub) {
        File dir = new File(ctx.getExternalFilesDir(null),
                "Guardian" + (sub == null || sub.isEmpty() ? "" : "/" + sub));
        if (!dir.exists()) dir.mkdirs();
        return dir;
    }

    /**
     * v1.4 · Guarda bytes (una foto) DENTRO de la app (carpeta privada
     * Guardian/fotos). Devuelve mensaje legible, nunca lanza.
     */
    public static String guardaFoto(Context ctx, byte[] datos) {
        try {
            File f = new File(carpetaPrivada(ctx, "fotos"), "ania_foto_" + ahora() + ".jpg");
            FileOutputStream fo = new FileOutputStream(f);
            fo.write(datos);
            fo.flush();
            fo.close();
            return "ok: " + f.getName();
        } catch (Throwable t) {
            return "fallo: " + resumen(t);
        }
    }""", 'Guardia: guardaFoto privado')

# mueveAGaleria → guardaMedio (privado) + exportaAGaleria (opcional)
s = open(SRC + G, encoding='utf-8').read()
ini = s.find("""    /**
     * Mueve un archivo temporal ya cerrado a la galería pública""")
fin = s.find("    /** Sube el volumen de medios al máximo")
assert ini > 0 and fin > ini, 'bloque mueveAGaleria no encontrado'
nuevo_bloque = """    /**
     * v1.4 · Mueve el archivo temporal (audio o video ya cerrado) a la
     * carpeta PRIVADA de la app. Nada sale a la galería sin tu permiso.
     */
    public static String guardaMedio(Context ctx, File tmp, String tipo) {
        try {
            boolean video = "video".equals(tipo);
            String ext = tmp.getName().endsWith(".mp4") ? "mp4" : "m4a";
            File destino = new File(carpetaPrivada(ctx,
                    video ? "videos" : "audios"),
                    "ania_" + tipo + "_" + ahora() + "." + ext);
            java.io.FileInputStream fi = new java.io.FileInputStream(tmp);
            FileOutputStream fo = new FileOutputStream(destino);
            byte[] b = new byte[16384];
            int n;
            while ((n = fi.read(b)) > 0) fo.write(b, 0, n);
            fo.flush(); fo.close(); fi.close();
            tmp.delete();
            return "ok: " + destino.getName();
        } catch (Throwable t) {
            return "fallo: " + resumen(t);
        }
    }

    /** ¿Ya está exportado este archivo? (pref "exp") */
    private static boolean exportado(Context ctx, String nombre) {
        try {
            String lista = ctx.getSharedPreferences("guardia", Context.MODE_PRIVATE)
                    .getString("exp", "");
            return Arrays.asList(lista.split("\\\\n")).contains(nombre);
        } catch (Throwable t) { return false; }
    }

    private static void marcaExportado(Context ctx, String nombre) {
        try {
            android.content.SharedPreferences p =
                    ctx.getSharedPreferences("guardia", Context.MODE_PRIVATE);
            p.edit().putString("exp", p.getString("exp", "") + nombre + "\\n").apply();
        } catch (Throwable ignored) { }
    }

    /**
     * v1.4 · EXPORTA un archivo de la carpeta privada a la GALERÍA
     * (Pictures/Movies/Music · AniaGuardian) vía MediaStore, sin
     * quitar la copia privada. Devuelve mensaje legible.
     */
    public static String exportaAGaleria(Context ctx, File f, String tipo) {
        try {
            if (!f.exists() || f.length() == 0) return "fallo: el archivo no existe";
            if (Build.VERSION.SDK_INT >= 29) {
                boolean video = "video".equals(tipo);
                ContentValues cv = new ContentValues();
                cv.put(MediaStore.MediaColumns.DISPLAY_NAME, f.getName());
                cv.put(MediaStore.MediaColumns.MIME_TYPE,
                        video ? "video/mp4"
                        : "audio".equals(tipo) ? "audio/mp4" : "image/jpeg");
                String rel;
                Uri tabla;
                if (video) {
                    cv.put(MediaStore.Video.Media.RELATIVE_PATH,
                            Environment.DIRECTORY_MOVIES + "/" + CARPETA);
                    tabla = MediaStore.Video.Media.EXTERNAL_CONTENT_URI;
                } else if ("audio".equals(tipo)) {
                    cv.put(MediaStore.Audio.Media.RELATIVE_PATH,
                            Environment.DIRECTORY_MUSIC + "/" + CARPETA);
                    tabla = MediaStore.Audio.Media.EXTERNAL_CONTENT_URI;
                } else {
                    cv.put(MediaStore.Images.Media.RELATIVE_PATH,
                            Environment.DIRECTORY_PICTURES + "/" + CARPETA);
                    tabla = MediaStore.Images.Media.EXTERNAL_CONTENT_URI;
                }
                Uri uri = ctx.getContentResolver().insert(tabla, cv);
                if (uri == null) return "fallo: la galería no aceptó el archivo";
                OutputStream os = ctx.getContentResolver().openOutputStream(uri);
                os.write(leeTodo(f));
                os.flush();
                os.close();
            } else {
                File dir = new File(Environment.getExternalStoragePublicDirectory(
                        "video".equals(tipo) ? Environment.DIRECTORY_MOVIES
                        : "audio".equals(tipo) ? Environment.DIRECTORY_MUSIC
                        : Environment.DIRECTORY_PICTURES), CARPETA);
                if (!dir.exists()) dir.mkdirs();
                FileOutputStream fo = new FileOutputStream(new File(dir, f.getName()));
                fo.write(leeTodo(f));
                fo.flush(); fo.close();
            }
            marcaExportado(ctx, f.getName());
            return "ok: " + f.getName();
        } catch (Throwable t) {
            return "fallo: " + resumen(t);
        }
    }

    /** Lista de medios privados: tipo·nombre·KB·fecha, línea por archivo. */
    public static String listaMedios(Context ctx) {
        try {
            StringBuilder sb = new StringBuilder();
            int total = 0, pend = 0;
            String[] tipos = { "fotos", "audios", "videos" };
            String[] iconos = { "📷", "🎙", "🎥" };
            for (int i = 0; i < tipos.length; i++) {
                File[] fs = carpetaPrivada(ctx, tipos[i]).listFiles();
                if (fs == null) continue;
                java.util.Arrays.sort(fs, (a, b) -> Long.compare(b.lastModified(), a.lastModified()));
                for (File f : fs) {
                    if (!f.isFile()) continue;
                    total++;
                    boolean exp = exportado(ctx, f.getName());
                    if (!exp) pend++;
                    sb.append(iconos[i]).append('·').append(exp ? "📤" : "🔒")
                      .append('·').append(f.getName())
                      .append('·').append(f.length() / 1024).append("KB\\n");
                }
            }
            if (total == 0) return "vacío";
            return "total " + total + " · pendientes de exportar " + pend + "\\n" + sb;
        } catch (Throwable t) {
            return "fallo: " + resumen(t);
        }
    }

    /** Exporta TODO lo pendiente a la galería. Devuelve resumen legible. */
    public static String exportaTodo(Context ctx) {
        try {
            int okN = 0, fallo = 0, pend = 0;
            String[] tipos = { "fotos", "audios", "videos" };
            String[] clase = { "foto", "audio", "video" };
            for (int i = 0; i < tipos.length; i++) {
                File[] fs = carpetaPrivada(ctx, tipos[i]).listFiles();
                if (fs == null) continue;
                for (File f : fs) {
                    if (!f.isFile() || exportado(ctx, f.getName())) continue;
                    pend++;
                    String r = exportaAGaleria(ctx, f, clase[i]);
                    if (r.startsWith("ok")) okN++; else fallo++;
                }
            }
            if (pend == 0) return "todo ya estaba en la galería";
            return "ok: exporté " + okN + " archivo(s)" + (fallo > 0 ? " · " + fallo + " fallaron" : "");
        } catch (Throwable t) {
            return "fallo: " + resumen(t);
        }
    }

"""
s = s[:ini] + nuevo_bloque + s[fin:]
# import Arrays
s = s.replace("import java.io.File;", "import java.io.File;\nimport java.util.Arrays;", 1)
open(SRC + G, 'w', encoding='utf-8').write(s)
print('✓ Guardia: guardaMedio + exportaAGaleria + listaMedios + exportaTodo')

# ═══════════ MainActivity ═══════════
M = 'java/com/aniaguardian/app/MainActivity.java'
# guardaMedio en paraGrabacion
rep(M, 'String res = Guardia.mueveAGaleria(this, tmpActual, "audio");',
       'String res = Guardia.guardaMedio(this, tmpActual, "audio");',
       'MainActivity: audio → privado')
rep(M, 'String res = Guardia.mueveAGaleria(this, tmpActual, tipo.isEmpty() ? "video" : tipo);',
       'String res = Guardia.guardaMedio(this, tmpActual, tipo.isEmpty() ? "video" : tipo);',
       'MainActivity: video → privado')
rep(M, '"🎙 Audio guardado (AniaGuardian)"',
       '"🎙 Audio guardado DENTRO de la app (carpeta privada)"',
       'MainActivity: texto audio')
rep(M, '"🎥 Video guardado (AniaGuardian)"',
       '"🎥 Video guardado DENTRO de la app (carpeta privada)"',
       'MainActivity: texto video')
rep(M, ': "Listo. Todo se guarda en la galería (carpeta AniaGuardian).");',
       ': "Listo. Fotos, audios y videos quedan DENTRO de la app (privado). "'
       '        + "Usa EXPORTAR para copiarlos a la galería cuando quieras.");',
       'MainActivity: estado por defecto')
rep(M, 'sub.setText("v1.3 · protege tu móvil · guarda evidencia");',
       'sub.setText("v1.4 · video arreglado · medios privados + exportar a galería");',
       'MainActivity: subtítulo')

# botón EXPORTAR + ACCIÓN
rep(M,
"""        bCapturas = boton("📂  VER CAPTURAS GUARDADAS", Color.parseColor("#8f9dff"));
        bCapturas.setOnClickListener(v -> accion("capturas"));""",
"""        bCapturas = boton("📂  VER CAPTURAS GUARDADAS", Color.parseColor("#8f9dff"));
        bCapturas.setOnClickListener(v -> accion("capturas"));

        bExportar = boton("📤  EXPORTAR A GALERÍA (copia lo guardado)",
                Color.parseColor("#ffb020"));
        bExportar.setOnClickListener(v -> accion("exportar"));""",
'MainActivity: botón EXPORTAR')
rep(M, 'private Button bFoto, bAudio, bVideo, bAdmin, bEscucha, bCapturas;',
       'private Button bFoto, bAudio, bVideo, bAdmin, bEscucha, bCapturas, bExportar;',
       'MainActivity: campo bExportar')
rep(M,
"""            } else if (cual.equals("video")) {
                if (grabandoVideo) paraGrabacion(); else grabaVideo();""",
"""            } else if (cual.equals("video")) {
                if (grabandoVideo) paraGrabacion(); else grabaVideo();
            } else if (cual.equals("exportar")) {
                exportaAhora();""",
'MainActivity: acción exportar')
rep(M, 'if (cual.equals("video")) return "grabar video";',
       'if (cual.equals("video")) return "grabar video";\n        if (cual.equals("exportar")) return "exportar a la galería";',
       'MainActivity: etiqueta permisos exportar')
rep(M,
"""    private void listaCapturas() {
        try {
            int fotos = cuenta(MediaStore.Images.Media.EXTERNAL_CONTENT_URI);
            int audios = cuenta(MediaStore.Audio.Media.EXTERNAL_CONTENT_URI);
            int videos = cuenta(MediaStore.Video.Media.EXTERNAL_CONTENT_URI);
            Guardia.log(this, "📂 galería: " + fotos + " fotos · " + audios
                    + " audios · " + videos + " videos (mira la carpeta AniaGuardian)");
            toast("Galería: " + fotos + " fotos, " + audios + " audios, " + videos + " videos");
        } catch (Throwable t) {
            Guardia.log(this, "⚠ capturas: " + Guardia.resumen(t));
        }
    }""",
"""    private void listaCapturas() {
        try {
            String lista = Guardia.listaMedios(this);
            if (lista.equals("vacío")) {
                toast("Aún no hay capturas — todo se guarda DENTRO de la app.");
                return;
            }
            String resumen = lista.split("\\\\n")[0];
            String detalle = lista.substring(lista.indexOf('\\n') + 1);
            Guardia.log(this, "📂 dentro de la app: " + resumen);
            new android.app.AlertDialog.Builder(this)
                    .setTitle("📂 Capturas privadas")
                    .setMessage("DENTRO de la app (" + resumen + ")\\n\\n" + detalle +
                            "\\n🔒 = privado · 📤 = ya exportado a galería\\n\\n"
                            + "Usa EXPORTAR A GALERÍA para copiarlas a Pictures/Music/Movies.")
                    .setPositiveButton("OK", null)
                    .show();
        } catch (Throwable t) {
            Guardia.log(this, "⚠ capturas: " + Guardia.resumen(t));
        }
    }

    private void exportaAhora() {
        try {
            String r = Guardia.exportaTodo(this);
            boolean bien = r.startsWith("ok") || r.contains("todo ya estaba");
            Guardia.log(this, (bien ? "📤 " : "⚠ ") + r
                    + (bien ? " (carpeta AniaGuardian de la galería)" : ""));
            toast((bien ? "📤 " : "⚠ ") + r);
        } catch (Throwable t) {
            Guardia.log(this, "⚠ exportar: " + Guardia.resumen(t));
            toast("No pude exportar: " + Guardia.resumen(t));
        }
    }""",
'MainActivity: listaCapturas privado + exportaAhora')

# ═══════════ grabaVideo REESCRITO (CamcorderProfile) ═══════════
s = open(SRC + M, encoding='utf-8').read()
ini = s.find("    private void grabaVideo() {")
fin = s.find("    private android.util.Size eligeVideo(Camera.Parameters p) {")
assert ini > 0 and fin > ini, 'grabaVideo no encontrado'
graba_nuevo = """    private void grabaVideo() {
        try {
            if (grabandoAudio) { toast("Estoy grabando audio — páralo primero."); return; }
            Guardia.volumenMaximo(this);

            // ── v1.4: cámara elegida por CameraInfo (no por índice ciego) ──
            int id = eligeCamaraId();
            camaraVideo = Camera.open(id);
            Camera.Parameters p = camaraVideo.getParameters();

            // ── v1.4: perfil REAL de video (CamcorderProfile HIGH→LOW→mínimo).
            //    Antes se usaban tamaños de preview y fps fijos de 24: el
            //    encoder los rechazaba (sobre todo en cámara frontal) y el
            //    video nunca salía.
            android.media.CamcorderProfile cp = null;
            int[] intentos = { android.media.CamcorderProfile.QUALITY_HIGH,
                               android.media.CamcorderProfile.QUALITY_LOW };
            for (int cal : intentos) {
                try {
                    cp = android.media.CamcorderProfile.get(id, cal);
                    break;
                } catch (Throwable noHay) { }
            }
            int w, h, fps, br, abr, asr;
            if (cp != null) {
                w = cp.videoFrameWidth; h = cp.videoFrameHeight;
                fps = cp.videoFrameRate; br = cp.videoBitRate;
                abr = cp.audioBitRate; asr = cp.audioSampleRate;
            } else {
                w = 640; h = 480; fps = 24; br = 1500000;
                abr = 96000; asr = 44100;
            }
            // recortar el tamaño a los que el encoder acepta de verdad
            android.util.Size s = ajustaVideo(p, w, h);
            w = s.getWidth(); h = s.getHeight();

            try { p.setPreviewSize(w, h); camaraVideo.setParameters(p); } catch (Throwable pe) { }
            camaraVideo.setPreviewTexture(new android.graphics.SurfaceTexture(10));
            camaraVideo.startPreview();
            camaraVideo.unlock();

            grabador = new MediaRecorder();
            tmpActual = Guardia.temporal(this, "mp4");
            tipoActual = "video";
            grabador.setCamera(camaraVideo);
            grabador.setVideoSource(MediaRecorder.VideoSource.CAMERA);
            grabador.setAudioSource(MediaRecorder.AudioSource.MIC);
            grabador.setOutputFormat(MediaRecorder.OutputFormat.MPEG_4);
            grabador.setVideoEncoder(MediaRecorder.VideoEncoder.H264);
            grabador.setAudioEncoder(MediaRecorder.AudioEncoder.AAC);
            grabador.setVideoSize(w, h);
            grabador.setVideoFrameRate(Math.max(10, Math.min(30, fps)));
            grabador.setVideoEncodingBitRate(br);
            grabador.setAudioEncodingBitRate(abr);
            grabador.setAudioSamplingRate(asr);
            grabador.setMaxDuration(15 * 60 * 1000);
            grabador.setOrientationHint(
                    id == Camera.CameraInfo.CAMERA_FACING_FRONT ? 270 : 90);
            grabador.setOutputFile(tmpActual.getAbsolutePath());
            try { grabador.prepare(); } catch (Throwable pe) {
                // reintento 1: SIN audio (permiso caído o perfil raro)
                Guardia.log(this, "· reintento de video sin audio");
                grabador.release();
                grabador = new MediaRecorder();
                grabador.setCamera(camaraVideo);
                grabador.setVideoSource(MediaRecorder.VideoSource.CAMERA);
                grabador.setOutputFormat(MediaRecorder.OutputFormat.MPEG_4);
                grabador.setVideoEncoder(MediaRecorder.VideoEncoder.H264);
                grabador.setVideoSize(w, h);
                grabador.setVideoFrameRate(Math.max(10, Math.min(30, fps)));
                grabador.setVideoEncodingBitRate(br);
                grabador.setOrientationHint(270);
                grabador.setOutputFile(tmpActual.getAbsolutePath());
                try { grabador.prepare(); } catch (Throwable pe2) {
                    // reintento 2: tamaño mínimo garantizado
                    Guardia.log(this, "· reintento de video mínimo (320x240)");
                    grabador.release();
                    grabador = new MediaRecorder();
                    grabador.setCamera(camaraVideo);
                    grabador.setVideoSource(MediaRecorder.VideoSource.CAMERA);
                    grabador.setOutputFormat(MediaRecorder.OutputFormat.MPEG_4);
                    grabador.setVideoEncoder(MediaRecorder.VideoEncoder.H264);
                    grabador.setVideoSize(320, 240);
                    grabador.setVideoFrameRate(15);
                    grabador.setVideoEncodingBitRate(700000);
                    grabador.setOrientationHint(270);
                    grabador.setOutputFile(tmpActual.getAbsolutePath());
                    grabador.prepare();
                }
            }
            grabador.start();
            grabandoVideo = true;
            Guardia.log(this, "🎥 grabando video " + w + "x" + h + "@" + fps + "…");
            estado.setText("🎥 Grabando video… toca PARAR cuando quieras.");
        } catch (Throwable t) {
            sueltaGrabador();
            sueltaCamaraVideo();
            String extra = "";
            if (t instanceof SecurityException) extra = " — falta el permiso de cámara o micrófono.";
            else if (t.getMessage() != null && t.getMessage().contains("busy"))
                extra = " — la cámara está ocupada por otra app.";
            String msg = "No pude grabar video: " + Guardia.resumen(t) + extra;
            estado.setText(msg);
            Guardia.log(this, "⚠ video: " + Guardia.resumen(t));
        }
    }

    /** v1.4: id de cámara por CameraInfo — frontal si hay, si no trasera. */
    private int eligeCamaraId() {
        try {
            android.hardware.Camera.CameraInfo info = new android.hardware.Camera.CameraInfo();
            int trasera = -1;
            for (int i = 0; i < Camera.getNumberOfCameras(); i++) {
                Camera.getCameraInfo(i, info);
                if (info.facing == android.hardware.Camera.CameraInfo.CAMERA_FACING_FRONT) return i;
                if (info.facing == android.hardware.Camera.CameraInfo.CAMERA_FACING_BACK && trasera < 0) trasera = i;
            }
            return trasera >= 0 ? trasera : 0;
        } catch (Throwable t) {
            return 0;
        }
    }

    /** v1.4: el tamaño de video más cercano que el encoder acepta. */
    private android.util.Size ajustaVideo(Camera.Parameters p, int w, int h) {
        try {
            List<Camera.Size> lista = p.getSupportedVideoSizes();
            if (lista == null || lista.isEmpty())
                lista = p.getSupportedPreviewSizes();
            if (lista == null || lista.isEmpty())
                return new android.util.Size(w, h);
            Camera.Size mejor = null;
            int dist = Integer.MAX_VALUE;
            for (Camera.Size s : lista) {
                int d = Math.abs(s.width - w) + Math.abs(s.height - h);
                if (d < dist) { dist = d; mejor = s; }
            }
            if (mejor != null) return new android.util.Size(mejor.width, mejor.height);
            return new android.util.Size(w, h);
        } catch (Throwable t) {
            return new android.util.Size(w, h);
        }
    }

"""
s = s[:ini] + graba_nuevo + s[fin:]
open(SRC + M, 'w', encoding='utf-8').write(s)
print('✓ MainActivity: grabaVideo reescrito (CamcorderProfile + CameraInfo)')

# ═══════════ EscuchaService: privado ═══════════
rep_todos('java/com/aniaguardian/app/EscuchaService.java',
          'Guardia.mueveAGaleria(this, tmpActual, "audio")',
          'Guardia.guardaMedio(this, tmpActual, "audio")',
          'EscuchaService: segmentos privados')

# ═══════════ IntrusoService: texto ═══════════
rep('java/com/aniaguardian/app/IntrusoService.java',
    '"🚨 INTRUSO fotografiado: " : "⚠ ") + res);',
    '"🚨 INTRUSO fotografiado (guardada dentro de la app): " : "⚠ ") + res);',
    'IntrusoService: texto privado')

# ═══════════ manifest v1.4 ═══════════
rep('AndroidManifest.xml', 'android:versionCode="4"\n    android:versionName="1.3">',
    'android:versionCode="5"\n    android:versionName="1.4">', 'manifest: vc 5 / 1.4')

# ═══════════ construir.py: salida v1.4 + JDK 17 ═══════════
rep('../../../construir.py',
    "SALIDA = '/home/z/my-project/download/Ania-Guardian-v1.3-APKLIS-APK-FINAL.apk'",
    "SALIDA = '/home/z/my-project/download/Ania-Guardian-v1.4-APKLIS-APK-FINAL.apk'",
    'construir.py: salida v1.4')
rep('../../../construir.py',
    "JAVAC = T + 'jdk/bin/javac'",
    "JAVAC = '/home/z/my-project/tools/jdk/bin/javac'",
    'construir.py: JDK 17')

print('✓ PATCH GUARDIÁN v1.4 completo' if F == 0 else f'⚠ {F} problemas')
sys.exit(1 if F else 0)
