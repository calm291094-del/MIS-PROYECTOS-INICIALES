package com.aniaguardian.app;

import android.app.Activity;
import android.app.AlertDialog;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.graphics.Color;
import android.graphics.Matrix;
import android.graphics.Typeface;
import android.media.ExifInterface;
import android.media.MediaPlayer;
import android.net.Uri;
import android.os.Bundle;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.widget.Button;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.MediaController;
import android.widget.ScrollView;
import android.widget.TextView;
import android.widget.Toast;
import android.widget.VideoView;

import java.io.File;
import java.text.SimpleDateFormat;
import java.util.ArrayList;
import java.util.Collections;
import java.util.Date;
import java.util.List;
import java.util.Locale;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

/**
 * ANIA GUARDIÁN v1.7 · VISOR DE CAPTURAS DENTRO DE LA APK (reescrito de raíz)
 *
 * Por qué la v1.6 fallaba (causa raíz, no síntoma):
 *   fila() hacía raiz.addView(fila) por dentro Y mostrarLista() volvía a
 *   añadir la misma vista dentro del ScrollView → "The specified child
 *   already has a parent" → IllegalStateException → pantalla blanca de
 *   emergencia apenas había UNA captura. Esta versión lo elimina: cada vista
 *   se añade UNA sola vez, por su contenedor.
 *
 * Qué hace ahora:
 *  · Tres SECCIONES con encabezado: 📷 FOTOS, 🎥 VIDEOS, 🎙 AUDIOS.
 *    Una sección vacía muestra "Sin elementos" — nunca se oculta.
 *  · Clasificación por MIME/extensión real (mimeDe), no por carpeta.
 *  · Orden: lo más reciente primero DENTRO de cada sección.
 *  · Tocar un ítem lo abre DENTRO de la APK (foto con orientación EXIF
 *    correcta; video/audio con reproductor nativo y barra de avance).
 *  · Acciones visibles en cada ítem: 🗑 ELIMINAR (con confirmación, borra
 *    también las copias exportadas) y ⬆️ EXPORTAR A DESCARGAS
 *    (Download/AniaGuardian, verificado). Exportar a la galería sigue
 *    disponible dentro del visor. Un toast solo cuando la operación
 *    SE VERIFICÓ de verdad.
 *  · Toda la I/O (listar, decodificar, exportar, borrar) va en un hilo de
 *    fondo; la UI se toca solo en el hilo principal.
 */
public class VisorCapturas extends Activity {

    private static final int CFONDO = 0xff071723;
    private static final int CTARJETA = 0xff0f2434;
    private static final int CTXT = 0xffdce8f5;
    private static final int CDIM = 0xff6f86a8;
    private static final int CVERDE = 0xff2ad17e;
    private static final int CCYAN = 0xff1cc8ff;
    private static final int CROJO = 0xffe05555;
    private static final int CLILA = 0xff8f9dff;
    private static final int CAMBAR = 0xffffb020;

    private LinearLayout raiz;
    private TextView resumen;
    private VideoView video;
    private ImageView foto;

    /** Archivo que se está viendo ahora (null = se ve la lista). */
    private File viendo;
    private String tipoViendo;

    /** Un solo hilo de I/O; la UI nunca espera disco. */
    private final ExecutorService io = Executors.newSingleThreadExecutor();

    /** Ítem del visor: archivo + tipo ya clasificado. */
    private static class Item {
        final File f;
        final String tipo;
        Item(File f, String tipo) { this.f = f; this.tipo = tipo; }
    }

