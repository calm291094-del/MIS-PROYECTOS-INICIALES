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
    public static boolean exportado(Context ctx, String nombre) {
        try {
            String lista = ctx.getSharedPreferences("guardia", Context.MODE_PRIVATE)
                    .getString("exp", "");
            return Arrays.asList(lista.split("\\n")).contains(nombre);
        } catch (Throwable t) { return false; }
    }

    public static void marcaExportado(Context ctx, String nombre) {
        try {
            android.content.SharedPreferences p =
                    ctx.getSharedPreferences("guardia", Context.MODE_PRIVATE);
            p.edit().putString("exp", p.getString("exp", "") + nombre + "\n").apply();
        } catch (Throwable ignored) { }
    }

    /** MIME real por extensión (clasificación honesta, no por carpeta). */
    public static String mimeDe(File f) {
        String n = f.getName().toLowerCase(java.util.Locale.ROOT);
        if (n.endsWith(".jpg") || n.endsWith(".jpeg")) return "image/jpeg";
        if (n.endsWith(".png")) return "image/png";
        if (n.endsWith(".gif")) return "image/gif";
        if (n.endsWith(".webp")) return "image/webp";
        if (n.endsWith(".mp4")) return "video/mp4";
        if (n.endsWith(".3gp")) return "video/3gpp";
        if (n.endsWith(".webm")) return "video/webm";
        if (n.endsWith(".m4a")) return "audio/mp4";
        if (n.endsWith(".mp3")) return "audio/mpeg";
        if (n.endsWith(".aac")) return "audio/aac";
        if (n.endsWith(".wav")) return "audio/wav";
        if (n.endsWith(".ogg")) return "audio/ogg";
        if (n.endsWith(".amr")) return "audio/amr";
        return "application/octet-stream";
    }

    /** Copia el archivo al OutputStream del Uri, por bloques, cerrando bien. */
    private static boolean copiarYCerrar(Context ctx, Uri uri, File origen) {
        java.io.InputStream in = null;
        OutputStream os = null;
        try {
            in = new java.io.FileInputStream(origen);
            os = ctx.getContentResolver().openOutputStream(uri);
            if (os == null) return false;
            byte[] buf = new byte[8192];
            int n;
            while ((n = in.read(buf)) > 0) os.write(buf, 0, n);
            os.flush();
            return true;
        } catch (Throwable t) {
            android.util.Log.e("AniaGuardian", "copiarYCerrar", t);
            return false;
        } finally {
            try { if (in != null) in.close(); } catch (Throwable ignored) { }
            try { if (os != null) os.close(); } catch (Throwable ignored) { }
        }
    }

    /** Verifica en MediaStore que el tamaño real es el esperado. null = bien. */
    private static String verificaEnMediaStore(Context ctx, Uri uri, long esperado) {
        try {
            android.database.Cursor c = ctx.getContentResolver().query(uri,
                    new String[]{MediaStore.MediaColumns.SIZE}, null, null, null);
            long tam = -1;
            if (c != null) {
                if (c.moveToFirst()) tam = c.getLong(0);
                c.close();
            }
            if (tam != esperado)
                return "fallo: en destino quedaron " + tam + " bytes, esperaba " + esperado;
            return null;
        } catch (Throwable t) {
            android.util.Log.e("AniaGuardian", "verificaEnMediaStore", t);
            return "fallo: no pude verificar el destino: " + resumen(t);
        }
    }

    /** Copia a una carpeta pública (Android 9-). null = bien; texto = fallo. */
    private static String copiarAarchivoPublico(File dir, File origen) {
        java.io.InputStream in = null;
        FileOutputStream fo = null;
        try {
            if (!dir.exists() && !dir.mkdirs())
                return "fallo: no pude crear " + dir.getAbsolutePath();
            File dest = new File(dir, origen.getName());
            in = new java.io.FileInputStream(origen);
            fo = new FileOutputStream(dest);
            byte[] buf = new byte[8192];
            int n;
            while ((n = in.read(buf)) > 0) fo.write(buf, 0, n);
            fo.flush();
            if (!dest.exists() || dest.length() != origen.length())
                return "fallo: la copia quedó incompleta";
            return null;
        } catch (Throwable t) {
            android.util.Log.e("AniaGuardian", "copiarAarchivoPublico", t);
            return "fallo: " + resumen(t);
        } finally {
            try { if (in != null) in.close(); } catch (Throwable ignored) { }
            try { if (fo != null) fo.close(); } catch (Throwable ignored) { }
        }
    }

    /**
     * v1.7 · EXPORTA un archivo de la carpeta privada a la GALERÍA
     * (Pictures/Movies/Music · AniaGuardian) vía MediaStore, con el patrón
     * correcto IS_PENDING=1 → escribir → IS_PENDING=0 (Android 10+) y
     * VERIFICACIÓN real (tamaño en destino) antes de decir "ok".
     * Copia por bloques (sin cargar el archivo entero en memoria).
     * Devuelve mensaje legible, nunca lanza.
     */
    public static String exportaAGaleria(Context ctx, File f, String tipo) {
        try {
            if (f == null || !f.exists() || f.length() == 0)
                return "fallo: el archivo no existe o está vacío";
            if (Build.VERSION.SDK_INT >= 29) {
                String mime = mimeDe(f);
                ContentValues cv = new ContentValues();
                cv.put(MediaStore.MediaColumns.DISPLAY_NAME, f.getName());
                cv.put(MediaStore.MediaColumns.MIME_TYPE, mime);
                String rel;
                Uri tabla;
                if ("video".equals(tipo)) {
                    rel = Environment.DIRECTORY_MOVIES + "/" + CARPETA;
                    cv.put(MediaStore.Video.Media.RELATIVE_PATH, rel);
                    tabla = MediaStore.Video.Media.EXTERNAL_CONTENT_URI;
                } else if ("audio".equals(tipo)) {
                    rel = Environment.DIRECTORY_MUSIC + "/" + CARPETA;
                    cv.put(MediaStore.Audio.Media.RELATIVE_PATH, rel);
                    tabla = MediaStore.Audio.Media.EXTERNAL_CONTENT_URI;
                } else {
                    rel = Environment.DIRECTORY_PICTURES + "/" + CARPETA;
                    cv.put(MediaStore.Images.Media.RELATIVE_PATH, rel);
                    tabla = MediaStore.Images.Media.EXTERNAL_CONTENT_URI;
                }
                cv.put(MediaStore.MediaColumns.IS_PENDING, 1);
                Uri uri = ctx.getContentResolver().insert(tabla, cv);
                if (uri == null) return "fallo: la galería no aceptó el archivo";
                if (!copiarYCerrar(ctx, uri, f)) {
                    try { ctx.getContentResolver().delete(uri, null, null); } catch (Throwable ignored) { }
                    return "fallo: no pude escribir los datos en la galería";
                }
                ContentValues fin = new ContentValues();
                fin.put(MediaStore.MediaColumns.IS_PENDING, 0);
                if (ctx.getContentResolver().update(uri, fin, null, null) == 0)
                    return "fallo: la galería no publicó el archivo";
                String v = verificaEnMediaStore(ctx, uri, f.length());
                if (v != null) return v;
                marcaExportado(ctx, f.getName());
                return "ok: " + f.getName() + " → " + rel;
            } else {
                File dir = new File(Environment.getExternalStoragePublicDirectory(
                        "video".equals(tipo) ? Environment.DIRECTORY_MOVIES
                        : "audio".equals(tipo) ? Environment.DIRECTORY_MUSIC
                        : Environment.DIRECTORY_PICTURES), CARPETA);
                String v = copiarAarchivoPublico(dir, f);
                if (v != null) return v;
                marcaExportado(ctx, f.getName());
                return "ok: " + f.getName() + " → " + dir.getAbsolutePath();
            }
        } catch (Throwable t) {
            android.util.Log.e("AniaGuardian", "exportaAGaleria", t);
            return "fallo: " + resumen(t);
        }
    }

    /**
     * v1.7 · EXPORTA a Download/AniaGuardian (carpeta pública de descargas),
     * con IS_PENDING y verificación real en Android 10+; archivo directo y
     * verificado en Android 9-. Devuelve mensaje legible, nunca lanza.
     */
    public static String exportaADescargas(Context ctx, File f, String tipo) {
        try {
            if (f == null || !f.exists() || f.length() == 0)
                return "fallo: el archivo no existe o está vacío";
            if (Build.VERSION.SDK_INT >= 29) {
                ContentValues cv = new ContentValues();
                cv.put(MediaStore.MediaColumns.DISPLAY_NAME, f.getName());
                cv.put(MediaStore.MediaColumns.MIME_TYPE, mimeDe(f));
                cv.put(MediaStore.MediaColumns.RELATIVE_PATH,
                        Environment.DIRECTORY_DOWNLOADS + "/" + CARPETA);
                cv.put(MediaStore.MediaColumns.IS_PENDING, 1);
                Uri uri = ctx.getContentResolver().insert(
                        MediaStore.Downloads.EXTERNAL_CONTENT_URI, cv);
                if (uri == null) return "fallo: el sistema no aceptó la descarga";
                if (!copiarYCerrar(ctx, uri, f)) {
                    try { ctx.getContentResolver().delete(uri, null, null); } catch (Throwable ignored) { }
                    return "fallo: no pude escribir los datos en Descargas";
                }
                ContentValues fin = new ContentValues();
                fin.put(MediaStore.MediaColumns.IS_PENDING, 0);
                ctx.getContentResolver().update(uri, fin, null, null);
                String v = verificaEnMediaStore(ctx, uri, f.length());
                if (v != null) return v;
                return "ok: " + f.getName() + " → Download/" + CARPETA;
            } else {
                File dir = new File(Environment.getExternalStoragePublicDirectory(
                        Environment.DIRECTORY_DOWNLOADS), CARPETA);
                String v = copiarAarchivoPublico(dir, f);
                if (v != null) return v;
                return "ok: " + f.getName() + " → Download/" + CARPETA;
            }
        } catch (Throwable t) {
            android.util.Log.e("AniaGuardian", "exportaADescargas", t);
            return "fallo: " + resumen(t);
        }
    }

    /**
     * v1.7 · ELIMINA una captura: borra el archivo privado y, si existiera,
     * sus copias exportadas (AniaGuardian en Pictures/Movies/Music y en
     * Download). Verifica de verdad que se borró. Nunca lanza.
     */
    public static String borraCaptura(Context ctx, File f, String tipo) {
        try {
            if (f == null || !f.exists()) return "fallo: el archivo ya no existe";
            String nombre = f.getName();
            if (!f.delete() && f.exists())
                return "fallo: Android no dejó borrar el archivo";
            int copias = borraCopiasExportadas(ctx, nombre);
            olvidaExportado(ctx, nombre);
            return "ok: " + nombre + " borrado"
                    + (copias > 0 ? " · también " + copias + " copia(s) fuera" : "");
        } catch (Throwable t) {
            android.util.Log.e("AniaGuardian", "borraCaptura", t);
            return "fallo: " + resumen(t);
        }
    }

    /** Mejor esfuerzo: borra copias exportadas del nombre (galería y descargas). */
    private static int borraCopiasExportadas(Context ctx, String nombre) {
        int n = 0;
        try {
            if (Build.VERSION.SDK_INT >= 29) {
                String sel = MediaStore.MediaColumns.DISPLAY_NAME + "=? AND "
                        + MediaStore.MediaColumns.RELATIVE_PATH + "=?";
                String[] rutas = {
                        Environment.DIRECTORY_PICTURES + "/" + CARPETA,
                        Environment.DIRECTORY_MOVIES + "/" + CARPETA,
                        Environment.DIRECTORY_MUSIC + "/" + CARPETA,
                        Environment.DIRECTORY_DOWNLOADS + "/" + CARPETA
                };
                Uri[] tablas = {
                        MediaStore.Images.Media.EXTERNAL_CONTENT_URI,
                        MediaStore.Video.Media.EXTERNAL_CONTENT_URI,
                        MediaStore.Audio.Media.EXTERNAL_CONTENT_URI,
                        MediaStore.Downloads.EXTERNAL_CONTENT_URI
                };
                for (int i = 0; i < tablas.length; i++) {
                    try {
                        n += ctx.getContentResolver().delete(tablas[i], sel,
                                new String[]{nombre, rutas[i]});
                    } catch (Throwable ignored) { }
                }
            } else {
                File[] dirs = {
                        new File(Environment.getExternalStoragePublicDirectory(
                                Environment.DIRECTORY_PICTURES), CARPETA),
                        new File(Environment.getExternalStoragePublicDirectory(
                                Environment.DIRECTORY_MOVIES), CARPETA),
                        new File(Environment.getExternalStoragePublicDirectory(
                                Environment.DIRECTORY_MUSIC), CARPETA),
                        new File(Environment.getExternalStoragePublicDirectory(
                                Environment.DIRECTORY_DOWNLOADS), CARPETA)
                };
                for (File d : dirs) {
                    File g = new File(d, nombre);
                    if (g.exists() && g.delete()) n++;
                }
            }
        } catch (Throwable t) {
            android.util.Log.e("AniaGuardian", "borraCopiasExportadas", t);
        }
        return n;
    }

    /** Saca el nombre de la lista de "ya exportado" (pref "exp"). */
    public static void olvidaExportado(Context ctx, String nombre) {
        try {
            android.content.SharedPreferences p =
                    ctx.getSharedPreferences("guardia", Context.MODE_PRIVATE);
            StringBuilder sb = new StringBuilder();
            for (String s : p.getString("exp", "").split("\\n"))
                if (!s.trim().isEmpty() && !s.equals(nombre)) sb.append(s).append('\n');
            p.edit().putString("exp", sb.toString()).apply();
        } catch (Throwable ignored) { }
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
