
package com.gosky.fpv;

import android.app.Activity;
import android.os.Bundle;
import android.webkit.WebView;
import android.webkit.WebViewClient;

import com.chaquo.python.Python;
import com.chaquo.python.android.AndroidPlatform;

public class MainActivity extends Activity {

    private WebView webView;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);

        webView = new WebView(this);
        webView.getSettings().setJavaScriptEnabled(true);
        webView.setWebViewClient(new WebViewClient());
        setContentView(webView);

        if (!Python.isStarted()) {
            Python.start(new AndroidPlatform(this));
        }

        Thread pythonThread = new Thread(() -> {
            Python.getInstance().getModule("main");
        });

        pythonThread.start();

        webView.postDelayed(() ->
            webView.loadUrl("http://127.0.0.1:8080"),
            3000
        );
    }
}
