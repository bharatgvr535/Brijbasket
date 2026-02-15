package in.brijbasket.app;

import android.app.Activity;
import android.content.Intent;
import android.webkit.JavascriptInterface;

public class AndroidPayBridge {

    private Activity activity;

    public AndroidPayBridge(Activity activity) {
        this.activity = activity;
    }

    @JavascriptInterface
    public void startNativePayment(String orderId, int amount, String pendingKey, String attemptId) {

        Intent intent = new Intent(activity, RazorpayPaymentActivity.class);

        intent.putExtra("razorpay_order_id", orderId);
        intent.putExtra("amount", amount);
        intent.putExtra("pending_key", pendingKey);
        intent.putExtra("attempt_id", attemptId);

        activity.startActivityForResult(intent, 101);
    }
}
