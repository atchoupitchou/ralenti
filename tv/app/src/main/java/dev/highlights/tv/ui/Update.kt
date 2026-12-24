package dev.highlights.tv.ui

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.remember
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.focus.FocusRequester
import androidx.compose.ui.focus.focusRequester
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.tv.material3.Button
import androidx.tv.material3.Text
import dev.highlights.tv.BuildConfig
import androidx.compose.ui.text.style.TextOverflow
import dev.highlights.tv.R
import dev.highlights.tv.UiState
import dev.highlights.tv.UpdatePhase
import dev.highlights.tv.data.Updater
import dev.highlights.tv.data.pickLanguage

/** A newer Ralenti: what changed, and one button that downloads and installs it. */
@Composable
fun UpdateScreen(state: UiState, onInstall: () -> Unit, onLater: () -> Unit) {
    val info = state.update ?: return
    val ctx = LocalContext.current
    val phase = state.updating
    val busy = phase is UpdatePhase.Downloading || phase == UpdatePhase.Installing
    val first = remember { FocusRequester() }
    LaunchedEffect(Unit) { runCatching { first.requestFocus() } }

    Column(
        Modifier.fillMaxSize().padding(horizontal = 96.dp, vertical = 56.dp),
        verticalArrangement = Arrangement.spacedBy(18.dp),
    ) {
        Logo(30.dp)
        Text(stringResource(R.string.update_title, info.version).caps(), fontFamily = Condensed, fontSize = 40.sp, color = Color.White)
        Text(stringResource(R.string.update_current, BuildConfig.VERSION_NAME), color = Muted, fontSize = 16.sp)
        // The release notes' first paragraph says what changed; the rest is for the GitHub page
        // (how to install), which means nothing here.
        val notes = (if (info.texts.isNotEmpty()) pickLanguage(info.texts, java.util.Locale.getDefault().toLanguageTag()) else info.notes)
            .trim().substringBefore("\n\n").trim()
        if (notes.isNotBlank()) {
            // The note takes what is left once every other line and the buttons have their height, and is cut
            // with « … » beyond: a long one squeezed the buttons to one pixel (forge on the Philips, 0.28.0).
            Text(notes, color = Color.White, fontSize = 17.sp, lineHeight = 26.sp, maxLines = 9,
                overflow = TextOverflow.Ellipsis, modifier = Modifier.width(900.dp).weight(1f, fill = false))
        }
        // After the install the TV goes back to the app before: say Ralenti has to be opened again.
        if (phase != UpdatePhase.Installing) Text(stringResource(R.string.update_reopen), color = Muted, fontSize = 15.sp,
            modifier = Modifier.width(900.dp))
        when (phase) {
            is UpdatePhase.Downloading -> Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                Text(stringResource(R.string.update_downloading, (phase.progress * 100).toInt()), color = Color.White, fontSize = 16.sp)
                Box(Modifier.width(520.dp).height(8.dp).clip(RoundedCornerShape(4.dp)).background(Color.White.copy(alpha = 0.2f))) {
                    Box(Modifier.fillMaxWidth(phase.progress).height(8.dp).background(Accent))
                }
            }
            UpdatePhase.Installing -> Text(stringResource(R.string.update_confirm), color = Color.White, fontSize = 16.sp)
            is UpdatePhase.Failed -> Text(stringResource(R.string.update_failed, phase.message), color = Accent, fontSize = 16.sp)
            // The first time, Android asks to allow Ralenti to install apps: say so beforehand.
            else -> if (!Updater.allowed(ctx)) Text(stringResource(R.string.update_permission), color = Muted, fontSize = 15.sp,
                modifier = Modifier.width(900.dp))
        }
        Row(horizontalArrangement = Arrangement.spacedBy(14.dp), modifier = Modifier.padding(top = 8.dp)) {
            Button(onClick = { if (!busy) onInstall() }, colors = buttonColors(primary = true), modifier = Modifier.focusRequester(first)) {
                Text(stringResource(if (phase is UpdatePhase.Failed) R.string.update_retry else R.string.update_install),
                    fontWeight = FontWeight.Bold, fontSize = 17.sp)
            }
            Button(onClick = onLater, colors = buttonColors()) { Text(stringResource(R.string.update_later), fontSize = 17.sp) }
        }
    }
}