    @Override
    protected void onCreate(Bundle b) {
        super.onCreate(b);
        try {
            raiz = new LinearLayout(this);
            raiz.setOrientation(LinearLayout.VERTICAL);
            raiz.setBackgroundColor(CFONDO);
            raiz.setPadding(dp(12), dp(10), dp(12), dp(12));

            TextView titulo = new TextView(this);
            titulo.setText("📂 CAPTURAS DE ANIA GUARDIÁN");
            titulo.setTextColor(Color.parseColor("#c9cdf1"));
            titulo.setTextSize(17);
            titulo.setTypeface(Typeface.DEFAULT_BOLD);
            titulo.setGravity(Gravity.CENTER);
            raiz.addView(titulo, Layout(-1, -2, 0, dp(2)));

            TextView por = new TextView(this);
            por.setText("v1.7 · solo creado por Carlos Andres Lorenzo Marro");
            por.setTextColor(Color.parseColor("#8fa3b5"));
            por.setTextSize(11);
            por.setGravity(Gravity.CENTER);
            raiz.addView(por, Layout(-1, -2, 0, dp(6)));

            resumen = new TextView(this);
            resumen.setTextColor(CDIM);
            resumen.setTextSize(12);
            resumen.setPadding(dp(10), dp(8), dp(10), dp(8));
            fondo(resumen, CTARJETA, 10);
            raiz.addView(resumen, Layout(-1, -2, 0, dp(6)));

            setContentView(raiz);
            mostrarLista();
        } catch (Throwable t) {
            pantallaEmergencia(t);
        }
    }

    // ═══════════════════ LISTA POR SECCIONES ═══════════════════
    private void mostrarLista() {
        try {
            viendo = null;
            paraReproductor();
            recortaRaiz();
            resumen.setText("Buscando capturas…");
            final String[] carpetas = { "fotos", "videos", "audios" };
            io.execute(() -> {
                // ── I/O en hilo de fondo: listar y clasificar por MIME/extensión ──
                List<List<Item>> secciones = new ArrayList<>();
                int total = 0, pend = 0;
                for (String carpeta : carpetas) {
                    List<Item> its = new ArrayList<>();
                    File[] fs = Guardia.carpetaPrivada(this, carpeta).listFiles();
                    if (fs != null) {
                        for (File f : fs) if (f.isFile() && f.length() > 0)
                            its.add(new Item(f, clasifica(f, carpeta)));
                        Collections.sort(its, (x, y) ->
                                Long.compare(y.f.lastModified(), x.f.lastModified()));
                    }
                    secciones.add(its);
                    total += its.size();
                }
                final int fTotal = total;
                final List<List<Item>> fSec = secciones;
                runOnUiThread(() -> pintaSecciones(carpetas, fSec, fTotal));
            });
        } catch (Throwable t) {
            pantallaEmergencia(t);
        }
    }

    /** Construye la lista ya cargada: tres secciones SIEMPRE visibles. */
    private void pintaSecciones(String[] carpetas, List<List<Item>> secciones, int total) {
        try {
            recortaRaiz();
            int pend = 0;
            for (List<Item> s : secciones)
                for (Item it : s) if (!Guardia.exportado(this, it.f.getName())) pend++;
            resumen.setText(total == 0
                    ? "Aún no hay capturas. Todo lo que Ania Guardián grabe queda DENTRO de la app."
                    : total + " captura(s) · " + pend + " aún solo aquí 🔒 · "
                    + (total - pend) + " ya exportadas 📤");

            ScrollView sc = new ScrollView(this);
            sc.setFillViewport(true);
            LinearLayout cuerpo = new LinearLayout(this);
            cuerpo.setOrientation(LinearLayout.VERTICAL);
            String[] titulos = { "📷  FOTOS", "🎥  VIDEOS", "🎙  AUDIOS" };
            int[] colores = { CCYAN, CVERDE, CAMBAR };
            for (int i = 0; i < secciones.size(); i++) {
                // ── encabezado de sección, siempre ──
                TextView cab = new TextView(this);
                cab.setText(titulos[i] + "  (" + secciones.get(i).size() + ")");
                cab.setTextColor(colores[i]);
                cab.setTextSize(14);
                cab.setTypeface(Typeface.DEFAULT_BOLD);
                cab.setPadding(dp(4), dp(10), dp(4), dp(4));
                cuerpo.addView(cab, Layout(-1, -2, dp(6), 0));
                if (secciones.get(i).isEmpty()) {
                    TextView sin = new TextView(this);
                    sin.setText("Sin elementos");
                    sin.setTextColor(CDIM);
                    sin.setTextSize(12);
                    sin.setPadding(dp(14), dp(6), dp(14), dp(6));
                    fondo(sin, CTARJETA, 10);
                    cuerpo.addView(sin, Layout(-1, -2, 0, dp(6)));
                } else {
                    for (Item it : secciones.get(i)) {
                        View fila = filaDe(it);
                        cuerpo.addView(fila, Layout(-1, -2, 0, dp(6)));
                    }
                }
            }
            if (total == 0) {
                TextView vacio = new TextView(this);
                vacio.setText("🔒 Guardian/fotos · Guardian/audios · Guardian/videos\n\n"
                        + "Las capturas se guardan DENTRO de la APK y solo se ven aquí, "
                        + "como la música y los videos en Ania.");
                vacio.setTextColor(CDIM);
                vacio.setTextSize(12);
                vacio.setPadding(dp(12), dp(12), dp(12), dp(12));
                fondo(vacio, CTARJETA, 12);
                cuerpo.addView(vacio, Layout(-1, -2, dp(10), dp(6)));
            }
            sc.addView(cuerpo, new ViewGroup.LayoutParams(-1, -2));
            raiz.addView(sc, Layout(-1, -2, dp(4), dp(8)));

            Button todo = boton("📤  EXPORTAR TODO A LA GALERÍA (lo aún no exportado)", CAMBAR);
            todo.setOnClickListener(v -> {
                v.setEnabled(false);
                io.execute(() -> {
                    final String r = Guardia.exportaTodo(this);
                    runOnUiThread(() -> {
                        toast((r.startsWith("ok") || r.contains("todo ya estaba") ? "📤 " : "⚠ ") + r);
                        mostrarLista();
                    });
                });
            });
        } catch (Throwable t) {
            pantallaEmergencia(t);
        }
    }

