package com.ania.transcriptor;

import android.annotation.SuppressLint;
import android.app.Activity;
import android.content.pm.PackageManager;
import android.os.Bundle;
import android.view.KeyEvent;
import android.view.View;
import android.view.WindowManager;
import android.webkit.JavascriptInterface;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.FrameLayout;
import android.widget.Toast;

/**
 * ANIA TRANSCRIPTOR v1.0 — dictado de voz a texto 100% OFFLINE para
 * trabajos, tareas e informes, con exportación a Word y PDF.
 * El reactor de runas arranca igual que en Ania (v7.5, mismo código).
 */
public class MainActivity extends Activity {

    static WebView wv;
    static MainActivity yo;

    @SuppressLint("SetJavaScriptEnabled")
    @Override
    protected void onCreate(Bundle b) {
        super.onCreate(b);
        yo = this;
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);

        wv = new WebView(this);
        WebSettings s = wv.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setAllowFileAccess(true);
        s.setAllowContentAccess(true);
        s.setAllowFileAccessFromFileURLs(true);
        s.setAllowUniversalAccessFromFileURLs(true);
        s.setUseWideViewPort(false);
        s.setLoadWithOverviewMode(false);
        s.setTextZoom(100);
        wv.setWebViewClient(new WebViewClient());
        wv.addJavascriptInterface(new Puente(this), "AniaTrans");
        wv.loadUrl("file:///android_asset/www/index.html");

        FrameLayout raiz = new FrameLayout(this);
        raiz.addView(wv, new FrameLayout.LayoutParams(
                FrameLayout.LayoutParams.MATCH_PARENT, FrameLayout.LayoutParams.MATCH_PARENT));
        setContentView(raiz);
    }

    /** El puente pide el permiso del micrófono en nombre de la página. */
    public static void pedirMicrofono() {
        if (yo == null) return;
        if (yo.checkSelfPermission("android.permission.RECORD_AUDIO")
                == PackageManager.PERMISSION_GRANTED) {
            microfonoListo();
            return;
        }
        yo.requestPermissions(new String[]{"android.permission.RECORD_AUDIO"}, 7);
    }

    @Override
    public void onRequestPermissionsResult(int cod, String[] per, int[] res) {
        if (cod == 7) {
            if (res.length > 0 && res[0] == PackageManager.PERMISSION_GRANTED) microfonoListo();
            else runOnUiThread(() -> Toast.makeText(this,
                    "Sin el micrófono no puedo escucharte: concédelo en Ajustes › Ania Transcriptor.",
                    Toast.LENGTH_LONG).show());
        }
    }

    static void microfonoListo() {
        if (wv != null) wv.post(() -> wv.evaluateJavascript(
                "if(window.__microListo) window.__microListo();", null));
    }

    @Override
    public boolean onKeyDown(int keyCode, KeyEvent event) {
        if (keyCode == KeyEvent.KEYCODE_BACK) { finish(); return true; }
        return super.onKeyDown(keyCode, event);
    }

    @Override
    protected void onDestroy() {
        try { Puente.pararTodo(); } catch (Throwable t) { }
        try { if (wv != null) wv.destroy(); } catch (Throwable t) { }
        yo = null;
        super.onDestroy();
    }
}
