package com.ania.app;

import android.database.Cursor;
import android.provider.MediaStore;
import android.webkit.JavascriptInterface;

import org.json.JSONArray;
import org.json.JSONObject;

/**
 * ANIA MEDIA BRIDGE (v7.32) — puente JS → MediaStore para los módulos de
 * MÚSICA y VIDEO. El JS de la web llama a window.AniaMedia.aniaMusica() y
 * window.AniaMedia.aniaVideos() y recibe JSON listo para reproducir.
 * El audio/video se reproduce con las URI content:// de MediaStore
 * (el WebView tiene allowContentAccess activado por defecto).
 * NUNCA lanza hacia fuera: si algo falla devuelve "[]".
 */
public final class AniaMediaBridge {

    private final android.app.Activity act;

    public AniaMediaBridge(android.app.Activity a) { act = a; }

    /** Biblioteca de música: [{titulo, artista, album, duracion, uri}] */
    @JavascriptInterface
    public String aniaMusica() {
        try {
            JSONArray out = new JSONArray();
            String[] proj = {"_id", "title", "artist", "album", "duration"};
            Cursor c = act.getContentResolver().query(
                    MediaStore.Audio.Media.EXTERNAL_CONTENT_URI, proj, null, null,
                    "title COLLATE NOCASE ASC");
            if (c != null) {
                while (c.moveToNext() && out.length() < 800) {
                    JSONObject o = new JSONObject();
                    long id = c.getLong(0);
                    o.put("titulo", limpio(c.getString(1), "Pista " + (out.length() + 1)));
                    o.put("artista", limpio(c.getString(2), "Artista desconocido"));
                    o.put("album", limpio(c.getString(3), "Sencillo"));
                    o.put("duracion", c.getLong(4));
                    o.put("uri", "content://media/external/audio/media/" + id);
                    out.put(o);
                }
                c.close();
            }
            return out.toString();
        } catch (Throwable t) {
            return "[]";
        }
    }

    /** Biblioteca de vídeo: [{titulo, carpeta, duracion, tamano, uri}] */
    @JavascriptInterface
    public String aniaVideos() {
        try {
            JSONArray out = new JSONArray();
            String[] proj = {"_id", "title", "duration", "_size", "bucket_display_name"};
            Cursor c;
            try {
                c = act.getContentResolver().query(
                        MediaStore.Video.Media.EXTERNAL_CONTENT_URI, proj, null, null,
                        "title COLLATE NOCASE ASC");
            } catch (Throwable bucket) {
                // bucket_display_name no existe en Android 9 o menos
                String[] sinBucket = {"_id", "title", "duration", "_size"};
                c = act.getContentResolver().query(
                        MediaStore.Video.Media.EXTERNAL_CONTENT_URI, sinBucket, null, null,
                        "title COLLATE NOCASE ASC");
                if (c == null) return "[]";
                while (c.moveToNext() && out.length() < 600) {
                    JSONObject o = new JSONObject();
                    long id = c.getLong(0);
                    o.put("titulo", limpio(c.getString(1), "Video " + (out.length() + 1)));
                    o.put("carpeta", "Videos");
                    o.put("duracion", c.getLong(2));
                    o.put("tamano", c.getLong(3));
                    o.put("uri", "content://media/external/video/media/" + id);
                    out.put(o);
                }
                c.close();
                return out.toString();
            }
            if (c != null) {
                while (c.moveToNext() && out.length() < 600) {
                    JSONObject o = new JSONObject();
                    long id = c.getLong(0);
                    o.put("titulo", limpio(c.getString(1), "Video " + (out.length() + 1)));
                    o.put("carpeta", limpio(c.getString(4), "Videos"));
                    o.put("duracion", c.getLong(2));
                    o.put("tamano", c.getLong(3));
                    o.put("uri", "content://media/external/video/media/" + id);
                    out.put(o);
                }
                c.close();
            }
            return out.toString();
        } catch (Throwable t) {
            return "[]";
        }
    }

    private static String limpio(String s, String siVacio) {
        if (s == null) return siVacio;
        s = s.trim();
        return s.isEmpty() ? siVacio : s;
    }
}
