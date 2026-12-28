package com.aniaguardian.app;

import android.content.ContentValues;
import android.content.Context;
import android.media.AudioManager;
import android.net.Uri;
import android.os.Build;
import android.os.Environment;
import android.provider.MediaStore;

import java.io.File;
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
            return "ok: " + f.getName();
        } catch (Throwable t) {
            return "fallo: " + resumen(t);
        }
    }

    /**
     * Prepara un archivo temporal para MediaRecorder (audio o vídeo).
     * Al parar se mueve a la galería con mueveAGaleria().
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
     * Mueve un archivo temporal ya cerrado a la galería pública
     * (Music/AniaGuardian para audio, Movies/AniaGuardian para vídeo,
     * Pictures/AniaGuardian para imágenes).
     */
    public static String mueveAGaleria(Context ctx, File tmp, String tipo) {
        try {
            String nom = "ania_" + tipo + "_" + ahora() + "."
                    + (tmp.getName().endsWith(".mp4") ? "mp4" : "m4a");
            byte[] datos = leeTodo(tmp);
            String res;
            if (Build.VERSION.SDK_INT >= 29) {
                ContentValues cv = new ContentValues();
                cv.put(MediaStore.Audio.Media.DISPLAY_NAME, nom);
                cv.put(MediaStore.Audio.Media.MIME_TYPE,
                        "mp4".equals(tipo == null ? "" : tipo) || tipo.equals("video")
                                ? "video/mp4" : "audio/mp4");
                String coleccion;
                if (tipo.equals("video")) {
                    cv.put(MediaStore.Video.Media.RELATIVE_PATH,
                            Environment.DIRECTORY_MOVIES + "/" + CARPETA);
                    coleccion = "video";
                } else {
                    cv.put(MediaStore.Audio.Media.RELATIVE_PATH,
                            Environment.DIRECTORY_MUSIC + "/" + CARPETA);
                    coleccion = "audio";
                }
                Uri tabla = coleccion.equals("video")
                        ? MediaStore.Video.Media.EXTERNAL_CONTENT_URI
                        : MediaStore.Audio.Media.EXTERNAL_CONTENT_URI;
                Uri uri = ctx.getContentResolver().insert(tabla, cv);
                if (uri == null) return "fallo: la galería no aceptó el archivo";
                OutputStream os = ctx.getContentResolver().openOutputStream(uri);
                os.write(datos);
                os.flush();
                os.close();
                res = "ok: " + nom;
            } else {
                File dir = new File(Environment.getExternalStoragePublicDirectory(
                        tipo.equals("video")
                                ? Environment.DIRECTORY_MOVIES
                                : Environment.DIRECTORY_MUSIC), CARPETA);
                if (!dir.exists()) dir.mkdirs();
                File f = new File(dir, nom);
                FileOutputStream fo = new FileOutputStream(f);
                fo.write(datos);
                fo.flush();
                fo.close();
                res = "ok: " + nom;
            }
            tmp.delete();
            return res;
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
