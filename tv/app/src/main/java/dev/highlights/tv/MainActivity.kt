package dev.highlights.tv

import android.content.pm.ActivityInfo
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.SystemBarStyle
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.activity.viewModels
import dev.highlights.tv.phone.PhoneApp
import dev.highlights.tv.phone.isTv
import dev.highlights.tv.ui.App

class MainActivity : ComponentActivity() {
    private val vm: AppViewModel by viewModels()

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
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
