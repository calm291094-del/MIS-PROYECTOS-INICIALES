package com.ania.transcriptor;

import android.app.Activity;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.graphics.Paint;
import android.graphics.pdf.PdfDocument;
import android.net.Uri;
import android.webkit.JavascriptInterface;

import org.json.JSONArray;
import org.json.JSONObject;

import java.io.File;
import java.io.FileOutputStream;
import java.io.OutputStream;
import java.nio.charset.StandardCharsets;
import java.text.SimpleDateFormat;
import java.util.ArrayList;
import java.util.Date;
import java.util.List;
import java.util.Locale;
import java.util.zip.ZipEntry;
import java.util.zip.ZipInputStream;
import java.util.zip.ZipOutputStream;

/**
 * ANIA TRANSCRIPTOR · PUENTE JS↔ANDROID (v1.0)
 *  · Voz a texto 100% offline con Vosk (modelo español incluido en la APK)
 *  · Diccionario español editable: si tiene palabras, se usa como GRAMÁTICA
 *    (reconocimiento preciso); si está vacío, se usa el modelo completo
 *  · Trabajos guardados en el móvil (trabajos/)
 *  · Exportar a Word (.docx real, OOXML mínimo escrito a mano), PDF
 *    (android.graphics.pdf) y TXT, y compartirlos por cualquier app
 */
public class Puente {

    static Activity act;
    // v1.3 · motor de voz de ANIA: modelo compartido + captura propia del
    // micro (AudioSource.MIC). SpeechService de vosk NPEa en MIUI/Huawei.
    static volatile org.vosk.Model modelo;
    static volatile boolean preparando = false;
    static volatile String errorModelo = null;
    static final Object LLAVE_MOD = new Object();
    static org.vosk.Recognizer rec = null;      // creado UNA vez, reutilizado
    static String recGram = null;               // gramática con la que se creó
    static volatile HiloMicro hiloMic = null;

    public Puente(Activity a) { act = a; }

    static SharedPreferences cfg(Context c) {
        return c.getSharedPreferences("trans_cfg", Context.MODE_PRIVATE);
    }

    static File carpeta(Context c, String nombre) {
        File f = new File(c.getFilesDir(), nombre);
        if (!f.exists()) f.mkdirs();
        return f;
    }

    static File exportos(Context c) {
        File f = new File(c.getExternalFilesDir(null), "Exportos");
        if (!f.exists()) f.mkdirs();
        return f;
    }

    static void avisa(String js) {
        if (MainActivity.wv != null) MainActivity.wv.post(() ->
                MainActivity.wv.evaluateJavascript(js, null));
    }

    // ════════════════ VOZ (Vosk offline) · v1.3 ════════════════
    // Motor portado de ANIA v7.10 (el que SÍ funciona en este móvil):
    //  · new Model() solo tras verificar integridad del desempaquetado;
    //  · micrófono con AudioSource.MIC en hilo propio (NO SpeechService,
    //    que abre VOICE_RECOGNITION fijo y NPEa en MIUI/Huawei);
    //  · reconocedor reutilizado con reset() por sesión;
    //  · preparación en hilo secundario, sin congelar el puente JS.

    static File dirModelo(Context c) {
        return new File(new File(c.getFilesDir(), "vosk"), "vosk-model-small-es-0.42");
    }

    static File marcaVosk(Context c) {
        return new File(new File(c.getFilesDir(), "vosk"), "vosk_listo.txt");
    }

    static void borra(File f) {
        if (f == null || !f.exists()) return;
        File[] hs = f.listFiles();
        if (hs != null) for (File h : hs) borra(h);
        f.delete();
    }

    static void desempaqueta(Context c) throws Exception {
        File destino = new File(c.getFilesDir(), "vosk");
        destino.mkdirs();
        java.io.InputStream in = c.getAssets().open("model/vosk-es.zip");
        ZipInputStream z = new ZipInputStream(in);
        ZipEntry en;
        byte[] buf = new byte[65536];
        while ((en = z.getNextEntry()) != null) {
            if (en.isDirectory()) continue;
            File f = new File(destino, en.getName());
            f.getParentFile().mkdirs();
            FileOutputStream fo = new FileOutputStream(f);
            int n;
            while ((n = z.read(buf)) > 0) fo.write(buf, 0, n);
            fo.close();
            z.closeEntry();
        }
        z.close();
        in.close();
        marcaVosk(c).createNewFile();
    }

    static String nombreErr(Throwable t) {
        String m = t.getMessage();
        return t.getClass().getSimpleName() + (m == null || m.isEmpty() ? "" : (": " + m));
    }

