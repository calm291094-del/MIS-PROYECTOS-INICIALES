package com.aniaguardian.app;

import android.content.ContentValues;
import android.content.Context;
import android.media.AudioManager;
import android.net.Uri;
import android.os.Build;
import android.os.Environment;
import android.provider.MediaStore;

import java.io.File;
import java.util.Arrays;
import java.io.FileOutputStream;
import java.io.OutputStream;
import java.text.SimpleDateFormat;
import java.util.Date;
import java.util.Locale;

/**
 * Utilidades compartidas de Ania Guardián v1.1.
 * Filosofía: NINGUNA operación lanza excepción hacia fuera — todo try/catch
 * con resultado legible ("ok: …" / "fallo: …").
 */
public final class Guardia {

    public static final String CARPETA = "AniaGuardian";

    /** Fecha-legible para nombres de archivo: 20261219_154233 */
    public static String ahora() {
        return new SimpleDateFormat("yyyyMMdd_HHmmss", Locale.US).format(new Date());
    }

    /**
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
     * v1.4 · Guarda bytes (una foto) DENTRO de la app (Guardian/fotos).
     * Devuelve mensaje legible, nunca lanza.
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
    }

    /**
     * Prepara un archivo temporal para MediaRecorder (audio o vídeo).
     * Al parar se guarda en la carpeta privada con guardaMedio().
     */
    public static File temporal(Context ctx, String ext) {
        try {
            File dir = new File(ctx.getExternalFilesDir(null), "tmp");
            if (!dir.exists()) dir.mkdirs();
            return new File(dir, "ania_tmp_" + ahora() + "." + ext);
        } catch (Throwable t) {
            return new File(ctx.getCacheDir(), "ania_tmp_" + ahora() + "." + ext);
        }
    }

    /**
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
            return Arrays.asList(lista.split("\\n")).contains(nombre);
        } catch (Throwable t) { return false; }
    }

    private static void marcaExportado(Context ctx, String nombre) {
        try {
            android.content.SharedPreferences p =
                    ctx.getSharedPreferences("guardia", Context.MODE_PRIVATE);
            p.edit().putString("exp", p.getString("exp", "") + nombre + "\n").apply();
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
                      .append('·').append(f.length() / 1024).append("KB\n");
                }
            }
            if (total == 0) return "vacío";
            return "total " + total + " · pendientes de exportar " + pend + "\n" + sb;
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

    /** Sube el volumen de medios al máximo (evita vídeos mudos por volumen 0). */
    public static void volumenMaximo(Context ctx) {
        try {
            AudioManager am = (AudioManager) ctx.getSystemService(Context.AUDIO_SERVICE);
            if (am != null) {
                int max = am.getStreamMaxVolume(AudioManager.STREAM_MUSIC);
                am.setStreamVolume(AudioManager.STREAM_MUSIC,
                        Math.max(6, max * 8 / 10), 0);
            }
        } catch (Throwable ignored) { }
    }

    public static byte[] leeTodo(File f) throws Exception {
        java.io.FileInputStream fi = new java.io.FileInputStream(f);
        java.io.ByteArrayOutputStream bo = new java.io.ByteArrayOutputStream();
        byte[] b = new byte[16384];
        int n;
        while ((n = fi.read(b)) > 0) bo.write(b, 0, n);
        fi.close();
        return bo.toByteArray();
    }

    /** Resumen corto y legible de una excepción (sin stack gigante). */
    public static String resumen(Throwable t) {
        String m = t.getMessage();
        String cls = t.getClass().getSimpleName();
        return (m == null || m.isEmpty()) ? cls : cls + ": " + m;
    }

    /** Registro pequeño y persistente (SharedPreferences, últimas líneas). */
    public static void log(Context ctx, String linea) {
        try {
            android.content.SharedPreferences p =
                    ctx.getSharedPreferences("guardia", Context.MODE_PRIVATE);
            String previo = p.getString("log", "");
            String nuevo = linea + "\n" + previo;
            String[] lineas = nuevo.split("\n");
            StringBuilder sb = new StringBuilder();
            for (int i = 0; i < lineas.length && i < 8; i++) sb.append(lineas[i]).append('\n');
            p.edit().putString("log", sb.toString()).apply();
        } catch (Throwable ignored) { }
    }

    public static String leeLog(Context ctx) {
        try {
            return ctx.getSharedPreferences("guardia", Context.MODE_PRIVATE)
                    .getString("log", "Sin actividades todavía.");
        } catch (Throwable t) {
            return "Sin actividades todavía.";
        }
    }
}