    /** Una fila: tocar = ver. Con 🗑 y ⬆️ SIEMPRE visibles y tocables. */
    private View filaDe(final Item it) {
        LinearLayout fila = new LinearLayout(this);
        fila.setOrientation(LinearLayout.HORIZONTAL);
        fila.setGravity(Gravity.CENTER_VERTICAL);
        fila.setPadding(dp(10), dp(8), dp(8), dp(8));
        fondo(fila, CTARJETA, 10);

        TextView icono = new TextView(this);
        icono.setTextSize(18);
        icono.setText("video".equals(it.tipo) ? "🎥" : "audio".equals(it.tipo) ? "🎙" : "📷");
        icono.setPadding(0, 0, dp(8), 0);
        fila.addView(icono, new LinearLayout.LayoutParams(-2, -2));

        LinearLayout txts = new LinearLayout(this);
        txts.setOrientation(LinearLayout.VERTICAL);
        TextView nom = new TextView(this);
        nom.setText(nombreBonito(it.f.getName()));
        nom.setTextColor(CTXT);
        nom.setTextSize(13);
        nom.setTypeface(Typeface.DEFAULT_BOLD);
        nom.setMaxLines(1);
        TextView meta = new TextView(this);
        meta.setText((it.f.length() / 1024) + " KB · " + fecha(it.f) + " · "
                + (Guardia.exportado(this, it.f.getName()) ? "📤 exportada" : "🔒 solo aquí"));
        meta.setTextColor(CDIM);
        meta.setTextSize(10);
        txts.addView(nom, new LinearLayout.LayoutParams(-2, -2));
        txts.addView(meta, new LinearLayout.LayoutParams(-2, -2));
        // weight=1: los botones nunca se salen de la pantalla en móviles chicos
        fila.addView(txts, estira());

        fila.addView(miniBoton("🗑", CROJO, v -> confirmarBorrado(it.f, it.tipo, () -> mostrarLista())));
        fila.addView(miniBoton("⬆️", CCYAN, v -> exportarADescargas(it.f, it.tipo, () -> mostrarLista())));
        fila.addView(miniBoton("›", CLILA, v -> mostrarArchivo(it)));

        fila.setOnClickListener(v -> mostrarArchivo(it));
        fila.setClickable(true);
        return fila;
    }