    /** Carga el modelo UNA vez para todos. Verifica integridad, re-desempaqueta
     *  UNA sola vez si está a medias y NUNCA lanza fuera (devuelve null si falló;
     *  el motivo queda en errorModelo para el diagnóstico en pantalla). */
    static org.vosk.Model cargaModelo(Context c) {
        synchronized (LLAVE_MOD) {
            if (modelo != null) return modelo;
            if (preparando) return null;
            preparando = true;
            try {
                try {
                    File dir = dirModelo(c);
                    if (!new File(dir, "am/final.mdl").exists()
                            || !new File(dir, "conf/model.conf").exists()
                            || !marcaVosk(c).exists()) {
                        borra(dir);          // desempaquetado interrumpido → desde cero
                        desempaqueta(c);
                    }
                    modelo = new org.vosk.Model(dir.getAbsolutePath());
                    errorModelo = null;
                } catch (Throwable t) {
                    errorModelo = nombreErr(t);
                    // UN solo re-desempaquetado limpio (apagón dejó el zip a medias)
                    try {
                        File dir2 = dirModelo(c);
                        borra(dir2);
                        try { marcaVosk(c).delete(); } catch (Exception e2) { }
                        desempaqueta(c);
                        modelo = new org.vosk.Model(dir2.getAbsolutePath());
                        errorModelo = null;
                    } catch (Throwable t2) {
                        errorModelo = nombreErr(t2);
                        try { marcaVosk(c).delete(); } catch (Exception e2) { }
                        modelo = null;
                    }
                }
                return modelo;
            } finally {
                preparando = false;
            }
        }
    }

    static void arrancaPreparacion() {
        new Thread(() -> cargaModelo(act), "prepara-modelo").start();
    }

    /** @JavascriptInterface */ @JavascriptInterface
    public String preparar() {
        if (modelo != null) return "ok";
        arrancaPreparacion();                 // en segundo plano, sin bloquear
        return "preparando";
    }

    /** El JS pregunta cada 2,5 s mientras prepara. */
    @JavascriptInterface
    public String vozLista() {
        if (modelo != null) return "ok";
        if (errorModelo != null) return "error:" + errorModelo;
        if (!preparando) arrancaPreparacion();
        return "no";
    }

    static void paraHilo() {
        try { if (hiloMic != null) { hiloMic.interrupt(); hiloMic.join(900); } } catch (Throwable t) { }
        hiloMic = null;
    }

    /** v1.3 · Captura PROPIA del micrófono (réplica del bucle interno de vosk,
     *  como en Ania v7.10): AudioSource.MIC, verificación de estado con mensajes
     *  claros y 0,2 s por lectura → acceptWaveForm → parciales/finales al JS. */
    class HiloMicro extends Thread {
        final org.vosk.Recognizer recRef;
        android.media.AudioRecord ar = null;
        HiloMicro(org.vosk.Recognizer r) { recRef = r; }
        @Override public void run() {
            try {
                int min = android.media.AudioRecord.getMinBufferSize(16000,
                        android.media.AudioFormat.CHANNEL_IN_MONO,
                        android.media.AudioFormat.ENCODING_PCM_16BIT);
                ar = new android.media.AudioRecord(android.media.MediaRecorder.AudioSource.MIC,
                        16000, android.media.AudioFormat.CHANNEL_IN_MONO,
                        android.media.AudioFormat.ENCODING_PCM_16BIT, Math.max(min, 3200) * 2);
                if (ar.getState() != android.media.AudioRecord.STATE_INITIALIZED) {
                    throw new java.io.IOException("el micrófono está ocupado por otra app — ciérrala e inténtalo otra vez");
                }
                ar.startRecording();
                if (ar.getRecordingState() != android.media.AudioRecord.RECORDSTATE_RECORDING) {
                    throw new java.io.IOException("el micrófono se abrió pero no arrancó a grabar");
                }
                try { recRef.reset(); } catch (Throwable t) { }   // sesión limpia
                short[] buf = new short[3200];   // 0,2 s a 16 kHz
                while (!Thread.currentThread().isInterrupted()) {
                    int n = ar.read(buf, 0, buf.length);
                    if (n <= 0) continue;
                    if (recRef.acceptWaveForm(buf, n)) {
                        String t = new JSONObject(recRef.getResult()).optString("text", "");
                        if (!t.isEmpty()) avisa("if(window.__final) window.__final(" + JSONObject.quote(t) + ");");
                    } else {
                        String p = new JSONObject(recRef.getPartialResult()).optString("partial", "");
                        if (!p.isEmpty()) avisa("if(window.__parcial) window.__parcial(" + JSONObject.quote(p) + ");");
                    }
                }
            } catch (Throwable e) {
                // parada limpia (botón PARAR → interrupt): silencio;
                // cualquier otra cosa sí es un error real y se avisa
                if (!(e instanceof InterruptedException) && !Thread.currentThread().isInterrupted()) {
                    avisa("if(window.__vozError) window.__vozError(" + JSONObject.quote(nombreErr(e)) + ");");
                }
            } finally {
                try { if (ar != null) ar.stop(); } catch (Throwable t) { }
                try { if (ar != null) ar.release(); } catch (Throwable t) { }
            }
        }
    }

