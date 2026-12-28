package com.aniaguardian.app;

import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.Service;
import android.content.Context;
import android.content.Intent;
import android.media.MediaRecorder;
import android.os.Build;
import android.os.Handler;
import android.os.IBinder;
import android.widget.Toast;

import java.io.File;

/**
 * 👂 ESCUCHA 24/7 — servicio en primer plano con TIPO microphone
 * (obligatorio desde Android 14: sin foregroundServiceType la app se cierra,
 * esa fue una de las causas de los cierres de la v1.0).
 * Graba en segmentos de 5 minutos y guarda cada uno DENTRO de la app
 * (carpeta privada Guardian/audios; a la galería solo sale si tú exportas).
 * TODO va en try/catch: si algo falla, el servicio se apaga solo sin cerrar la app.
 */
public class EscuchaService extends Service {

    private MediaRecorder grabador;
    private File tmpActual;
    private Handler h;
    private boolean grabando = false;
    private int segmentos = 0;

    @Override
    public IBinder onBind(Intent i) { return null; }

    @Override
    public void onCreate() {
        super.onCreate();
        h = new Handler();
        // escudo anti-cierre también para el hilo del servicio:
        // en fondo se apaga limpio; en el hilo de la interfaz se lo
        // devuelve al sistema (nunca dejar el proceso congelado)
        final Thread.UncaughtExceptionHandler previo =
                Thread.getDefaultUncaughtExceptionHandler();
        Thread.setDefaultUncaughtExceptionHandler((t, e) -> {
            if (t != null && t == android.os.Looper.getMainLooper().getThread()
                    && previo != null) {
                previo.uncaughtException(t, e);
                return;
            }
            try {
                Guardia.log(this, "⚠ escucha evitó un cierre: " + Guardia.resumen(e));
                apagate();
            } catch (Throwable ignored) { }
        });
    }

    @Override
    public int onStartCommand(Intent i, int flags, int idArranque) {
        try {
            arrancaPrimerPlano();
        } catch (Throwable t) {
            // Android 14 puede negar el primer plano si venimos de segundo plano:
            // nos apagamos sin romper nada.
            Guardia.log(this, "⚠ escucha: primer plano negado — " + Guardia.resumen(t));
            apagate();
            return START_NOT_STICKY;
        }
        try {
            empiezaSegmento();
        } catch (Throwable t) {
            Guardia.log(this, "⚠ escucha no pudo grabar: " + Guardia.resumen(t));
            apagate();
            return START_NOT_STICKY;
        }
        return START_NOT_STICKY;
    }

    private void arrancaPrimerPlano() throws Exception {
        NotificationManager nm = (NotificationManager) getSystemService(NOTIFICATION_SERVICE);
        String canal = "guardia_escucha";
        if (Build.VERSION.SDK_INT >= 26) {
            NotificationChannel c = new NotificationChannel(canal, "Escucha de Ania",
                    NotificationManager.IMPORTANCE_MIN); // sin icono ni sonido en la barra
            c.setSound(null, null);
            c.setShowBadge(false);
            nm.createNotificationChannel(c);
        }
        Notification.Builder nb = Build.VERSION.SDK_INT >= 26
                ? new Notification.Builder(this, canal)
                : new Notification.Builder(this);
        nb.setContentTitle("Ania Guardián")
          .setContentText("Escucha activada — guardo lo que se dice (seg. 5 min)")
          .setSmallIcon(android.R.drawable.ic_btn_speak_now)
          .setOngoing(true)
          .setPriority(Notification.PRIORITY_MIN);
        if (Build.VERSION.SDK_INT >= 29) {
            startForeground(2, nb.build(),
                    android.content.pm.ServiceInfo.FOREGROUND_SERVICE_TYPE_MICROPHONE);
        } else {
            startForeground(2, nb.build());
        }
    }

    private void empiezaSegmento() throws Exception {
        suelta();
        tmpActual = Guardia.temporal(this, "m4a");
        grabador = new MediaRecorder();
        grabador.setAudioSource(MediaRecorder.AudioSource.MIC);
        grabador.setOutputFormat(MediaRecorder.OutputFormat.MPEG_4);
        grabador.setAudioEncoder(MediaRecorder.AudioEncoder.AAC);
        grabador.setAudioEncodingBitRate(96000);
        grabador.setAudioSamplingRate(44100);
        grabador.setMaxDuration(5 * 60 * 1000);
        grabador.setOutputFile(tmpActual.getAbsolutePath());
        grabador.setOnInfoListener((mr, what, extra) -> {
            if (what == MediaRecorder.MEDIA_RECORDER_INFO_MAX_DURATION_REACHED) {
                h.post(this::rotaSegmento);
            }
        });
        grabador.prepare();
        grabador.start();
        grabando = true;
        Guardia.log(this, "👂 escuchando (segmento " + (segmentos + 1) + ")…");
    }

    private void rotaSegmento() {
        try {
            if (grabador == null) return;
            try { grabador.stop(); } catch (Throwable t) {
                // demasiado corto: descartar
                if (tmpActual != null) tmpActual.delete();
                suelta();
                empiezaSegmentoSilencioso();
                return;
            }
            suelta();
            if (tmpActual != null) {
                String res = Guardia.guardaMedio(this, tmpActual, "audio");
                Guardia.log(this, (res.startsWith("ok") ? "🎙 segmento " + (segmentos + 1) + ": "
                        : "⚠ ") + res);
                if (res.startsWith("ok")) segmentos++;
            }
        } catch (Throwable t) {
            Guardia.log(this, "⚠ rotación de escucha: " + Guardia.resumen(t));
        }
        empiezaSegmentoSilencioso();
    }

    private void empiezaSegmentoSilencioso() {
        try {
            empiezaSegmento();
        } catch (Throwable t) {
            Guardia.log(this, "⚠ la escucha se apagó sola: " + Guardia.resumen(t));
            apagate();
        }
    }

    private void suelta() {
        try { if (grabador != null) { grabador.release(); grabador = null; } }
        catch (Throwable ignored) { }
        grabando = false;
    }

    private void apagate() {
        try {
            if (grabando && grabador != null) {
                try { grabador.stop(); } catch (Throwable ignored) { }
                suelta();
                if (tmpActual != null && tmpActual.length() > 4096) {
                    String res = Guardia.guardaMedio(this, tmpActual, "audio");
                    Guardia.log(this, "🎙 último segmento: " + res);
                }
            }
            suelta();
            stopForeground(true);
            stopSelf();
            getSharedPreferences("guardia", Context.MODE_PRIVATE)
                    .edit().putBoolean("escucha_on", false).apply();
        } catch (Throwable ignored) { }
    }

    @Override
    public void onDestroy() {
        super.onDestroy();
        try {
            if (grabando && grabador != null) {
                try { grabador.stop(); } catch (Throwable ignored) { }
                suelta();
                if (tmpActual != null && tmpActual.length() > 4096) {
                    Guardia.guardaMedio(this, tmpActual, "audio");
                }
            }
            suelta();
            getSharedPreferences("guardia", Context.MODE_PRIVATE)
                    .edit().putBoolean("escucha_on", false).apply();
        } catch (Throwable ignored) { }
    }
}
