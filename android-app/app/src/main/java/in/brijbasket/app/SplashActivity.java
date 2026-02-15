package in.brijbasket.app;

import androidx.activity.result.ActivityResultLauncher;
import androidx.activity.result.contract.ActivityResultContracts;
import androidx.appcompat.app.AppCompatActivity;

import android.Manifest;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.view.Window;
import android.view.WindowManager;
import android.widget.VideoView;

public class SplashActivity extends AppCompatActivity {

    private VideoView videoView;
    private boolean videoCompleted = false;
    private boolean permissionHandled = false;

    // Android 13+ notification permission launcher
    private final ActivityResultLauncher<String> notificationPermissionLauncher =
            registerForActivityResult(new ActivityResultContracts.RequestPermission(), isGranted -> {
                permissionHandled = true;
                proceedToMainIfReady();
            });

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);

        // Fullscreen
        Window window = getWindow();
        window.addFlags(WindowManager.LayoutParams.FLAG_FULLSCREEN);

        setContentView(R.layout.activity_splash);

        videoView = findViewById(R.id.splashVideo);

        Uri videoUri = Uri.parse("android.resource://" + getPackageName() + "/" + R.raw.splash);
        videoView.setVideoURI(videoUri);

        videoView.setOnCompletionListener(mp -> {
            videoCompleted = true;
            proceedToMainIfReady();
        });

        videoView.start();

        requestNotificationPermission();
    }

    // =====================================================
    // Ask notification permission (Android 13+ only)
    // =====================================================
    private void requestNotificationPermission() {

        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.TIRAMISU) {
            permissionHandled = true;
            return;
        }

        if (checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS)
                == PackageManager.PERMISSION_GRANTED) {

            permissionHandled = true;
            return;
        }

        // Show popup
        notificationPermissionLauncher.launch(Manifest.permission.POST_NOTIFICATIONS);
    }

    // =====================================================
    // Only open MainActivity after BOTH done
    // (video finished + permission handled)
    // =====================================================
    private void proceedToMainIfReady() {

        if (!videoCompleted || !permissionHandled)
            return;

        startActivity(new Intent(SplashActivity.this, MainActivity.class));
        finish();
    }
}