    @JavascriptInterface
    public String escuchar() {
        try {
            if (act.checkSelfPermission("android.permission.RECORD_AUDIO")
                    != android.content.pm.PackageManager.PERMISSION_GRANTED) {
                MainActivity.pedirMicrofono();
                return "permiso";
            }
            if (modelo == null) {
                arrancaPreparacion();
                return "preparando";
            }
            paraHilo();
            String d = diccionario(act).trim();
            String gram = d.isEmpty() ? null : diccComoJson(act).toString();
            boolean distinta = (gram == null) != (recGram == null)
                    || (gram != null && !gram.equals(recGram));
            if (rec == null || distinta) {
                try { if (rec != null) rec.close(); } catch (Throwable t) { }
                rec = gram == null ? new org.vosk.Recognizer(modelo, 16000.0f)
                                   : new org.vosk.Recognizer(modelo, 16000.0f, gram);
                recGram = gram;
            }
            try { rec.setWords(true); } catch (Throwable t) { }
            hiloMic = new HiloMicro(rec);
            hiloMic.start();
            return "ok";
        } catch (Throwable t) {
            return "error:" + nombreErr(t);
        }
    }

    /** @JavascriptInterface */ @JavascriptInterface
    public String parar() { paraHilo(); return "ok"; }

    static String esc(String s) {
        return s == null ? "" : s.replace("&", "&amp;").replace("<", "&lt;")
                .replace(">", "&gt;").replace("\"", "&quot;").replace("'", "&apos;");
    }

    /** @JavascriptInterface */ @JavascriptInterface
    public String setDiccionario(String palabras) {
        cfg(act).edit().putString("dicc", palabras == null ? "" : palabras).apply();
        return "ok";
    }

    /** @JavascriptInterface */ @JavascriptInterface
    public String diccionario() { return diccionario(act); }

    static String diccionario(Context c) {
        return cfg(c).getString("dicc", "");
    }

    static JSONArray diccComoJson(Context c) {
        String[] p = diccionario(c).split("[,\\n]");
        JSONArray j = new JSONArray();
        try {
            for (String w : p) {
                String q = w.trim().toLowerCase(new Locale("es"));
                if (!q.isEmpty()) j.put(q);
            }
        } catch (Throwable t) { }
        return j;
    }

    static void pararTodo() { paraHilo(); }

    // ════════════════ TRABAJOS GUARDADOS ════════════════

    static File trabajo(Context c, String nombre) {
        String limpio = nombre == null ? "" : nombre.replaceAll("[^a-zA-Z0-9áéíóúÁÉÍÓÚñÑüÜ _\\-().]", "_").trim();
        if (limpio.isEmpty()) limpio = "trabajo";
        if (!limpio.toLowerCase(Locale.ENGLISH).endsWith(".txt")) limpio += ".txt";
        return new File(carpeta(c, "trabajos"), limpio);
    }

    /** @JavascriptInterface */ @JavascriptInterface
    public String guardar(String nombre, String texto) {
        try {
            FileOutputStream o = new FileOutputStream(trabajo(act, nombre));
            o.write((texto == null ? "" : texto).getBytes(StandardCharsets.UTF_8));
            o.close();
            return "ok";
        } catch (Throwable t) { return "error:" + t.getClass().getSimpleName(); }
    }

    /** @JavascriptInterface */ @JavascriptInterface
    public String cargar(String nombre) {
        try {
            return "texto:" + new String(java.nio.file.Files.readAllBytes(
                    trabajo(act, nombre).toPath()), StandardCharsets.UTF_8);
        } catch (Throwable t) { return "error:" + t.getClass().getSimpleName(); }
    }

