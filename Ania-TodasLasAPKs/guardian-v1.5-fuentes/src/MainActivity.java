package com.aniaguardian.app;

import android.Manifest;
import android.annotation.SuppressLint;
import android.app.Activity;
import android.content.Context;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.hardware.Camera;
import android.hardware.camera2.CameraAccessException;
import android.hardware.camera2.CameraCaptureSession;
import android.hardware.camera2.CameraCharacteristics;
import android.hardware.camera2.CameraDevice;
import android.hardware.camera2.CameraManager;
import android.hardware.camera2.CaptureRequest;
import android.media.Image;
import android.media.ImageReader;
import android.media.MediaRecorder;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.Environment;
import android.os.Handler;
import android.os.HandlerThread;
import android.os.Looper;
import android.provider.Settings;
import android.provider.MediaStore;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import android.widget.Toast;

import java.io.File;
import java.nio.ByteBuffer;
import java.util.ArrayList;
import java.util.List;

/**
 * ANIA GUARDIÁN v1.1 — panel de seguridad.
 * Todo está envuelto en try/catch: la app NO se cierra aunque la cámara
 * esté ocupada, falte un permiso o MediaRecorder falle (v1.0 se cerraba).
 */
public class MainActivity extends Activity {

    private LinearLayout raiz;
    private TextView titulo, estado, log;
    private Button bFoto, bAudio, bVideo, bAdmin, bEscucha, bCapturas, bExportar;

    // grabaciones
    private MediaRecorder grabador;
    private File tmpActual;
    private String tipoActual = "";        // "audio" | "video"
    private Camera camaraVideo;
    private boolean grabandoAudio = false, grabandoVideo = false;

    // cámara de la foto de prueba
    private CameraDevice camaraFoto;
    private HandlerThread hiloCam;
    private Handler hCam;
    private ImageReader lector;

    private static final int COD_PERM = 41;
    private String accionPendiente = "";

    @SuppressLint("SetTextI18n")
    @Override
    protected void onCreate(Bundle b) {
        super.onCreate(b);

        // ── escudo anti-cierre v2: en hilos de fondo evita el cierre; si el
        //    HILO DE LA INTERFAZ muere, se lo devuelve al sistema (aviso
        //    visible + reinicio automático) — nunca una pantalla negra ──
        final Thread.UncaughtExceptionHandler previo =
                Thread.getDefaultUncaughtExceptionHandler();
        Thread.setDefaultUncaughtExceptionHandler((t, e) -> {
            boolean esUI = t != null && t == Looper.getMainLooper().getThread();
            try {
                Guardia.log(this, (esUI ? "⚠ error en pantalla: " : "⚠ evité un cierre: ")
                        + Guardia.resumen(e));
            } catch (Throwable ignored) { }
            if (esUI && previo != null) {
                previo.uncaughtException(t, e);
                return;
            }
            try {
                Toast.makeText(this, "Guardián evitó un cierre: "
                        + Guardia.resumen(e), Toast.LENGTH_LONG).show();
            } catch (Throwable ignored) { }
        });

        // ── interfaz 100% programática (estilo Ania: oscuro + cian).
        //    Si algo falla al dibujar, se muestra una pantalla de emergencia
        //    blanca con el error — jamás una pantalla negra ──
        int CFONDO = Color.parseColor("#0a0e14");
        int CTARJETA = Color.parseColor("#101722");
        int CCIAN = Color.parseColor("#1cc8ff");
        int CVERDE = Color.parseColor("#38f8c8");
        int CROJO = Color.parseColor("#ff5c6e");
        int CAMBAR = Color.parseColor("#ffb020");
        int CTEXTO = Color.parseColor("#dff1ff");
        try {
            construyeInterfaz(CFONDO, CTARJETA, CCIAN, CVERDE, CAMBAR);
        } catch (Throwable t) {
            interfazEmergencia(t);
        }
    }

