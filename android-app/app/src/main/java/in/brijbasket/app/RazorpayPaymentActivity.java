package in.brijbasket.app;

import android.content.Intent;
import android.os.Build;
import android.os.Bundle;
import android.view.View;
import android.view.WindowManager;
import android.webkit.CookieManager;
import android.widget.Toast;

import androidx.appcompat.app.AppCompatActivity;
import androidx.core.view.ViewCompat;
import androidx.core.view.WindowInsetsCompat;

import com.razorpay.Checkout;
import com.razorpay.PaymentResultListener;

import org.json.JSONObject;

import okhttp3.MediaType;
import okhttp3.OkHttpClient;
import okhttp3.Request;
import okhttp3.RequestBody;
import okhttp3.Response;

public class RazorpayPaymentActivity extends AppCompatActivity
        implements PaymentResultListener {

    private String razorpayOrderId;
    private String pendingKey;
    private String attemptId;
    private int amountPaise;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);

        // 🔥 FORCE RESIZE FOR NAV BAR + KEYBOARD
        getWindow().setSoftInputMode(
                WindowManager.LayoutParams.SOFT_INPUT_ADJUST_RESIZE
        );

        // 🔥 DISABLE EDGE-TO-EDGE FOR THIS SCREEN
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.R) {
            getWindow().setDecorFitsSystemWindows(false);
        }

        // ✅ Proper layout (NO fitsSystemWindows)
        setContentView(R.layout.activity_razorpay);

        View root = findViewById(R.id.razorpay_root);

        // 🔥 APPLY NAV BAR INSETS MANUALLY (REAL FIX)
        ViewCompat.setOnApplyWindowInsetsListener(root, (v, insets) -> {
            int bottomInset = insets
                    .getInsets(WindowInsetsCompat.Type.navigationBars())
                    .bottom;

            // Push content ABOVE navigation bar
            v.setPadding(0, 0, 0, bottomInset);

            return insets;
        });

        Checkout.preload(getApplicationContext());

        razorpayOrderId = getIntent().getStringExtra("razorpay_order_id");
        pendingKey = getIntent().getStringExtra("pending_key");
        attemptId = getIntent().getStringExtra("attempt_id");
        amountPaise = getIntent().getIntExtra("amount", 0);

        if (razorpayOrderId == null || pendingKey == null
                || attemptId == null || amountPaise <= 0) {

            Toast.makeText(this,
                    "Invalid payment data",
                    Toast.LENGTH_LONG).show();

            setResult(RESULT_CANCELED);
            finish();
            return;
        }

        startPayment();
    }

    private void startPayment() {
        Checkout checkout = new Checkout();

        // ✅ MUST MATCH BACKEND (TEST)
        checkout.setKeyID("rzp_test_dd9anXXQNzlbFl");

        try {
            JSONObject options = new JSONObject();
            options.put("name", "QuickCom");
            options.put("description", "Order Payment");
            options.put("currency", "INR");
            options.put("amount", amountPaise);   // paise
            options.put("order_id", razorpayOrderId);

            checkout.open(this, options);

        } catch (Exception e) {
            e.printStackTrace();

            Toast.makeText(this,
                    "Razorpay open failed: " + e.getMessage(),
                    Toast.LENGTH_LONG).show();

            setResult(RESULT_CANCELED);
            finish();
        }
    }

    @Override
    public void onPaymentSuccess(String razorpayPaymentId) {
        Toast.makeText(this,
                "Payment Successful",
                Toast.LENGTH_SHORT).show();

        verifyPaymentOnBackend(razorpayPaymentId);
    }

    private void verifyPaymentOnBackend(String razorpayPaymentId) {

        new Thread(() -> {
            try {

                // 🔥 1. GET FLASK SESSION COOKIE FROM WEBVIEW
                String cookie = CookieManager.getInstance()
                        .getCookie("https://brijbasket.in/");

                OkHttpClient client = new OkHttpClient();

                JSONObject json = new JSONObject();
                json.put("razorpay_payment_id", razorpayPaymentId);
                json.put("razorpay_order_id", razorpayOrderId);
                json.put("razorpay_signature", "ANDROID_NATIVE");
                json.put("pending_key", pendingKey);
                json.put("attempt_id", attemptId);

                RequestBody body = RequestBody.create(
                        json.toString(),
                        MediaType.parse("application/json")
                );

                Request request = new Request.Builder()
                        .url("https://brijbasket.in/qcom/verify-razorpay-payment")
                        .addHeader("Cookie", cookie)   // 🔥 CRITICAL
                        .post(body)
                        .build();

                Response response = client.newCall(request).execute();

                if (!response.isSuccessful()) {
                    throw new Exception("Verify failed HTTP: " + response.code());
                }

                String respBody = response.body().string();
                JSONObject respJson = new JSONObject(respBody);

                String orderNo = respJson.getString("order_no");

                runOnUiThread(() -> {

                    Toast.makeText(this,
                            "Order Confirmed: " + orderNo,
                            Toast.LENGTH_LONG).show();

                    Intent resultIntent = new Intent();
                    resultIntent.putExtra("order_no", orderNo);
                    setResult(RESULT_OK, resultIntent);
                    finish();
                });

            } catch (Exception e) {
                e.printStackTrace();

                runOnUiThread(() -> {
                    Toast.makeText(this,
                            "Order verification failed. Contact support.",
                            Toast.LENGTH_LONG).show();

                    setResult(RESULT_CANCELED);
                    finish();
                });
            }
        }).start();
    }


    @Override
    public void onPaymentError(int code, String response) {
        Toast.makeText(this,
                "Payment Failed: " + response,
                Toast.LENGTH_LONG).show();

        setResult(RESULT_CANCELED);
        finish();
    }
}




