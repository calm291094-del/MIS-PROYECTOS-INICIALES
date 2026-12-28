package com.aniaguardian.app;

import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;

/**
 * Tras reiniciar el móvil, repone la escucha 24/7 si estaba encendida.
 * En Android 14 el sistema puede negar el micrófono en segundo plano tras
 * el arranque: si lo niega, se apaga limpio (sin cerrar nada).
 */
public class ArranqueReceiver extends BroadcastReceiver {

    @Override
    public void onReceive(Context ctx, Intent i) {
        try {
            if (!"android.intent.action.BOOT_COMPLETED".equals(i.getAction())) return;
            android.content.SharedPreferences p =
                    ctx.getSharedPreferences("guardia", Context.MODE_PRIVATE);
            if (p.getBoolean("escucha_on", false)) {
                Intent s = new Intent(ctx, EscuchaService.class);
                try {
                    if (android.os.Build.VERSION.SDK_INT >= 26)
                        ctx.startForegroundService(s);
                    else ctx.startService(s);
                    Guardia.log(ctx, "👂 escucha repuesta tras reiniciar");
                } catch (Throwable t) {
                    Guardia.log(ctx, "⚠ al reiniciar: " + Guardia.resumen(t));
                }
            }
        } catch (Throwable ignored) { }
    }
}