    private void construyeInterfaz(int CFONDO, int CTARJETA, int CCIAN,
                                   int CVERDE, int CAMBAR) throws Exception {
        ScrollView sc = new ScrollView(this);
        sc.setBackgroundColor(CFONDO);
        sc.setFillViewport(true);
        raiz = new LinearLayout(this);
        raiz.setOrientation(LinearLayout.VERTICAL);
        raiz.setPadding(dp(16), dp(20), dp(16), dp(28));
        sc.addView(raiz, new ViewGroup.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT));
        setContentView(sc);
        try {
            getWindow().setNavigationBarColor(CFONDO);
            getWindow().setStatusBarColor(CFONDO);
        } catch (Throwable ignored) { }

        titulo = new TextView(this);
        titulo.setText("🛡 ANIA GUARDIÁN");
        titulo.setTextColor(CCIAN);
        titulo.setTextSize(24);
        titulo.setTypeface(Typeface.DEFAULT_BOLD);
        titulo.setGravity(Gravity.CENTER);
        titulo.setPadding(0, dp(6), 0, dp(2));
        raiz.addView(titulo);

        TextView sub = new TextView(this);
        sub.setText("v1.5 · video arreglado · medios privados + exportar a galería");
        sub.setTextColor(Color.parseColor("#6f86a8"));
        sub.setTextSize(12);
        sub.setGravity(Gravity.CENTER);
        sub.setPadding(0, 0, 0, dp(4));
        raiz.addView(sub);

        TextView creada = new TextView(this);
        creada.setText("solo creado por Carlos Andres Lorenzo Marro");
        creada.setTextColor(Color.parseColor("#c9cdf1"));
        creada.setTextSize(11);
        creada.setGravity(Gravity.CENTER);
        creada.setPadding(0, 0, 0, dp(12));
        raiz.addView(creada);

        estado = new TextView(this);
        estado.setTextColor(Color.parseColor("#9fc3e8"));
        estado.setTextSize(13);
        estado.setPadding(dp(10), dp(8), dp(10), dp(8));
        estado.setMinHeight(dp(44));
        fondo(estado, CTARJETA, 10);
        raiz.addView(estado, Layout(-1, -2, dp(0), dp(10)));

        bFoto = boton("📷  FOTO DE PRUEBA (cámara frontal)", CCIAN);
        bFoto.setOnClickListener(v -> accion("foto"));

        bAudio = boton("⏺  GRABAR AUDIO", CVERDE);
        bAudio.setOnClickListener(v -> accion("audio"));

        bVideo = boton("🎥  GRABAR VIDEO", CVERDE);
        bVideo.setOnClickListener(v -> accion("video"));

        bAdmin = boton("🚨  ANTI-INTRUSO (foto si fallan el patrón)", CAMBAR);
        bAdmin.setOnClickListener(v -> accion("admin"));

        bEscucha = boton("👂  ESCUCHA 24/7 (graba lo que pase)", CAMBAR);
        bEscucha.setOnClickListener(v -> accion("escucha"));

        bCapturas = boton("📂  VER CAPTURAS GUARDADAS", Color.parseColor("#8f9dff"));
        bCapturas.setOnClickListener(v -> accion("capturas"));

        bExportar = boton("📤  EXPORTAR A GALERÍA (copia lo guardado)",
                Color.parseColor("#ffb020"));
        bExportar.setOnClickListener(v -> accion("exportar"));

        Button bDiag = boton("🩺  DIAGNÓSTICO (comprueba todo en este móvil)",
                Color.parseColor("#5fd4ff"));
        bDiag.setOnClickListener(v -> diagnostico());
        // (los botones se añaden dentro de boton(): una sola alta por vista)

        log = new TextView(this);
        log.setTextColor(Color.parseColor("#7f95b2"));
        log.setTextSize(12);
        log.setPadding(dp(10), dp(10), dp(10), dp(10));
        fondo(log, CTARJETA, 10);
        raiz.addView(log, Layout(-1, -2, dp(0), dp(6)));

