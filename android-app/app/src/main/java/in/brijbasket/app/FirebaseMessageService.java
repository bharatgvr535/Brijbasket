package in.brijbasket.app;

import android.content.SharedPreferences;
import android.util.Log;

import com.google.firebase.messaging.FirebaseMessagingService;
import com.google.firebase.messaging.RemoteMessage;

public class FirebaseMessageService extends FirebaseMessagingService {

    private static final String TAG = "FCM_TOKEN";

    @Override
    public void onNewToken(String token) {
        super.onNewToken(token);

        Log.d(TAG, "FCM Token: " + token);

        // SAVE TOKEN LOCALLY
        SharedPreferences prefs = getSharedPreferences("app_prefs", MODE_PRIVATE);
        prefs.edit().putString("fcm_token", token).apply();
    }

    @Override
    public void onMessageReceived(RemoteMessage remoteMessage) {
        Log.d("FCM_MSG", "Message received: " + remoteMessage.getData());
    }
}