    /** @JavascriptInterface */ @JavascriptInterface
    public String borrar(String nombre) {
        File f = trabajo(act, nombre);
        return (f.exists() && f.delete()) ? "ok" : "error";
    }

    /** @JavascriptInterface */ @JavascriptInterface
    public String trabajos() {
        try {
            File[] fs = carpeta(act, "trabajos").listFiles();
            JSONArray j = new JSONArray();
            SimpleDateFormat f = new SimpleDateFormat("dd/MM/yyyy HH:mm", new Locale("es"));
            if (fs != null) for (File x : fs) {
                JSONObject o = new JSONObject();
                o.put("n", x.getName().replaceAll("\\.txt$", ""));
                o.put("f", f.format(new Date(x.lastModified())));
                o.put("t", x.length());
                j.put(o);
            }
            return j.toString();
        } catch (Throwable t) { return "[]"; }
    }

    // ════════════════ EXPORTAR WORD (.docx OOXML mínimo) ════════════════

    static String docxDocument(String titulo, String texto) {
        StringBuilder p = new StringBuilder();
        String[] lineas = (texto == null ? "" : texto.replace("\r", "")).split("\n", -1);
        for (String l : lineas) {
            if (l.trim().isEmpty()) { p.append("<w:p/>"); continue; }
            p.append("<w:p><w:r><w:t xml:space=\"preserve\">").append(esc(l)).append("</w:t></w:r></w:p>");
        }
        return "<?xml version=\"1.0\" encoding=\"UTF-8\" standalone=\"yes\"?>"
            + "<w:document xmlns:w=\"http://schemas.openxmlformats.org/wordprocessingml/2006/main\">"
            + "<w:body>"
            + "<w:p><w:pPr><w:jc w:val=\"center\"/></w:pPr><w:r><w:rPr><w:b/><w:sz w:val=\"32\"/>"
            + "</w:rPr><w:t xml:space=\"preserve\">" + esc(titulo) + "</w:t></w:r></w:p>"
            + p
            + "<w:sectPr><w:pgSz w:w=\"11906\" w:h=\"16838\"/>"
            + "<w:pgMar w:top=\"1418\" w:right=\"1418\" w:bottom=\"1418\" w:left=\"1418\"/></w:sectPr>"
            + "</w:body></w:document>";
    }

    static void escribeDocx(File salida, String titulo, String texto) throws Exception {
        FileOutputStream z = new FileOutputStream(salida);
        ZipOutputStream zip = new ZipOutputStream(z, StandardCharsets.UTF_8);
        String ct = "<?xml version=\"1.0\" encoding=\"UTF-8\" standalone=\"yes\"?>"
            + "<Types xmlns=\"http://schemas.openxmlformats.org/package/2006/content-types\">"
            + "<Default Extension=\"rels\" ContentType=\"application/vnd.openxmlformats-package.relationships+xml\"/>"
            + "<Default Extension=\"xml\" ContentType=\"application/xml\"/>"
            + "<Override PartName=\"/word/document.xml\" ContentType=\"application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml\"/>"
            + "</Types>";
        String rels = "<?xml version=\"1.0\" encoding=\"UTF-8\" standalone=\"yes\"?>"
            + "<Relationships xmlns=\"http://schemas.openxmlformats.org/package/2006/relationships\">"
            + "<Relationship Id=\"rId1\" Type=\"http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument\" Target=\"word/document.xml\"/>"
            + "</Relationships>";
        pon(zip, "[Content_Types].xml", ct);
        pon(zip, "_rels/.rels", rels);
        pon(zip, "word/document.xml", docxDocument(titulo, texto));
        zip.close();
    }

    static void pon(ZipOutputStream zip, String nombre, String contenido) throws Exception {
        zip.putNextEntry(new ZipEntry(nombre));
        zip.write(contenido.getBytes(StandardCharsets.UTF_8));
        zip.closeEntry();
    }

    // ════════════════ EXPORTAR PDF ════════════════

