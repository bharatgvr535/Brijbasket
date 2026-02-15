package in.brijbasket.app;

import android.content.Intent;
import android.net.Uri;
import android.os.Bundle;
import android.widget.TextView;

import androidx.appcompat.app.AppCompatActivity;

public class AboutActivity extends AppCompatActivity {

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_about);

        TextView privacyBtn = findViewById(R.id.btnPrivacy);
        TextView websiteBtn = findViewById(R.id.btnWebsite);

        privacyBtn.setOnClickListener(v ->
                startActivity(new Intent(this, PrivacyPolicyActivity.class)));

        websiteBtn.setOnClickListener(v -> {
            Intent browserIntent = new Intent(Intent.ACTION_VIEW,
                    Uri.parse("https://brijbasket.in"));
            startActivity(browserIntent);
        });
    }
}
