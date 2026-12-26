import java.util.Properties

plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
    id("org.jetbrains.kotlin.plugin.compose")
    id("org.jetbrains.kotlin.plugin.serialization")
}

fun loadProps(f: File) = Properties().apply { f.inputStream().use { load(it) } }

val localProps = rootProject.file("local.properties").takeIf { it.exists() }?.let(::loadProps)
val feedUrl = localProps?.getProperty("feedUrl")
    ?: (project.findProperty("feedUrl") as String?) ?: "http://10.0.2.2:8787/feed.json"

android {
    namespace = "dev.highlights.tv"
    compileSdk = 35

    defaultConfig {
        applicationId = "app.ralenti.tv"
        minSdk = 23
        targetSdk = 35
        versionCode = 129
        versionName = "0.29.0-test.1"
        buildConfigField("String", "FEED_URL", "\"$feedUrl\"")
        resourceConfigurations += listOf("en", "fr", "es", "de", "it", "pt", "pt-rBR", "th", "vi", "ja", "nl", "tr", "el", "ar", "in",
            "b+zh+Hant", "zh-rTW", "zh-rHK")  // drop other languages from libraries; Traditional Chinese is ours under its script, the libraries' under its regions
    }

    // Two editions of the same code (the user, 14 Dec 2026: « oui, android démarre la variante store »):
    // full, the APK of ralenti.app (app.ralenti.tv) as it has always been; store, the Google Play app for
    // Android TV only (app.ralenti): no SmartTube, no VPN, no self-update, nothing injected in YouTube's
    // player, no link to a browser. Its own package, so the two never replace each other.
    flavorDimensions += "edition"
    productFlavors {
        create("full") {
            dimension = "edition"
            buildConfigField("boolean", "STORE", "false")
        }
        create("store") {
            dimension = "edition"
            applicationId = "app.ralenti"
            buildConfigField("boolean", "STORE", "true")
        }
    }

    buildFeatures {
        compose = true
        buildConfig = true
    }

    // Release key: path given by HIGHLIGHTS_SIGNING, else ~/.config/highlights-signing/signing.properties.
    // Without it (forks, CI without secrets) release builds fall back to the debug key.
    val signingFile = file(System.getenv("HIGHLIGHTS_SIGNING")
        ?: "${System.getProperty("user.home")}/.config/highlights-signing/signing.properties")
    signingConfigs {
        if (signingFile.exists()) create("release") {
            val p = loadProps(signingFile)
            storeFile = file(p.getProperty("storeFile"))
            storePassword = p.getProperty("storePassword")
            keyAlias = p.getProperty("keyAlias")
            keyPassword = p.getProperty("keyPassword")
        }
    }

    buildTypes {
        release {
            isMinifyEnabled = true
            isShrinkResources = true
            proguardFiles(getDefaultProguardFile("proguard-android-optimize.txt"), "proguard-rules.pro")
            signingConfig = signingConfigs.findByName("release") ?: signingConfigs.getByName("debug")
        }
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    kotlinOptions {
        jvmTarget = "17"
        freeCompilerArgs += "-opt-in=androidx.tv.material3.ExperimentalTvMaterial3Api"
    }
}

dependencies {
    implementation(platform("androidx.compose:compose-bom:2024.10.01"))
    implementation("androidx.compose.foundation:foundation")
    implementation("androidx.compose.ui:ui")
    implementation("androidx.tv:tv-material:1.0.0")
    implementation("androidx.compose.material:material-icons-core")
    implementation("androidx.activity:activity-compose:1.9.3")
    implementation("androidx.lifecycle:lifecycle-viewmodel-compose:2.8.7")
    implementation("androidx.lifecycle:lifecycle-runtime-compose:2.8.7")
    implementation("org.jetbrains.kotlinx:kotlinx-serialization-json:1.7.3")
    implementation("org.jetbrains.kotlinx:kotlinx-coroutines-android:1.9.0")
    implementation("com.squareup.okhttp3:okhttp:4.12.0")
    implementation("io.coil-kt.coil3:coil-compose:3.0.4")
    implementation("io.coil-kt.coil3:coil-network-okhttp:3.0.4")
    implementation("com.google.zxing:core:3.5.3")  // QR codes for the VPN links
    implementation("androidx.webkit:webkit:1.12.1")  // scripts injected in the player's frames
    testImplementation("junit:junit:4.13.2")
}