    // ═══════════════ VISOR: se ve/suena DENTRO de la APK ═══════════════
    private void mostrarArchivo(final Item it) {
        try {
            viendo = it.f;
            tipoViendo = it.tipo;
            paraReproductor();
            recortaRaiz();

            Button volver = boton("◀  VOLVER A LA LISTA", CLILA);
            volver.setOnClickListener(v -> mostrarLista());

            TextView nom = new TextView(this);
            nom.setText(nombreBonito(it.f.getName()));
            nom.setTextColor(CTXT);
            nom.setTextSize(14);
            nom.setTypeface(Typeface.DEFAULT_BOLD);
            nom.setGravity(Gravity.CENTER);
            nom.setMaxLines(2);
            raiz.addView(nom, Layout(-1, -2, dp(4), 0));

            TextView meta = new TextView(this);
            meta.setText((it.f.length() / 1024) + " KB · " + fecha(it.f) + " · "
                    + Guardia.mimeDe(it.f));
            meta.setTextColor(CDIM);
            meta.setTextSize(11);
            meta.setGravity(Gravity.CENTER);
            raiz.addView(meta, Layout(-1, -2, 0, dp(4)));

            if ("video".equals(it.tipo) || "audio".equals(it.tipo)) {
                video = new VideoView(this);
                video.setMediaController(new MediaController(this));
                video.setBackgroundColor(Color.BLACK);
                video.setVideoURI(Uri.fromFile(it.f));
                video.setOnPreparedListener(MediaPlayer::start);
                video.setOnErrorListener((mp, what, extra) -> {
                    toast("El reproductor no pudo abrir este archivo (error " + what + ")");
                    return true;
                });
                LinearLayout marco = new LinearLayout(this);
                marco.setOrientation(LinearLayout.VERTICAL);
                marco.setBackgroundColor(Color.BLACK);
                marco.addView(video, new LinearLayout.LayoutParams(-1, dp(230)));
                raiz.addView(marco, Layout(-1, -2, dp(2), dp(8)));
            } else {
                foto = new ImageView(this);
                foto.setBackgroundColor(Color.BLACK);
                foto.setScaleType(ImageView.ScaleType.FIT_CENTER);
                foto.setImageResource(android.R.drawable.ic_menu_report_image);
                raiz.addView(foto, Layout(-1, dp(300), dp(2), dp(8)));
                decodificaEnFondo(it.f);
            }

            TextView esta = new TextView(this);
            esta.setText(Guardia.exportado(this, it.f.getName())
                    ? "📤 Ya tiene copia fuera (galería AniaGuardian o Descargas). La copia privada sigue DENTRO de la app."
                    : "🔒 Este archivo está DENTRO de la APK y no sale de aquí salvo que lo exportes tú.");
            esta.setTextColor(CDIM);
            esta.setTextSize(11);
            esta.setPadding(dp(8), dp(4), dp(8), dp(4));
            fondo(esta, CTARJETA, 10);
            raiz.addView(esta, Layout(-1, -2, 0, dp(8)));

            Button bDesc = boton("⬆️  EXPORTAR A DESCARGAS (Download/AniaGuardian)", CCYAN);
            bDesc.setOnClickListener(v -> exportarADescargas(it.f, it.tipo,
                    () -> mostrarArchivo(it)));

            Button bGal = boton("📤  EXPORTAR A LA GALERÍA (Pictures/Music/Movies)", CVERDE);
            bGal.setOnClickListener(v -> {
                v.setEnabled(false);
                io.execute(() -> {
                    final String r = Guardia.exportaAGaleria(this, it.f, it.tipo);
                    runOnUiThread(() -> {
                        toast((r.startsWith("ok") ? "📤 " : "⚠ ") + r);
                        if (viendo != null && it.f.equals(viendo)) mostrarArchivo(it);
                    });
                });
            });

            Button bBorra = boton("🗑  ELIMINAR ESTE ARCHIVO (con confirmación)", CROJO);
            bBorra.setOnClickListener(v -> confirmarBorrado(it.f, it.tipo,
                    () -> mostrarLista()));
        } catch (Throwable t) {
            pantallaEmergencia(t);
        }
    }

    // ═══════════════════════ ACCIONES (I/O en fondo, toasts honestos) ═══════════════════════
    private void exportarADescargas(final File f, final String tipo, final Runnable alAcabar) {
        io.execute(() -> {
            final String r = Guardia.exportaADescargas(this, f, tipo);
            runOnUiThread(() -> {
                // el texto del toast es EXACTAMENTE lo que devolvió Guardia:
                // "ok: …" solo se dijo si la copia quedó verificada.
                toast((r.startsWith("ok") ? "⬆️ " : "⚠ ") + r);
                if (alAcabar != null) alAcabar.run();
            });
        });
    }

