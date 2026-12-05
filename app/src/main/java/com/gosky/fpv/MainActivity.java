package com.gosky.fpv;

import android.app.Activity;
import android.os.Bundle;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.util.Log;
import com.chaquo.python.Python;
import com.chaquo.python.android.AndroidPlatform;

public class MainActivity extends Activity {
    private WebView webView;
    private static final String TAG = "GoSkyFPV";

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        webView = new WebView(this);
        webView.getSettings().setJavaScriptEnabled(true);
        webView.setWebViewClient(new WebViewClient());
        setContentView(webView);

        try {
            if (!Python.isStarted()) {
                Python.start(new AndroidPlatform(this));
            }
            Thread pythonThread = new Thread(() -> {
                try {
                    Python.getInstance().getModule("main");
                } catch (Exception e) {
                    Log.e(TAG, "Erro no Python: ", e);
                    runOnUiThread(() -> webView.loadData("<h1>Erro no Python</h1><p>" + e.getMessage() + "</p>", "text/html", "UTF-8"));
                }
            });
            pythonThread.start();
        } catch (Exception e) {
            Log.e(TAG, "Erro ao iniciar Python: ", e);
        }

        // Aumentado para 5 segundos para dar tempo ao Android 16
        webView.postDelayed(() -> webView.loadUrl("http://127.0.0.1:8080"), 5000);
    }
}