        refresca();
    }

    // ═══════════════════════ UI helpers ═══════════════════════
    private int dp(int v) { return Math.round(v * getResources().getDisplayMetrics().density); }

    /** -1 = MATCH_PARENT, -2 = WRAP_CONTENT (convención clásica de Android). */
    private LinearLayout.LayoutParams Layout(int w, int h, int mt, int mb) {
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(w, h);
        lp.topMargin = mt; lp.bottomMargin = mb;
        return lp;
    }

    private void fondo(View v, int color, int radio) {
        GradientDrawable g = new GradientDrawable();
        g.setColor(color);
        g.setCornerRadius(dp(radio));
        v.setBackground(g);
    }

    private Button boton(String txt, int color) {
        Button b = new Button(this);
        b.setText(txt);
        b.setTextColor(Color.parseColor("#06131c"));
        b.setTextSize(14);
        b.setTypeface(Typeface.DEFAULT_BOLD);
        b.setAllCaps(false);
        b.setPadding(dp(14), dp(14), dp(14), dp(14));
        fondo(b, color, 14);
        raiz.addView(b, Layout(-1, -2, dp(0), dp(10)));
        return b;
    }

    private void refresca() {
        try {
            log.setText(Guardia.leeLog(this));
            boolean adminActivo = adminActivo();
            boolean armado = prefs().getBoolean("armado", false);
            bAdmin.setText(adminActivo && armado
                    ? "✅  ANTI-INTRUSO ACTIVO — foto si fallan el patrón"
                    : "🚨  ANTI-INTRUSO (activar ahora)");
            boolean escuchaOn = prefs().getBoolean("escucha_on", false);
            bEscucha.setText(escuchaOn
                    ? "⏹  ESCUCHA 24/7 ENCENDIDA — tocar para apagar"
                    : "👂  ESCUCHA 24/7 (graba lo que pase)");
            bAudio.setText(grabandoAudio ? "⏹  PARAR AUDIO" : "⏺  GRABAR AUDIO");
            bVideo.setText(grabandoVideo ? "⏹  PARAR VIDEO" : "🎥  GRABAR VIDEO");
            estado.setText(grabandoAudio ? "🎙 Grabando audio…"
                    : grabandoVideo ? "🎥 Grabando video…"
                    : "Listo. Fotos, audios y videos quedan DENTRO de la app (privado). "        + "Usa EXPORTAR para copiarlos a la galería cuando quieras.");
        } catch (Throwable t) {
            Guardia.log(this, "⚠ refresca: " + Guardia.resumen(t));
        }
    }

    /** Pantalla de emergencia: blanca, legible, con el error — nunca negra. */
    private void interfazEmergencia(Throwable t) {
        try {
            TextView tv = new TextView(this);
            tv.setBackgroundColor(Color.WHITE);
            tv.setTextColor(Color.parseColor("#b00020"));
            tv.setTextSize(15);
            tv.setPadding(dp(16), dp(16), dp(16), dp(16));
            tv.setText("GUARDIÁN: no pude dibujar la pantalla normal.\n\n"
                    + Guardia.resumen(t) + "\n\n"
                    + "Toma una captura de esta pantalla y mándasela a Ania.\n"
                    + "La app sigue instalada: ciérrala y ábrela de nuevo.\n\n"
                    + "── Registro ──\n" + Guardia.leeLog(this));
            setContentView(tv);
            Guardia.log(this, "⚠ interfaz emergente: " + Guardia.resumen(t));
        } catch (Throwable ignored) { }
    }

    /** 🩺 Autodiagnóstico en el propio móvil: todo lo que la app necesita. */
    private void diagnostico() {
        try {
            StringBuilder sb = new StringBuilder();
            sb.append("🩺 DIAGNÓSTICO ").append(Guardia.ahora());
            sb.append("\n· Android ").append(Build.VERSION.RELEASE)
              .append(" (API ").append(Build.VERSION.SDK_INT).append(") · v1.2");
            try {
                prefs().edit().putInt("diag", 1).commit();
                sb.append("\n· preferencias internas: OK");
            } catch (Throwable t) {
                sb.append("\n· preferencias: FALLA — ").append(Guardia.resumen(t));
            }
            sb.append("\n· permiso cámara: ").append(
                    checkSelfPermission(Manifest.permission.CAMERA)
                            == PackageManager.PERMISSION_GRANTED ? "concedido" : "sin conceder");
            sb.append("\n· permiso micrófono: ").append(
                    checkSelfPermission(Manifest.permission.RECORD_AUDIO)
                            == PackageManager.PERMISSION_GRANTED ? "concedido" : "sin conceder");
            try {
                CameraManager cm = (CameraManager) getSystemService(Context.CAMERA_SERVICE);
                int n = cm != null ? cm.getCameraIdList().length : 0;
                sb.append("\n· cámaras visibles: ").append(n)
                  .append(n == 0 ? " — el móvil no expone ninguna" : "");
            } catch (Throwable t) {
                sb.append("\n· cámaras: no pude listarlas — ").append(Guardia.resumen(t));
            }
            sb.append("\n· administrador: ").append(adminActivo() ? "activo" : "inactivo");
            try {
                File d = getExternalFilesDir(null);
                long libre = d != null ? d.getUsableSpace() : -1;
                sb.append("\n· espacio libre: ")
                  .append(libre > 0 ? (libre / 1048576) + " MB" : "desconocido");
            } catch (Throwable t) {
                sb.append("\n· espacio libre: desconocido");
            }
            sb.append("\n· galería: ")
              .append(cuenta(MediaStore.Images.Media.EXTERNAL_CONTENT_URI)).append(" fotos, ")
              .append(cuenta(MediaStore.Audio.Media.EXTERNAL_CONTENT_URI)).append(" audios, ")
              .append(cuenta(MediaStore.Video.Media.EXTERNAL_CONTENT_URI)).append(" videos");
            sb.append("\n· si algo dice FALLA o sin conceder, acepta los permisos al usar cada función.");
            String s = sb.toString();
            Guardia.log(this, s.replace('\n', ' '));
            estado.setText(s);
            if (log != null) log.setText(Guardia.leeLog(this));
        } catch (Throwable t) {
            estado.setText("Diagnóstico falló: " + Guardia.resumen(t));
            Guardia.log(this, "⚠ diag: " + Guardia.resumen(t));
        }
    }

    private android.content.SharedPreferences prefs() {
        return getSharedPreferences("guardia", Context.MODE_PRIVATE);
    }

    private boolean adminActivo() {
        try {
            android.app.admin.DevicePolicyManager dpm = (android.app.admin.DevicePolicyManager)
                    getSystemService(Context.DEVICE_POLICY_SERVICE);
            android.content.ComponentName cn =
                    new android.content.ComponentName(this, GuardiaAdmin.class);
            return dpm != null && dpm.isAdminActive(cn);
        } catch (Throwable t) {
            return false;
        }
    }

    // ═══════════════════════ flujo de acciones ═══════════════════════
    private void accion(String cual) {
        try {
            if (cual.equals("admin") || cual.equals("capturas")) {
                if (cual.equals("admin")) activaAdmin();
                else listaCapturas();
                refresca();
                return;
            }
            // foto / audio / video / escucha: pedir TODOS los permisos de la
            // acción en UNA sola tanda (evita callbacks dobles que arrancaban
            // y paraban la grabación al instante)
            String[] faltan = faltanPermisos(cual);
            if (faltan.length > 0) {
                accionPendiente = cual;
                try { requestPermissions(faltan, COD_PERM); } catch (Throwable ignored) { }
                toast("Acepta los permisos para poder " + nombreAccion(cual) + ".");
                refresca();
                return;
            }
            if (cual.equals("foto")) {
                fotoPrueba();
            } else if (cual.equals("audio")) {
                if (grabandoAudio) paraGrabacion(); else grabaAudio();
            } else if (cual.equals("video")) {
                if (grabandoVideo) paraGrabacion(); else grabaVideo();
            } else if (cual.equals("exportar")) {
                exportaAhora();
            } else if (cual.equals("escucha")) {
                alternaEscucha();
            }
            refresca();
        } catch (Throwable t) {
            Guardia.log(this, "⚠ " + cual + ": " + Guardia.resumen(t));
            toast("No pude: " + Guardia.resumen(t));
            refresca();
        }
    }

    private String nombreAccion(String cual) {
        if (cual.equals("foto")) return "tomar la foto";
        if (cual.equals("audio")) return "grabar audio";
        if (cual.equals("video")) return "grabar video";
        if (cual.equals("exportar")) return "exportar a la galería";
        return "encender la escucha";
    }

    /** Permisos que faltan para una acción (vacío = todo listo). */
    private String[] faltanPermisos(String cual) {
        try {
            java.util.List<String> pedidos = new ArrayList<>();
            if (cual.equals("foto")) {
                pedidos.add(Manifest.permission.CAMERA);
            } else if (cual.equals("audio")) {
                pedidos.add(Manifest.permission.RECORD_AUDIO);
            } else if (cual.equals("video")) {
                pedidos.add(Manifest.permission.CAMERA);
                pedidos.add(Manifest.permission.RECORD_AUDIO);
            } else if (cual.equals("escucha")) {
                pedidos.add(Manifest.permission.RECORD_AUDIO);
                if (Build.VERSION.SDK_INT >= 33)
                    pedidos.add("android.permission.POST_NOTIFICATIONS");
            }
            // en Android 9 o menos, guardar en la galería pide WRITE
            if (!cual.equals("foto") || Build.VERSION.SDK_INT < 29) {
                if (Build.VERSION.SDK_INT <= 28)
                    pedidos.add(Manifest.permission.WRITE_EXTERNAL_STORAGE);
            }
            java.util.List<String> faltan = new ArrayList<>();
            for (String p : pedidos) {
                if (checkSelfPermission(p) != PackageManager.PERMISSION_GRANTED)
                    faltan.add(p);
            }
            return faltan.toArray(new String[0]);
        } catch (Throwable t) {
            return new String[0];
        }
    }

    @Override
    public void onRequestPermissionsResult(int cod, String[] perms, int[] res) {
        super.onRequestPermissionsResult(cod, perms, res);
        if (cod != COD_PERM) return;
        boolean ok = res.length > 0;
        for (int r : res) if (r != PackageManager.PERMISSION_GRANTED) ok = false;
        String cual = accionPendiente;
        accionPendiente = "";
        if (!ok) {
            Guardia.log(this, "⚠ permiso negado — sin él no puedo " + cual);
            toast("Permiso negado. Actívalo en Ajustes → Aplicaciones → Ania Guardián.");
            refresca();
            return;
        }
        if (cual != null && !cual.isEmpty()) accion(cual);
    }

    private void toast(String s) {
        try { Toast.makeText(this, s, Toast.LENGTH_LONG).show(); } catch (Throwable ignored) { }
    }

    // ═══════════════════════ 📷 FOTO DE PRUEBA (camera2, frontal) ═══════════════════════
    private void fotoPrueba() {
        try {
            if (grabandoVideo) { toast("Estoy grabando video — páralo primero."); return; }
            estado.setText("📷 Abriendo la cámara frontal…");
            hiloCam = new HandlerThread("ania-foto");
            hiloCam.start();
            hCam = new Handler(hiloCam.getLooper());
            CameraManager cm = (CameraManager) getSystemService(Context.CAMERA_SERVICE);
            String id = buscaFrontal(cm);
            if (id == null) {
                terminaCam();
                estado.setText("Este móvil no tiene cámara frontal.");
                Guardia.log(this, "foto: no hay cámara frontal");
                return;
            }
            CameraCharacteristics ch = cm.getCameraCharacteristics(id);
            android.util.Size s = eligeTamano(ch);
            if (lector != null) { try { lector.close(); } catch (Throwable ignored) { } }
            lector = ImageReader.newInstance(s.getWidth(), s.getHeight(),
                    android.graphics.ImageFormat.JPEG, 2);
            final String stamp = Guardia.ahora();
            lector.setOnImageAvailableListener(r -> {
                Image img = null;
                try {
                    img = r.acquireLatestImage();
                    if (img == null) return;
                    ByteBuffer buf = img.getPlanes()[0].getBuffer();
                    byte[] datos = new byte[buf.remaining()];
                    buf.get(datos);
                    String res = Guardia.guardaFoto(this, datos);
                    Guardia.log(this, (res.startsWith("ok") ? "📸 " : "⚠ ") + res);
                    estado.setText(res.startsWith("ok")
                            ? "📸 Guardada en la galería (AniaGuardian)" : res);
                    toast(res.startsWith("ok") ? "📸 Foto de prueba guardada ✔" : res);
                } catch (Throwable t) {
                    Guardia.log(this, "⚠ foto: " + Guardia.resumen(t));
                } finally {
                    if (img != null) { try { img.close(); } catch (Throwable ignored) { } }
                    cierraTodo();
                }
            }, hCam);
            cm.openCamera(id, new CameraDevice.StateCallback() {
                @Override public void onOpened(CameraDevice c) {
                    try {
                        camaraFoto = c;
                        preparaSesion();
                    } catch (Throwable t) {
                        Guardia.log(MainActivity.this, "⚠ foto sesion: " + Guardia.resumen(t));
                        cierraTodo();
                    }
                }
                @Override public void onDisconnected(CameraDevice c) { cierraTodo(); }
                @Override public void onError(CameraDevice c, int e) { cierraTodo(); }
            }, hCam);
            // vigía: si en 15 s no llegó la foto, se cierra la cámara limpio
            hCam.postDelayed(() -> {
                if (camaraFoto != null) {
                    Guardia.log(this, "foto: sin respuesta de la cámara (15 s) — cancelo");
                    cierraTodo();
                }
            }, 15000);
        } catch (CameraAccessException e) {
            estado.setText("Cámara ocupada por otra app. Ciérrala y prueba otra vez.");
            Guardia.log(this, "⚠ foto: cámara ocupada");
            cierraTodo();
        } catch (SecurityException e) {
            estado.setText("Falta el permiso de cámara: actívalo en Ajustes.");
            cierraTodo();
        } catch (Throwable t) {
            estado.setText("No pude abrir la cámara: " + Guardia.resumen(t));
            Guardia.log(this, "⚠ foto: " + Guardia.resumen(t));
            cierraTodo();
        }
    }

    private String buscaFrontal(CameraManager cm) {
        try {
            for (String id : cm.getCameraIdList()) {
                Integer f = cm.getCameraCharacteristics(id)
                        .get(CameraCharacteristics.LENS_FACING);
                if (f != null && f == CameraCharacteristics.LENS_FACING_FRONT) return id;
            }
            String[] todos = cm.getCameraIdList();
            return todos.length > 0 ? todos[0] : null;
        } catch (Throwable t) {
            return null;
        }
    }

    private android.util.Size eligeTamano(CameraCharacteristics ch) {
        try {
            android.util.Size[] lista = ch.get(
                    CameraCharacteristics.SCALER_STREAM_CONFIGURATION_MAP)
                    .getOutputSizes(android.graphics.ImageFormat.JPEG);
            android.util.Size mejor = null;
            for (android.util.Size s : lista) {
                if (s.getWidth() <= 1600 && s.getHeight() <= 1200
                        && (mejor == null || s.getWidth() > mejor.getWidth())) mejor = s;
            }
            return mejor != null ? mejor : lista[0];
        } catch (Throwable t) {
            return new android.util.Size(1280, 960);
        }
    }

    private void preparaSesion() throws Exception {
        ImageReader lr = lector;
        CameraDevice cam = camaraFoto;
        if (lr == null || cam == null) return;
        cam.createCaptureSession(java.util.Collections.singletonList(lr.getSurface()),
                new CameraCaptureSession.StateCallback() {
                    @Override public void onConfigured(CameraCaptureSession s) {
                        try {
                            CaptureRequest.Builder cr =
                                    s.getDevice().createCaptureRequest(CameraDevice.TEMPLATE_STILL_CAPTURE);
                            cr.addTarget(lr.getSurface());
                            cr.set(CaptureRequest.JPEG_ORIENTATION, 270);
                            s.capture(cr.build(), null, hCam);
                        } catch (Throwable t) {
                            Guardia.log(MainActivity.this, "⚠ foto captura: " + Guardia.resumen(t));
                            cierraTodo();
                        }
                    }
                    @Override public void onConfigureFailed(CameraCaptureSession s) {
                        Guardia.log(MainActivity.this, "⚠ foto: la cámara no quiso configurarse");
                        cierraTodo();
                    }
                }, hCam);
    }

    private void cierraTodo() {
        try {
            if (camaraFoto != null) { camaraFoto.close(); camaraFoto = null; }
            if (lector != null) { lector.close(); lector = null; }
            if (hiloCam != null) { hiloCam.quitSafely(); hiloCam = null; }
        } catch (Throwable ignored) { }
    }

    private void terminaCam() { cierraTodo(); }

    @Override
    protected void onResume() {
        super.onResume();
        refresca();
    }

    @Override
    protected void onDestroy() {
        super.onDestroy();
        cierraTodo();
        if (grabandoAudio || grabandoVideo) paraGrabacion();
    }

    // ═══════════════════════ ⏺ AUDIO ═══════════════════════
    private void grabaAudio() {
        try {
            Guardia.volumenMaximo(this);
            grabador = new MediaRecorder();
            tmpActual = Guardia.temporal(this, "m4a");
            grabador.setAudioSource(MediaRecorder.AudioSource.MIC);
            grabador.setOutputFormat(MediaRecorder.OutputFormat.MPEG_4);
            grabador.setAudioEncoder(MediaRecorder.AudioEncoder.AAC);
            grabador.setAudioEncodingBitRate(128000);
            grabador.setAudioSamplingRate(44100);
            grabador.setMaxDuration(30 * 60 * 1000);
            grabador.setOutputFile(tmpActual.getAbsolutePath());
            try { grabador.prepare(); } catch (Throwable pe) {
                // reintentar con ajustes mínimos (móviles raros)
                grabador.release();
                grabador = new MediaRecorder();
                grabador.setAudioSource(MediaRecorder.AudioSource.MIC);
                grabador.setOutputFormat(MediaRecorder.OutputFormat.MPEG_4);
                grabador.setAudioEncoder(MediaRecorder.AudioEncoder.AAC);
                grabador.setOutputFile(tmpActual.getAbsolutePath());
                grabador.prepare();
            }
            grabador.start();
            grabandoAudio = true;
            Guardia.log(this, "🎙 grabando audio…");
            estado.setText("🎙 Grabando audio… toca PARAR cuando quieras.");
        } catch (Throwable t) {
            sueltaGrabador();
            String msg = "No pude grabar: " + Guardia.resumen(t)
                    + (t instanceof SecurityException ? " — acepta el permiso de micrófono." : "");
            estado.setText(msg);
            Guardia.log(this, "⚠ audio: " + Guardia.resumen(t));
        }
    }

    private void paraGrabacion() {
        boolean eraAudio = grabandoAudio;
        boolean eraVideo = grabandoVideo;
        grabandoAudio = false;
        grabandoVideo = false;
        String tipo = tipoActual;
        try {
            if (grabador != null) {
                try { grabador.stop(); } catch (Throwable t) {
                    Guardia.log(this, "· grabación demasiado corta, se descarta");
                    if (tmpActual != null) tmpActual.delete();
                    sueltaGrabador();
                    estado.setText("La grabación fue demasiado corta para guardarse.");
                    refresca();
                    return;
                }
            }
        } catch (Throwable t) {
            Guardia.log(this, "⚠ parar: " + Guardia.resumen(t));
        }
        sueltaGrabador();
        sueltaCamaraVideo();
        if (tmpActual != null && eraAudio) {
            String res = Guardia.guardaMedio(this, tmpActual, "audio");
            Guardia.log(this, (res.startsWith("ok") ? "🎙 " : "⚠ ") + res);
            estado.setText(res.startsWith("ok") ? "🎙 Audio guardado DENTRO de la app (carpeta privada)" : res);
        } else if (tmpActual != null && eraVideo) {
            String res = Guardia.guardaMedio(this, tmpActual, tipo.isEmpty() ? "video" : tipo);
            Guardia.log(this, (res.startsWith("ok") ? "🎥 " : "⚠ ") + res);
            estado.setText(res.startsWith("ok") ? "🎥 Video guardado DENTRO de la app (carpeta privada)" : res);
        }
        tmpActual = null;
        tipoActual = "";
        refresca();
    }

    private void sueltaGrabador() {
        try { if (grabador != null) { grabador.release(); grabador = null; } }
        catch (Throwable ignored) { }
    }

    private void sueltaCamaraVideo() {
        try { if (camaraVideo != null) { camaraVideo.unlock(); camaraVideo.release(); camaraVideo = null; } }
        catch (Throwable ignored) { }
    }

    // ═══════════════════════ 🎥 VIDEO (Cámara1 + MediaRecorder) ═══════════════════════
    private void grabaVideo() {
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

    private android.util.Size eligeVideo(Camera.Parameters p) {
        try {
            List<Camera.Size> lista = p.getSupportedVideoSizes();
            if (lista == null || lista.isEmpty()) return new android.util.Size(640, 480);
            Camera.Size mejor = null;
            for (Camera.Size s : lista) {
                if (s.width <= 1280 && s.height <= 720
                        && (mejor == null || s.width > mejor.width)) mejor = s;
            }
            if (mejor == null) mejor = lista.get(0);
            return new android.util.Size(mejor.width, mejor.height);
        } catch (Throwable t) {
            return new android.util.Size(640, 480);
        }
    }

    // ═══════════════════════ 🚨 ANTI-INTRUSO ═══════════════════════
    private void activaAdmin() {
        try {
            if (!adminActivo()) {
                Intent i = new Intent(android.app.admin.DevicePolicyManager
                        .ACTION_ADD_DEVICE_ADMIN);
                i.putExtra(android.app.admin.DevicePolicyManager.EXTRA_DEVICE_ADMIN,
                        new android.content.ComponentName(this, GuardiaAdmin.class));
                i.putExtra(android.app.admin.DevicePolicyManager.EXTRA_ADD_EXPLANATION,
                        "Ania Guardián necesita ser administrador para detectar cuando alguien introduce mal el patrón y tomarle una foto al intruso.");
                try { startActivity(i); } catch (Throwable t) {
                    toast("No pude abrir los ajustes de administrador.");
                }
                Guardia.log(this, "🚨 pidiendo permiso de administrador…");
                return;
            }
            boolean armado = !prefs().getBoolean("armado", false);
            prefs().edit().putBoolean("armado", armado).apply();
            Guardia.log(this, armado
                    ? "🚨 anti-intruso ARMADO — foto al fallar el patrón"
                    : "anti-intruso desarmado");
            toast(armado ? "Anti-intruso armado ✔" : "Anti-intruso desarmado");
        } catch (Throwable t) {
            Guardia.log(this, "⚠ admin: " + Guardia.resumen(t));
            toast("No pude: " + Guardia.resumen(t));
        }
    }

    // ═══════════════════════ 👂 ESCUCHA 24/7 ═══════════════════════
    private void alternaEscucha() {
        try {
            boolean on = prefs().getBoolean("escucha_on", false);
            Intent i = new Intent(this, EscuchaService.class);
            if (on) {
                try { stopService(i); } catch (Throwable ignored) { }
                prefs().edit().putBoolean("escucha_on", false).apply();
                Guardia.log(this, "👂 escucha 24/7 apagada");
                toast("Escucha apagada");
            } else {
                try {
                    if (Build.VERSION.SDK_INT >= 26) startForegroundService(i);
                    else startService(i);
                    prefs().edit().putBoolean("escucha_on", true).apply();
                    Guardia.log(this, "👂 escucha 24/7 ENCENDIDA — guarda segmentos de 5 min");
                    toast("Escucha encendida ✔");
                } catch (Throwable t) {
                    Guardia.log(this, "⚠ escucha: " + Guardia.resumen(t));
                    toast("No pude encender la escucha: " + Guardia.resumen(t));
                }
            }
        } catch (Throwable t) {
            Guardia.log(this, "⚠ escucha: " + Guardia.resumen(t));
            toast("No pude: " + Guardia.resumen(t));
        }
    }

    // ═══════════════════════ 📂 CAPTURAS ═══════════════════════
    private void listaCapturas() {
        try {
            String lista = Guardia.listaMedios(this);
            if (lista.equals("vacío")) {
                toast("Aún no hay capturas — todo se guarda DENTRO de la app.");
                return;
            }
            String resumen = lista.split("\\n")[0];
            String detalle = lista.substring(lista.indexOf('\n') + 1);
            Guardia.log(this, "📂 dentro de la app: " + resumen);
            new android.app.AlertDialog.Builder(this)
                    .setTitle("📂 Capturas privadas")
                    .setMessage("DENTRO de la app (" + resumen + ")\n\n" + detalle +
                            "\n🔒 = privado · 📤 = ya exportado a galería\n\n"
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
    }

    private int cuenta(Uri tabla) {
        try {
            android.database.Cursor c = getContentResolver().query(
                    tabla, null, null, null, null);
            int n = c != null ? c.getCount() : 0;
            if (c != null) c.close();
            return n;
        } catch (Throwable t) {
            return 0;
        }
    }
}