    private void confirmarBorrado(final File f, final String tipo, final Runnable alAcabar) {
        try {
            new AlertDialog.Builder(this)
                    .setTitle("🗑 Eliminar captura")
                    .setMessage("¿Borrar " + f.getName() + "?\n\n"
                            + "Se borra la copia DENTRO de la app y, si existiera, "
                            + "su copia exportada. Esta acción no se puede deshacer.")
                    .setNegativeButton("Cancelar", null)
                    .setPositiveButton("Eliminar", (d, w) -> io.execute(() -> {
                        final String r = Guardia.borraCaptura(this, f, tipo);
                        runOnUiThread(() -> {
                            toast((r.startsWith("ok") ? "🗑 " : "⚠ ") + r);
                            if (r.startsWith("ok")) {
                                viendo = null;
                                alAcabar.run();
                            }
                        });
                    }))
                    .show();
        } catch (Throwable t) {
            Guardia.log(this, "⚠ visor diálogo: " + Guardia.resumen(t));
        }
    }

    // ═══════════════════════ FOTO: decodificación segura ═══════════════════════
    /** Decodifica en el hilo de fondo: inSampleSize por pantalla, EXIF, y
     *  reintentos ante OutOfMemoryError (escala doble en cada intento). */
    private void decodificaEnFondo(final File f) {
        final int anchoPantalla = Math.max(480,
                getResources().getDisplayMetrics().widthPixels);
        io.execute(() -> {
            Bitmap bm = null;
            int muestra = 1;
            for (int intento = 0; intento < 4 && bm == null; intento++) {
                try {
                    BitmapFactory.Options o = new BitmapFactory.Options();
                    o.inJustDecodeBounds = true;
                    BitmapFactory.decodeFile(f.getAbsolutePath(), o);
                    muestra = 1;
                    while (o.outWidth / (muestra * 2) >= anchoPantalla
                            && o.outHeight / (muestra * 2) >= anchoPantalla) muestra *= 2;
                    BitmapFactory.Options o2 = new BitmapFactory.Options();
                    o2.inSampleSize = muestra;
                    o2.inPreferredConfig = Bitmap.Config.RGB_565;
                    bm = BitmapFactory.decodeFile(f.getAbsolutePath(), o2);
                } catch (OutOfMemoryError e) {
                    muestra *= 2; // reintenta más chico
                    bm = null;
                } catch (Throwable t) {
                    break;
                }
            }
            if (bm != null) bm = endereza(f, bm);
            final Bitmap listo = bm;
            runOnUiThread(() -> {
                if (foto == null || viendo == null || !viendo.equals(f)) return;
                if (listo != null) {
                    foto.setImageBitmap(listo);
                    foto.setScaleType(ImageView.ScaleType.FIT_CENTER);
                } else {
                    toast("No pude abrir esta imagen (puede estar dañada)");
                }
            });
        });
    }

    /** Corrige la orientación según EXIF (fotos giradas se ven derechas). */
    private Bitmap endereza(File f, Bitmap bm) {
        try {
            ExifInterface ex = new ExifInterface(f.getAbsolutePath());
            int g = ex.getAttributeInt(ExifInterface.TAG_ORIENTATION,
                    ExifInterface.ORIENTATION_NORMAL);
            int grados = 0;
            if (g == ExifInterface.ORIENTATION_ROTATE_90) grados = 90;
            else if (g == ExifInterface.ORIENTATION_ROTATE_180) grados = 180;
            else if (g == ExifInterface.ORIENTATION_ROTATE_270) grados = 270;
            if (grados != 0) {
                Matrix m = new Matrix();
                m.postRotate(grados);
                Bitmap r = Bitmap.createBitmap(bm, 0, 0, bm.getWidth(), bm.getHeight(), m, true);
                if (r != bm) bm.recycle();
                return r;
            }
        } catch (Throwable t) {
            android.util.Log.e("AniaGuardian", "exif", t);
        }
        return bm;
    }

    // ═══════════════════════ helpers ═══════════════════════
    /** Clasificación real por extensión/MIME; la carpeta solo decide el empate. */
    private String clasifica(File f, String carpeta) {
        String mime = Guardia.mimeDe(f);
        if (mime.startsWith("image/")) return "foto";
        if (mime.startsWith("video/")) return "video";
        if (mime.startsWith("audio/")) return "audio";
        return carpeta.equals("audios") ? "audio"
                : carpeta.equals("videos") ? "video" : "foto";
    }

