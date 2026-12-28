package com.aniaguardian.app;

import android.app.Activity;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.graphics.Color;
import android.graphics.Typeface;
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
import java.util.Date;
import java.util.List;
import java.util.Locale;

/**
 * ANIA GUARDIÁN v1.6 · VISOR DE CAPTURAS DENTRO DE LA APK
 * (el modelo de Ania la asistente: lista → tocar → se ve o suena DENTRO
 * de la app, sin abrir la galería ni exportar nada; exportar es una
 * decisión tuya, archivo por archivo).
 *  · 📷 fotos → se ven a tamaño completo dentro de la APK
 *  · 🎥 videos → se reproducen aquí mismo (con barra de avance)
 *  · 🎙 audios → suenan aquí mismo (con barra de avance)
 *  · 📤 EXPORTAR ESTE A LA GALERÍA — solo si lo pides, uno a uno
 *  · 📤 EXPORTAR TODO sigue disponible por si hace falta de una vez
 * Nada sale de la APK por mirar: la copia privada SIEMPRE se queda.
 */
public class VisorCapturas extends Activity {

    private static final int CFONDO = 0xff071723;
    private static final int CTARJETA = 0xff0f2434;
    private static final int CTXT = 0xffdce8f5;
    private static final int CDIM = 0xff6f86a8;
    private static final int CACENTO = 0xff1cc8ff;

    private LinearLayout raiz;
    private TextView resumen;

    /** Archivo que se está viendo ahora (null = se ve la lista). */
    private File viendo;
    private String tipoViendo;
    private VideoView video;
    private ImageView foto;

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
            titulo.setPadding(0, dp(4), 0, dp(2));
            raiz.addView(titulo, Layout(-1, -2, 0, dp(2)));

            TextView por = new TextView(this);
            por.setText("v1.6 · solo creado por Carlos Andres Lorenzo Marro");
            por.setTextColor(Color.parseColor("#8fa3b5"));
            por.setTextSize(11);
            por.setGravity(Gravity.CENTER);
            por.setPadding(0, 0, 0, dp(8));
            raiz.addView(por, Layout(-1, -2, 0, dp(6)));

            resumen = new TextView(this);
            resumen.setTextColor(CDIM);
            resumen.setTextSize(12);
            resumen.setPadding(dp(10), dp(8), dp(10), dp(8));
            fondo(resumen, CTARJETA, 10);
            raiz.addView(resumen, Layout(-1, -2, 0, dp(6)));

