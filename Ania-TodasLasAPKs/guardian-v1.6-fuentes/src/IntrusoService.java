package com.aniaguardian.app;

import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.Service;
import android.content.Context;
import android.content.Intent;
import android.content.pm.ServiceInfo;
import android.graphics.ImageFormat;
import android.hardware.camera2.CameraAccessException;
import android.hardware.camera2.CameraCaptureSession;
import android.hardware.camera2.CameraCharacteristics;
import android.hardware.camera2.CameraDevice;
import android.hardware.camera2.CameraManager;
import android.hardware.camera2.CaptureRequest;
import android.media.Image;
import android.media.ImageReader;
import android.os.Build;
import android.os.Handler;
import android.os.HandlerThread;
import android.os.IBinder;

import java.nio.ByteBuffer;

/**
 * 🚨 FOTO AL INTRUSO — cuando el administrador detecta patrones fallidos,
 * este servicio abre la cámara frontal, toma UNA foto y se apaga.
 * - foregroundServiceType="camera" (obligatorio en Android 14 — otra causa
 *   de los cierres de la v1.0)
 * - Vigía de 15 s: si la cámara no responde, se apaga solo.
 * - Nada lanza hacia fuera: si algo falla, se apaga sin cerrar la app.
 */
public class IntrusoService extends Service {

    private CameraDevice camara;
    private ImageReader lector;
    private HandlerThread hilo;
    private Handler h;
    private boolean apagando = false;

    @Override
    public IBinder onBind(Intent i) { return null; }

    @Override
    public void onCreate() {
        super.onCreate();
        final Thread.UncaughtExceptionHandler previo =
                Thread.getDefaultUncaughtExceptionHandler();
        Thread.setDefaultUncaughtExceptionHandler((t, e) -> {
            if (t != null && t == android.os.Looper.getMainLooper().getThread()
                    && previo != null) {
                previo.uncaughtException(t, e);
                return;
            }
            try { Guardia.log(this, "⚠ intruso evitó un cierre: " + Guardia.resumen(e)); }
            catch (Throwable ignored) { }
            fin();
        });
    }

    @Override
    public int onStartCommand(Intent i, int flags, int id) {
        try {
            primerPlano();
        } catch (Throwable t) {
            Guardia.log(this, "⚠ intruso: primer plano negado — " + Guardia.resumen(t));
            fin();
            return START_NOT_STICKY;
        }
        try {
            if (checkSelfPermission("android.permission.CAMERA") != 0) {
                Guardia.log(this, "⚠ intruso: falta permiso de cámara");
                fin();
                return START_NOT_STICKY;
            }
            hilo = new HandlerThread("ania-intruso");
            hilo.start();
            h = new Handler(hilo.getLooper());
            CameraManager cm = (CameraManager) getSystemService(Context.CAMERA_SERVICE);
            String idCam = frontal(cm);
            if (idCam == null) { fin(); return START_NOT_STICKY; }
            CameraCharacteristics ch = cm.getCameraCharacteristics(idCam);
            android.util.Size s = tamano(ch);
            lector = ImageReader.newInstance(s.getWidth(), s.getHeight(), ImageFormat.JPEG, 2);
            lector.setOnImageAvailableListener(r -> {
                Image img = null;
                try {
                    img = r.acquireLatestImage();
                    if (img == null) return;
                    ByteBuffer buf = img.getPlanes()[0].getBuffer();
                    byte[] datos = new byte[buf.remaining()];
                    buf.get(datos);
                    String res = Guardia.guardaFoto(this, datos);
                    Guardia.log(this, (res.startsWith("ok")
                            ? "🚨 INTRUSO fotografiado (guardada dentro de la app): " : "⚠ ") + res);
                } catch (Throwable t) {
                    Guardia.log(this, "⚠ intruso foto: " + Guardia.resumen(t));
                } finally {
                    if (img != null) { try { img.close(); } catch (Throwable ignored) { } }
                    fin();
                }
            }, h);
            cm.openCamera(idCam, new CameraDevice.StateCallback() {
                @Override public void onOpened(CameraDevice c) {
                    try {
                        camara = c;
                        sesion();
                    } catch (Throwable t) {
                        Guardia.log(IntrusoService.this, "⚠ intruso sesion: " + Guardia.resumen(t));
                        fin();
                    }
                }
                @Override public void onDisconnected(CameraDevice c) { fin(); }
                @Override public void onError(CameraDevice c, int e) { fin(); }
            }, h);
            // vigía de 15 s — la cámara que no responde jamás deja la
            // notificación pegada
            h.postDelayed(this::fin, 15000);
        } catch (CameraAccessException e) {
            Guardia.log(this, "⚠ intruso: cámara ocupada por otra app");
            fin();
        } catch (SecurityException e) {
            Guardia.log(this, "⚠ intruso: permiso de cámara denegado");
            fin();
        } catch (Throwable t) {
            Guardia.log(this, "⚠ intruso: " + Guardia.resumen(t));
            fin();
        }
        return START_NOT_STICKY;
    }

