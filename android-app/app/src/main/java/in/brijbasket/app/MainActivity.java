package in.brijbasket.app;

import android.Manifest;
import android.app.AlertDialog;
import android.app.DownloadManager;
import android.content.Context;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.net.ConnectivityManager;
import android.net.NetworkInfo;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.Environment;
import android.view.View;
import android.webkit.CookieManager;
import android.webkit.URLUtil;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.Toast;

import androidx.appcompat.app.AppCompatActivity;
import androidx.swiperefreshlayout.widget.SwipeRefreshLayout;


public class MainActivity extends AppCompatActivity {

    private final String websiteURL = "https://brijbasket.in/";

    private WebView webview;
    private SwipeRefreshLayout swipeRefresh;

    // prevent duplicate FCM sync
    private String lastSyncedUser = null;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_main);

        if (!CheckNetwork.isInternetAvailable(this)) {
            new AlertDialog.Builder(this)
                    .setTitle("No internet connection")
                    .setMessage("Please check your mobile data or Wi-Fi network.")
                    .setPositiveButton("OK", (d, w) -> finish())
                    .show();
            return;
        }

        webview = findViewById(R.id.webView);
        swipeRefresh = findViewById(R.id.swipeContainer);

        setupWebView();
        setupDownloads();

        webview.setLayerType(View.LAYER_TYPE_HARDWARE, null);
        webview.loadUrl(websiteURL);



    }

    // =========================================================
    // WEBVIEW SETUP (LOGIN + REFRESH FIXED)
    // =========================================================
    private void setupWebView() {

        webview.getSettings().setJavaScriptEnabled(true);
        webview.getSettings().setDomStorageEnabled(true);
        webview.getSettings().setUseWideViewPort(true);
        webview.getSettings().setLoadWithOverviewMode(true);
        webview.getSettings().setSupportMultipleWindows(true);
        webview.getSettings().setJavaScriptCanOpenWindowsAutomatically(true);
        webview.getSettings().setAllowFileAccess(true);
        webview.getSettings().setAllowContentAccess(true);
        webview.getSettings().setMixedContentMode(android.webkit.WebSettings.MIXED_CONTENT_ALWAYS_ALLOW);
        webview.getSettings().setDatabaseEnabled(true);
        webview.getSettings().setUserAgentString(
                webview.getSettings().getUserAgentString().replace("; wv", "")
        );

        CookieManager.getInstance().setAcceptCookie(true);
        if (Build.VERSION.SDK_INT >= 21)
            CookieManager.getInstance().setAcceptThirdPartyCookies(webview, true);

        // swipe refresh colors
        swipeRefresh.setColorSchemeResources(
                android.R.color.holo_green_dark,
                android.R.color.holo_blue_dark,
                android.R.color.holo_orange_dark
        );

        // swipe reload
        swipeRefresh.setOnRefreshListener(() -> webview.reload());

        webview.setOnTouchListener(new View.OnTouchListener() {

            float startY = 0;
            float startX = 0;

            @Override
            public boolean onTouch(View v, android.view.MotionEvent event) {

                switch (event.getAction()) {

                    case android.view.MotionEvent.ACTION_DOWN:
                        startY = event.getY();
                        startX = event.getX();
                        swipeRefresh.setEnabled(false);
                        break;

                    case android.view.MotionEvent.ACTION_MOVE:

                        float diffY = event.getY() - startY;
                        float diffX = event.getX() - startX;

                        // Detect vertical downward swipe at top
                        if (webview.getScrollY() == 0 && diffY > 0 && Math.abs(diffY) > Math.abs(diffX)) {
                            swipeRefresh.setEnabled(true);
                            swipeRefresh.getParent().requestDisallowInterceptTouchEvent(false);
                        } else {
                            swipeRefresh.setEnabled(false);
                            swipeRefresh.getParent().requestDisallowInterceptTouchEvent(true);
                        }
                        break;

                    case android.view.MotionEvent.ACTION_UP:
                    case android.view.MotionEvent.ACTION_CANCEL:
                        swipeRefresh.setEnabled(webview.getScrollY() == 0);
                        swipeRefresh.getParent().requestDisallowInterceptTouchEvent(false);
                        break;
                }

                return false;
            }
        });



        webview.setOnScrollChangeListener((v, scrollX, scrollY, oldScrollX, oldScrollY) -> {
            swipeRefresh.setEnabled(scrollY == 0);
        });


        // JS bridge for login detection
        webview.addJavascriptInterface(new AndroidAuthBridge(this), "AndroidAuth");
        webview.addJavascriptInterface(new AndroidPayBridge(this), "AndroidPay");


        webview.setWebViewClient(new WebViewClient() {

            @Override
            public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest request) {
                Uri uri = request.getUrl();
                if (uri == null) return false;

                String url = uri.toString();

                // Allow your website
                if (url.startsWith("https://brijbasket.in") || url.startsWith("http://brijbasket.in"))
                    return false;

                try {
                    if (url.startsWith("upi://") || url.startsWith("intent://")) {
                        Intent intent = Intent.parseUri(url, Intent.URI_INTENT_SCHEME);
                        startActivity(intent);
                        return true;
                    }

                    startActivity(new Intent(Intent.ACTION_VIEW, uri));
                    return true;

                } catch (Exception e) {
                    return false;
                }
            }



            @Override
            public void onPageFinished(WebView view, String url) {
                super.onPageFinished(view, url);

                // stop refresh animation
                if (swipeRefresh.isRefreshing())
                    swipeRefresh.setRefreshing(false);
            }
        });

        // IMPORTANT — handles SPA / AJAX loads
        webview.setWebChromeClient(new WebChromeClient() {

            @Override
            public boolean onCreateWindow(WebView view, boolean isDialog, boolean isUserGesture, android.os.Message resultMsg) {

                WebView.WebViewTransport transport = (WebView.WebViewTransport) resultMsg.obj;
                transport.setWebView(view);   // 🔥 USE SAME WEBVIEW
                resultMsg.sendToTarget();

                return true;
            }

            @Override
            public void onProgressChanged(WebView view, int newProgress) {
                if (newProgress == 100 && swipeRefresh.isRefreshing())
                    swipeRefresh.setRefreshing(false);
            }
        });

    }

    // =========================================================
    // CALLED FROM WEBSITE JS AFTER LOGIN
    // AndroidAuth.onLoginSuccess(userId)
    // =========================================================
    public void onWebsiteLogin(String userId) {

        if (userId == null || userId.equals(lastSyncedUser))
            return;

        lastSyncedUser = userId;

        android.util.Log.d("FCM_BRIDGE", "Website login received: " + userId);

        com.google.firebase.messaging.FirebaseMessaging.getInstance()
                .getToken()
                .addOnSuccessListener(token -> new Thread(() -> {
                    try {

                        okhttp3.OkHttpClient client = new okhttp3.OkHttpClient();

                        org.json.JSONObject json = new org.json.JSONObject();
                        json.put("user_id", userId);
                        json.put("token", token);

                        okhttp3.RequestBody body = okhttp3.RequestBody.create(
                                json.toString(),
                                okhttp3.MediaType.parse("application/json")
                        );

                        okhttp3.Request request = new okhttp3.Request.Builder()
                                .url("https://brijbasket.in/qcom/save-device-token")
                                .post(body)
                                .build();

                        okhttp3.Response response = client.newCall(request).execute();

                        android.util.Log.d("FCM_SAVE", "Response=" + response.code());

                    } catch (Exception e) {
                        android.util.Log.e("FCM_SAVE", "ERROR", e);
                    }
                }).start());
    }

    // =========================================================
    // FILE DOWNLOAD SUPPORT
    // =========================================================
    private void setupDownloads() {

        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M &&
                checkSelfPermission(Manifest.permission.WRITE_EXTERNAL_STORAGE)
                        == PackageManager.PERMISSION_DENIED) {

            requestPermissions(new String[]{Manifest.permission.WRITE_EXTERNAL_STORAGE}, 1);
        }

        webview.setDownloadListener((url, userAgent, contentDisposition, mimeType, contentLength) -> {

            DownloadManager.Request request = new DownloadManager.Request(Uri.parse(url));
            request.setMimeType(mimeType);

            String cookies = CookieManager.getInstance().getCookie(url);
            request.addRequestHeader("cookie", cookies);
            request.addRequestHeader("User-Agent", userAgent);

            request.setTitle(URLUtil.guessFileName(url, contentDisposition, mimeType));
            request.setNotificationVisibility(
                    DownloadManager.Request.VISIBILITY_VISIBLE_NOTIFY_COMPLETED
            );

            request.setDestinationInExternalPublicDir(
                    Environment.DIRECTORY_DOWNLOADS,
                    URLUtil.guessFileName(url, contentDisposition, mimeType)
            );

            ((DownloadManager) getSystemService(DOWNLOAD_SERVICE)).enqueue(request);
            Toast.makeText(this, "Downloading file", Toast.LENGTH_SHORT).show();
        });
    }
    // =========================================================
// RECEIVE PAYMENT RESULT FROM RAZORPAY ACTIVITY
// =========================================================
    @Override
    protected void onActivityResult(int requestCode, int resultCode, Intent data) {
        super.onActivityResult(requestCode, resultCode, data);

        if (requestCode == 101) {

            if (resultCode == RESULT_OK && data != null) {

                String orderNo = data.getStringExtra("order_no");

                if (orderNo != null) {

                    // Tell website payment success
                    webview.post(() ->
                            webview.evaluateJavascript(
                                    "window.onAndroidPaymentSuccess('" + orderNo + "')",
                                    null
                            )
                    );
                }

            } else {

                // Tell website payment failed/cancelled
                webview.post(() ->
                        webview.evaluateJavascript(
                                "window.onAndroidPaymentFailed()",
                                null
                        )
                );
            }
        }
    }



    // =========================================================
    // BACK BUTTON SUPPORT
    // =========================================================
    @Override
    public void onBackPressed() {
        if (webview.canGoBack())
            webview.goBack();
        else
            super.onBackPressed();
    }
}