            mostrarLista();
            setContentView(raiz);
        } catch (Throwable t) {
            pantallaEmergencia(t);
        }
    }

    // ═══════════════════════ LISTA (todo lo capturado) ═══════════════════════
    private void mostrarLista() {
        try {
            viendo = null;
            paraReproductor();
            // limpiar todo lo que venía debajo del resumen
            while (raiz.getChildCount() > 3) raiz.removeViewAt(raiz.getChildCount() - 1);

            List<File> todos = new ArrayList<>();
            int total = 0, pend = 0;
            String[] tipos = { "videos", "audios", "fotos" }; // lo más pesado primero
            for (String tipo : tipos) {
                File[] fs = Guardia.carpetaPrivada(this, tipo).listFiles();
                if (fs == null) continue;
                java.util.Arrays.sort(fs, (x, y) -> Long.compare(y.lastModified(), x.lastModified()));
                for (File f : fs) if (f.isFile()) {
                    todos.add(f);
                    total++;
                    if (!Guardia.exportado(this, f.getName())) pend++;
                }
            }
            resumen.setText(total == 0
                    ? "Aún no hay capturas. Todo lo que Ania Guardián grabe queda DENTRO de la app."
                    : total + " captura(s) · " + pend + " aún solo aquí 🔒 · " + (total - pend) + " ya en la galería 📤");

            if (total == 0) {
                TextView vacio = new TextView(this);
                vacio.setText("🔒 Guardian/fotos · Guardian/audios · Guardian/videos\n\n"
                        + "Las capturas se guardan DENTRO de la APK y solo se ven aquí, como la música y los videos en Ania.");
                vacio.setTextColor(CDIM);
                vacio.setTextSize(13);
                vacio.setPadding(dp(12), dp(16), dp(12), dp(16));
                fondo(vacio, CTARJETA, 12);
                raiz.addView(vacio, Layout(-1, -2, dp(8), dp(8)));
                return;
            }

            ScrollView sc = new ScrollView(this);
            sc.setFillViewport(true);
            LinearLayout cuerpo = new LinearLayout(this);
            cuerpo.setOrientation(LinearLayout.VERTICAL);
            // reordenar: videos, audios, fotos (el orden de la lectura ya lo da 'tipos')
            for (File f : todos) cuerpo.addView(fila(f, tipoDe(f)));
            sc.addView(cuerpo, new ViewGroup.LayoutParams(-1, -2));
            raiz.addView(sc, Layout(-1, -2, dp(4), dp(8)));

            Button todo = boton("📤  EXPORTAR TODO A LA GALERÍA (lo aún no exportado)", 0xffffb020);
            todo.setOnClickListener(v -> {
                String r = Guardia.exportaTodo(this);
                toast((r.startsWith("ok") || r.contains("todo ya estaba") ? "📤 " : "⚠ ") + r);
                mostrarLista();
            });
        } catch (Throwable t) {
            pantallaEmergencia(t);
        }
    }

    /** Una fila de la lista: icono + nombre + KB · fecha · estado. Tocar = ver. */
    private View fila(final File f, final String tipo) {
        LinearLayout fila = new LinearLayout(this);
        fila.setOrientation(LinearLayout.HORIZONTAL);
        fila.setGravity(Gravity.CENTER_VERTICAL);
        fila.setPadding(dp(12), dp(10), dp(12), dp(10));
        fondo(fila, CTARJETA, 10);

        TextView icono = new TextView(this);
        icono.setTextSize(20);
        icono.setText("video".equals(tipo) ? "🎥" : "audio".equals(tipo) ? "🎙" : "📷");
        icono.setPadding(0, 0, dp(10), 0);
        fila.addView(icono, new LinearLayout.LayoutParams(-2, -2));

        LinearLayout txts = new LinearLayout(this);
        txts.setOrientation(LinearLayout.VERTICAL);
        TextView nom = new TextView(this);
        nom.setText(nombreBonito(f.getName()));
        nom.setTextColor(CTXT);
        nom.setTextSize(13);
        nom.setTypeface(Typeface.DEFAULT_BOLD);
        nom.setMaxLines(1);
        TextView meta = new TextView(this);
        meta.setText((f.length() / 1024) + " KB · " + fecha(f) + " · "
                + (Guardia.exportado(this, f.getName()) ? "📤 ya en la galería" : "🔒 solo aquí"));
        meta.setTextColor(CDIM);
        meta.setTextSize(11);
        txts.addView(nom, new LinearLayout.LayoutParams(-2, -2));
        txts.addView(meta, new LinearLayout.LayoutParams(-2, -2));
        fila.addView(txts, new LinearLayout.LayoutParams(-1, -2));

        TextView flecha = new TextView(this);
        flecha.setText("›");
        flecha.setTextColor(Color.parseColor("#1cc8ff"));
        flecha.setTextSize(20);
        flecha.setPadding(dp(8), 0, 0, 0);
        fila.addView(flecha, new LinearLayout.LayoutParams(-2, -2));

        fila.setOnClickListener(v -> mostrarArchivo(f, tipo));
        LinearLayout.LayoutParams lp = Layout(-1, -2, 0, dp(6));
        raiz.addView(fila, lp);
        return fila;
    }

    // ═══════════════════ VISOR: se ve/suena DENTRO de la APK ═══════════════════
    private void mostrarArchivo(final File f, final String tipo) {
        try {
            viendo = f;
            tipoViendo = tipo;
            paraReproductor();
            while (raiz.getChildCount() > 3) raiz.removeViewAt(raiz.getChildCount() - 1);

            Button volver = boton("◀  VOLVER A LA LISTA", 0xff8f9dff);
            volver.setOnClickListener(v -> mostrarLista());

            TextView nom = new TextView(this);
            nom.setText(nombreBonito(f.getName()));
            nom.setTextColor(CTXT);
            nom.setTextSize(14);
            nom.setTypeface(Typeface.DEFAULT_BOLD);
            nom.setGravity(Gravity.CENTER);
            nom.setPadding(dp(8), dp(6), dp(8), dp(2));
            nom.setMaxLines(2);
            raiz.addView(nom, Layout(-1, -2, dp(4), 0));

            TextView meta = new TextView(this);
            meta.setText((f.length() / 1024) + " KB · " + fecha(f) + " · "
                    + ("video".equals(tipo) ? "video" : "audio".equals(tipo) ? "audio" : "foto")
                    + " · se ve/suena DENTRO de la APK");
            meta.setTextColor(CDIM);
            meta.setTextSize(11);
            meta.setGravity(Gravity.CENTER);
            meta.setPadding(0, 0, 0, dp(6));
            raiz.addView(meta, Layout(-1, -2, 0, dp(4)));

            if ("video".equals(tipo) || "audio".equals(tipo)) {
                // 🎥 / 🎙 dentro de la app, con MediaController (como Ania reproduce)
                video = new VideoView(this);
                video.setMediaController(new MediaController(this));
                video.setBackgroundColor(Color.BLACK);
                video.setVideoURI(Uri.fromFile(f));
                video.setOnPreparedListener(MediaPlayer::start);
                video.setOnErrorListener((mp, what, extra) -> {
                    toast("El reproductor no pudo abrir este archivo (" + what + ")");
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
                Bitmap bm = decodifica(f);
                if (bm != null) foto.setImageBitmap(bm);
                else toast("No pude abrir la imagen");
                raiz.addView(foto, Layout(-1, dp(300), dp(2), dp(8)));
            }

            TextView esta = new TextView(this);
            esta.setText(Guardia.exportado(this, f.getName())
                    ? "📤 Este archivo ya está en la galería (Pictures/Music/Movies · AniaGuardian). La copia privada sigue DENTRO de la app."
                    : "🔒 Este archivo está DENTRO de la APK y no sale a la galería salvo que lo exportes tú.");
            esta.setTextColor(CDIM);
            esta.setTextSize(11);
            esta.setPadding(dp(8), dp(4), dp(8), dp(4));
            fondo(esta, CTARJETA, 10);
            raiz.addView(esta, Layout(-1, -2, 0, dp(8)));

            Button exporta = boton("📤  EXPORTAR ESTE A LA GALERÍA", 0xff2ad17e);
            exporta.setOnClickListener(v -> {
                String r = Guardia.exportaAGaleria(this, f, tipo);
                boolean bien = r.startsWith("ok");
                toast((bien ? "📤 " : "⚠ ") + (bien
                        ? "Copiado a la galería (AniaGuardian). La copia privada sigue aquí." : r));
                mostrarArchivo(f, tipo); // refresca el estado 🔒→📤
            });
        } catch (Throwable t) {
            pantallaEmergencia(t);
        }
    }

    // ═══════════════════════ helpers ═══════════════════════
    private void paraReproductor() {
        try { if (video != null) { video.stopPlayback(); } } catch (Throwable ignored) { }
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
        super.onDestroy();
    }

    private String tipoDe(File f) {
        File padre = f.getParentFile();
        String n = padre != null ? padre.getName() : "";
        if (n.contains("video")) return "video";
        if (n.contains("audio")) return "audio";
        return "foto";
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

    /** Foto a tamaño razonable para no quedarnos sin memoria. */
    private Bitmap decodifica(File f) {
        try {
            BitmapFactory.Options o = new BitmapFactory.Options();
            o.inJustDecodeBounds = true;
            BitmapFactory.decodeFile(f.getAbsolutePath(), o);
            int muestra = 1;
            while (o.outWidth / (muestra * 2) >= 1000 && o.outHeight / (muestra * 2) >= 1000) muestra *= 2;
            BitmapFactory.Options o2 = new BitmapFactory.Options();
            o2.inSampleSize = muestra;
            o2.inPreferredConfig = Bitmap.Config.RGB_565;
            return BitmapFactory.decodeFile(f.getAbsolutePath(), o2);
        } catch (Throwable t) {
            return null;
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
        Toast.makeText(this, s, Toast.LENGTH_LONG).show();
    }

    /** Pantalla de emergencia: blanca, legible, con el error — nunca negra. */
    private void pantallaEmergencia(Throwable t) {
        try {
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