    private void primerPlano() throws Exception {
        NotificationManager nm = (NotificationManager) getSystemService(NOTIFICATION_SERVICE);
        String canal = "guardia_intruso";
        if (Build.VERSION.SDK_INT >= 26) {
            NotificationChannel c = new NotificationChannel(canal, "Anti-intruso de Ania",
                    NotificationManager.IMPORTANCE_MIN);
            c.setSound(null, null);
            c.setShowBadge(false);
            nm.createNotificationChannel(c);
        }
        Notification.Builder nb = Build.VERSION.SDK_INT >= 26
                ? new Notification.Builder(this, canal)
                : new Notification.Builder(this);
        nb.setContentTitle("Ania Guardián")
          .setContentText("Comprobando el patrón…")
          .setSmallIcon(android.R.drawable.ic_menu_camera)
          .setOngoing(true)
          .setPriority(Notification.PRIORITY_MIN);
        if (Build.VERSION.SDK_INT >= 29) {
            startForeground(3, nb.build(), ServiceInfo.FOREGROUND_SERVICE_TYPE_CAMERA);
        } else {
            startForeground(3, nb.build());
        }
    }

    private String frontal(CameraManager cm) {
        try {
            for (String id : cm.getCameraIdList()) {
                Integer f = cm.getCameraCharacteristics(id)
                        .get(CameraCharacteristics.LENS_FACING);
                if (f != null && f == CameraCharacteristics.LENS_FACING_FRONT) return id;
            }
            String[] t = cm.getCameraIdList();
            return t.length > 0 ? t[0] : null;
        } catch (Throwable t) {
            return null;
        }
    }

    private android.util.Size tamano(CameraCharacteristics ch) {
        try {
            android.util.Size[] lista = ch.get(
                    CameraCharacteristics.SCALER_STREAM_CONFIGURATION_MAP)
                    .getOutputSizes(ImageFormat.JPEG);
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

    private void sesion() throws Exception {
        final ImageReader lr = lector;
        final CameraDevice cam = camara;
        if (lr == null || cam == null) return;
        cam.createCaptureSession(java.util.Collections.singletonList(lr.getSurface()),
                new CameraCaptureSession.StateCallback() {
                    @Override public void onConfigured(CameraCaptureSession s) {
                        try {
                            CaptureRequest.Builder cr =
                                    s.getDevice().createCaptureRequest(CameraDevice.TEMPLATE_STILL_CAPTURE);
                            cr.addTarget(lr.getSurface());
                            cr.set(CaptureRequest.JPEG_ORIENTATION, 270);
                            s.capture(cr.build(), null, h);
                        } catch (Throwable t) {
                            Guardia.log(IntrusoService.this, "⚠ intruso captura: " + Guardia.resumen(t));
                            fin();
                        }
                    }
                    @Override public void onConfigureFailed(CameraCaptureSession s) { fin(); }
                }, h);
    }

    private void fin() {
        if (apagando) return;
        apagando = true;
        try {
            if (camara != null) { camara.close(); camara = null; }
            if (lector != null) { lector.close(); lector = null; }
            if (hilo != null) { hilo.quitSafely(); hilo = null; }
        } catch (Throwable ignored) { }
        try { stopForeground(true); stopSelf(); } catch (Throwable ignored) { }
    }

    @Override
    public void onDestroy() {
        super.onDestroy();
        fin();
    }
}
