package in.brijbasket.app;

import android.webkit.JavascriptInterface;

public class AndroidAuthBridge {

    MainActivity activity;

    AndroidAuthBridge(MainActivity act) {
        activity = act;
    }

    @JavascriptInterface
    public void onLoginSuccess(String userId) {
        activity.onWebsiteLogin(userId);
    }

    @JavascriptInterface
    public boolean isAndroidApp() {
        return true;
    }
}
