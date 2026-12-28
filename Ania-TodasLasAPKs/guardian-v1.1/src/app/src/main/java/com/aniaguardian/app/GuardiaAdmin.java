package com.aniaguardian.app;

import android.app.admin.DeviceAdminReceiver;
import android.content.Context;
import android.content.Intent;

/**
 * 🛡 Administrador del dispositivo — cuenta los patrones fallidos y,
 * si el anti-intruso está armado, dispara la foto al intruso.
 * Todo protegido: si Android 14 niega el arranque en segundo plano,
 * se registra y se sigue sin cerrar nada.
 */
public class GuardiaAdmin extends DeviceAdminReceiver {

    @Override
    public void onPasswordFailed(Context ctx, Intent intent) {
        try {
            android.content.SharedPreferences p =
                    ctx.getSharedPreferences("guardia", Context.MODE_PRIVATE);
            int fallos = p.getInt("fallos", 0) + 1;
            p.edit().putInt("fallos", fallos).apply();
            Guardia.log(ctx, "🚨 patrón fallido #" + fallos);
            if (p.getBoolean("armado", false)) {
                Intent i = new Intent(ctx, IntrusoService.class);
                try {
                    if (android.os.Build.VERSION.SDK_INT >= 26)
                        ctx.startForegroundService(i);
                    else ctx.startService(i);
                    Guardia.log(ctx, "📸 tomando foto al intruso…");
                } catch (Throwable t) {
                    // Android 14 restringe servicios con cámara desde el fondo;
                    // si lo niega, lo dejamos registrado (no se puede más).
                    Guardia.log(ctx, "⚠ el sistema frenó la foto: " + Guardia.resumen(t));
                }
            }
        } catch (Throwable t) {
            Guardia.log(ctx, "⚠ admin: " + Guardia.resumen(t));
        }
    }

    @Override
    public void onEnabled(Context ctx, Intent intent) {
        Guardia.log(ctx, "✅ administrador activado");
        ctx.getSharedPreferences("guardia", Context.MODE_PRIVATE)
                .edit().putBoolean("armado", true).apply();
    }

    @Override
    public void onDisabled(Context ctx, Intent intent) {
        Guardia.log(ctx, "administrador desactivado");
        ctx.getSharedPreferences("guardia", Context.MODE_PRIVATE)
                .edit().putBoolean("armado", false).apply();
    }
}