    static void escribePdf(File salida, String titulo, String texto) throws Exception {
        PdfDocument doc = new PdfDocument();
        Paint tPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
        tPaint.setTextSize(16); tPaint.setFakeBoldText(true);
        tPaint.setColor(0xFF111428);
        // v2.0 · los títulos de sección del documento (líneas que empiezan por ■)
        Paint hPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
        hPaint.setTextSize(13); hPaint.setFakeBoldText(true);
        hPaint.setColor(0xFF4f2fd8);
        Paint pPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
        pPaint.setTextSize(11); pPaint.setColor(0xFF22263c);
        Paint fPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
        fPaint.setTextSize(8); fPaint.setColor(0xFF8a90b8);
        int pagW = 595, pagH = 842, margen = 48;
        float altoLinea = 15.6f;
        List<String> lineas = new ArrayList<>();
        for (String bruta : (texto == null ? "" : texto.replace("\r", "")).split("\n", -1)) {
            if (bruta.isEmpty()) { lineas.add(""); continue; }
            String[] palabras = bruta.split(" ");
            String linea = "";
            for (String w : palabras) {
                String prueba = linea.isEmpty() ? w : linea + " " + w;
                if (pPaint.measureText(prueba) > pagW - margen * 2 && !linea.isEmpty()) {
                    lineas.add(linea); linea = w;
                } else linea = prueba;
            }
            lineas.add(linea);
        }
        int pagina = 1;
        PdfDocument.Page p = null;
        android.graphics.Canvas cv = null;
        float y = 0;
        int total = lineas.size();
        for (int i = 0; i < total; i++) {
            if (p == null) {
                PdfDocument.PageInfo info = new PdfDocument.PageInfo.Builder(pagW, pagH, pagina).create();
                p = doc.startPage(info);
                cv = p.getCanvas();
                y = margen + 18;
                cv.drawText(titulo, margen, y, tPaint);
                y += 24;
                if (pagina == 1) { y = margen + 40; }
            }
            String l = lineas.get(i);
            if (!l.isEmpty()) {
                if (l.startsWith("■ ")) cv.drawText(l.substring(2), margen, y, hPaint);
                else cv.drawText(l, margen, y, pPaint);
            }
            y += altoLinea;
            boolean ultima = (i == total - 1);
            if (y > pagH - margen - 12 || (ultima && p != null)) {
                cv.drawText("Ania Transcriptor Pro · página " + pagina, margen, pagH - margen + 12, fPaint);
                doc.finishPage(p);
                p = null;
                if (!ultima) pagina++;
            }
        }
        FileOutputStream o = new FileOutputStream(salida);
        doc.writeTo(o);
        o.close();
        doc.close();
    }

    static String exporta(Context c, String nombre, String texto, String tipo) {
        try {
            String limpio = nombre == null || nombre.trim().isEmpty()
                    ? "Trabajo" : nombre.replaceAll("[^a-zA-Z0-9áéíóúÁÉÍÓÚñÑüÜ _\\-().]", "_").trim();
            String ext = tipo.equals("word") ? ".docx" : tipo.equals("pdf") ? ".pdf" : ".txt";
            // v2.0 · Markdown llega por el canal TXT con el nombre ya terminado en .md
            if (tipo.equals("txt") && limpio.toLowerCase(Locale.ENGLISH).endsWith(".md")) ext = "";
            File salida = new File(exportos(c), limpio + ext);
            if (tipo.equals("word")) escribeDocx(salida, limpio, texto);
            else if (tipo.equals("pdf")) escribePdf(salida, limpio, texto);
            else {
                FileOutputStream o = new FileOutputStream(salida);
                o.write((texto == null ? "" : texto).getBytes(StandardCharsets.UTF_8));
                o.close();
            }
            return "ok:" + salida.getName();
        } catch (Throwable t) { return "error:" + t.getClass().getSimpleName(); }
    }

    /** @JavascriptInterface */ @JavascriptInterface
    public String exportarWord(String nombre, String texto) { return exporta(act, nombre, texto, "word"); }

    /** @JavascriptInterface */ @JavascriptInterface
    public String exportarPdf(String nombre, String texto) { return exporta(act, nombre, texto, "pdf"); }

    /** @JavascriptInterface */ @JavascriptInterface
    public String exportarTxt(String nombre, String texto) { return exporta(act, nombre, texto, "txt"); }

    /** @JavascriptInterface */ @JavascriptInterface
    public String compartir(String archivo) {
        try {
            File f = new File(exportos(act), archivo);
            if (!f.exists()) return "error:noexiste";
            Uri uri = Uri.parse("content://com.ania.transcriptor.archivos/exporto/" + archivo);
            Intent c = new Intent(Intent.ACTION_SEND);
            c.setType(act.getContentResolver().getType(uri));
            c.putExtra(Intent.EXTRA_STREAM, uri);
            c.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION | Intent.FLAG_ACTIVITY_NEW_TASK);
            act.startActivity(Intent.createChooser(c, "Enviar " + archivo, null));
            return "ok";
        } catch (Throwable t) { return "error:" + t.getClass().getSimpleName(); }
    }

}
