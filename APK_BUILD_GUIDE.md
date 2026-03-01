# EcoSaksham APK Build Guide
# ═══════════════════════════════════════════════════════════════════

## Option A — Native Android WebView APK (Now Included in Repo)

This repo now includes a ready Android project in `android-app/`.
It wraps your deployed EcoSaksham website inside a WebView and supports:
- login/forms
- image/file upload
- camera/microphone permission prompts

### Prerequisites
- Android Studio (latest stable)
- JDK 17 (Android Studio usually bundles this)

### Step 1 — Set your deployed website URL
In `android-app/app/build.gradle`, update this value:

```gradle
def websiteUrl = project.findProperty("ECOSAKSHAM_URL") ?: "https://your-deployed-url.com/"
```

Or pass it during build:

```bash
cd android-app
./gradlew assembleRelease -PECOSAKSHAM_URL=https://your-domain.com/
```

### Step 2 — Build APK

```bash
cd android-app
./gradlew assembleDebug
```

Debug APK output:
`android-app/app/build/outputs/apk/debug/app-debug.apk`

### Step 3 — Release APK (signed)
Use Android Studio:
1. Open `android-app/`
2. Build → Generate Signed Bundle / APK
3. Choose APK and your keystore

---

## Option B — PWA (Recommended — Easiest without APK)

EcoSaksham is a full Progressive Web App (PWA).
On Android, users can install it directly from Chrome:

1. Open the site in Chrome on Android
2. Tap the "⋮ Menu" → "Add to Home Screen"
3. Tap "Install"

The service worker caches the app for offline use.

---

## Option C — Trusted Web Activity (TWA) → Real APK

This converts your hosted PWA into a signed APK for the Play Store.

### Prerequisites
- Node.js 18+
- Java JDK 11+
- Android SDK (or Android Studio)

### Step 1 — Install Bubblewrap CLI
```
npm install -g @bubblewrap/cli
```

### Step 2 — Initialize TWA project
```
mkdir EcoSakshamAPK && cd EcoSakshamAPK
bubblewrap init --manifest https://your-deployed-url.com/static/manifest.json
```

Follow the prompts:
- Package name: `com.ecosaksham.app`
- App name: `EcoSaksham`
- Start URL: `https://your-deployed-url.com/`
- Icon: Upload `icon-512.png`

### Step 3 — Build APK
```
bubblewrap build
```
This creates `app-release-signed.apk` in the output folder.

### Step 4 — Install on device (sideload)
```
adb install app-release-signed.apk
```

### Step 5 — Play Store (optional)
- Create a Google Play Developer account
- Upload the AAB: `bubblewrap build --skipPwaValidation`

---

## Option D — Manual WebView APK (from scratch in Android Studio)

1. Create a new Empty Activity project in Android Studio
2. Add internet permission to `AndroidManifest.xml`:
   ```xml
   <uses-permission android:name="android.permission.INTERNET"/>
   <uses-permission android:name="android.permission.RECORD_AUDIO"/>
   <uses-permission android:name="android.permission.CAMERA"/>
   ```
3. In `MainActivity.java`:
   ```java
   WebView webView = findViewById(R.id.webview);
   webView.getSettings().setJavaScriptEnabled(true);
   webView.getSettings().setMediaPlaybackRequiresUserGesture(false);
   webView.getSettings().setDomStorageEnabled(true);
   webView.loadUrl("https://your-deployed-url.com/");
   ```
4. Build → Generate Signed APK

---

## Deployment (to get a public URL)

### Railway (Free tier)
```
railway login
railway init
railway up
```

### Render
- Connect your GitHub repo to render.com
- Build command: `pip install -r requirements.txt`
- Start command: `python app.py`

### Heroku
```
heroku create ecosaksham
git push heroku main
```

---

## Environment Variables (Production)
```
SECRET_KEY=<strong-random-key>
DATABASE_URL=<optional-postgres-url>
TWILIO_SID=<for-sms-and-whatsapp>
TWILIO_TOKEN=<for-sms-and-whatsapp>
TTS_API_KEY=<for-IndicTTS-or-Google-TTS>
```
