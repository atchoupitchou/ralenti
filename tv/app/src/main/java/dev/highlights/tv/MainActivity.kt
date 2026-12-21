package dev.highlights.tv

import android.content.pm.ActivityInfo
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.SystemBarStyle
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.activity.viewModels
import coil3.ImageLoader
import coil3.SingletonImageLoader
import coil3.network.ConnectivityChecker
import coil3.network.okhttp.OkHttpNetworkFetcherFactory
import dev.highlights.tv.phone.PhoneApp
import dev.highlights.tv.phone.isTv
import dev.highlights.tv.ui.App

class MainActivity : ComponentActivity() {
    private val vm: AppViewModel by viewModels()

    override fun attachBaseContext(base: android.content.Context) =
        super.attachBaseContext(dev.highlights.tv.data.AppLanguage.wrap(base))

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        // Coil skips the network when it thinks the device is offline, and Fire OS 6 (Fire TV
        // Stick 4K) always looks offline to it: every thumbnail failed with "HTTP 504" (cache only).
        SingletonImageLoader.setSafe { ctx ->
            ImageLoader.Builder(ctx)
                .components { add(OkHttpNetworkFetcherFactory(connectivityChecker = { ConnectivityChecker.ONLINE })) }
                .build()
        }
        if (isTv(this)) {
            setContent { App(vm) }
        } else {
            // A phone: upright to scroll the feed, sideways for a video full screen; drawn under the bars.
            requestedOrientation = ActivityInfo.SCREEN_ORIENTATION_FULL_USER
            enableEdgeToEdge(SystemBarStyle.dark(android.graphics.Color.TRANSPARENT),
                SystemBarStyle.dark(android.graphics.Color.TRANSPARENT))
            setContent { PhoneApp(vm) }
        }
    }

    override fun onStart() {
        super.onStart()
        vm.onStart()
    }

    override fun onResume() {
        super.onResume()
        vm.onResume()
    }
}