    /** Quita todo lo que está debajo del resumen (título, crédito, resumen quedan). */
    private void recortaRaiz() {
        while (raiz.getChildCount() > 3) raiz.removeViewAt(raiz.getChildCount() - 1);
    }

    private LinearLayout.LayoutParams estira() {
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(0, -2);
        lp.weight = 1;
        return lp;
    }

    /** Botón compacto para la fila: visible y tocable, no depende de long-press. */
    private TextView miniBoton(String simbolo, int color, View.OnClickListener alTocar) {
        TextView b = new TextView(this);
        b.setText(simbolo);
        b.setTextSize(16);
        b.setGravity(Gravity.CENTER);
        b.setMinWidth(dp(40));
        b.setMinHeight(dp(40));
        b.setPadding(dp(6), dp(4), dp(6), dp(4));
        fondo(b, color, 8);
        b.setClickable(true);
        b.setOnClickListener(alTocar);
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(-2, -2);
        lp.leftMargin = dp(6);
        b.setLayoutParams(lp);
        return b;
    }

    private void paraReproductor() {
        try { if (video != null) video.stopPlayback(); } catch (Throwable ignored) { }
        video = null;
        foto = null;
    }

    @Override
    protected void onPause() {
        super.onPause();
        try { if (video != null && video.canPause()) video.pause(); } catch (Throwable ignored) { }
    }

    @Override
    public void onBackPressed() {
        if (viendo != null) mostrarLista();
        else super.onBackPressed();
    }

    @Override
    protected void onDestroy() {
        paraReproductor();
        io.shutdownNow();
        super.onDestroy();
    }

    private String nombreBonito(String n) {
        return n.replace("ania_audio_", "🎙 audio ").replace("ania_video_", "🎥 video ")
                .replace("ania_foto_", "📷 foto ").replace(".m4a", "").replace(".mp4", "")
                .replace(".jpg", "");
    }

    private String fecha(File f) {
        try {
            return new SimpleDateFormat("dd/MM/yyyy HH:mm", Locale.getDefault())
                    .format(new Date(f.lastModified()));
        } catch (Throwable t) {
            return "";
        }
    }

    private int dp(int v) { return Math.round(v * getResources().getDisplayMetrics().density); }

    private LinearLayout.LayoutParams Layout(int w, int h, int mt, int mb) {
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(w, h);
        lp.topMargin = mt; lp.bottomMargin = mb;
        return lp;
    }

    private void fondo(View v, int color, int radio) {
        android.graphics.drawable.GradientDrawable g = new android.graphics.drawable.GradientDrawable();
        g.setColor(color);
        g.setCornerRadius(dp(radio));
        v.setBackground(g);
    }

    private Button boton(String txt, int color) {
        Button b = new Button(this);
        b.setText(txt);
        b.setTextColor(Color.parseColor("#06131c"));
        b.setTextSize(13);
        b.setTypeface(Typeface.DEFAULT_BOLD);
        b.setAllCaps(false);
        b.setPadding(dp(12), dp(10), dp(12), dp(10));
        fondo(b, color, 12);
        raiz.addView(b, Layout(-1, -2, dp(2), dp(6)));
        return b;
    }

    private void toast(String s) {
        try { Toast.makeText(this, s, Toast.LENGTH_LONG).show(); } catch (Throwable ignored) { }
    }

    /** Pantalla de emergencia: blanca, legible, con el error — nunca negra. */
    private void pantallaEmergencia(Throwable t) {
        try {
            android.util.Log.e("AniaGuardian", "visor", t);
            TextView tv = new TextView(this);
            tv.setBackgroundColor(Color.WHITE);
            tv.setTextColor(Color.parseColor("#b00020"));
            tv.setTextSize(14);
            tv.setPadding(dp(14), dp(14), dp(14), dp(14));
            tv.setText("⚠ El visor tuvo un problema:\n\n" + Guardia.resumen(t)
                    + "\n\nVuelve a abrir VER CAPTURAS; las capturas están a salvo DENTRO de la app.");
            setContentView(tv);
        } catch (Throwable ignored) { }
    }
}
