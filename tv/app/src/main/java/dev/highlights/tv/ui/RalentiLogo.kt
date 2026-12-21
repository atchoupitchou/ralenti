package dev.highlights.tv.ui

import android.graphics.Paint
import android.graphics.Path
import android.graphics.RectF
import androidx.compose.foundation.Canvas
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.compose.ui.graphics.nativeCanvas
import androidx.compose.ui.graphics.toArgb
import androidx.compose.ui.graphics.drawscope.drawIntoCanvas
import kotlin.math.PI
import kotlin.math.cos
import kotlin.math.pow
import kotlin.math.sin
import kotlin.math.sqrt

/**
 * The logo (ux/logo, chosen by the user on 12 Dec 2026): a hollow ▶ set on the arc of a ball whose feet the ground
 * cuts flat, together an R. Drawn here from UX's reference geometry (reference.html: geom, bandD, ballPattern, setT),
 * in its units, so that one drawing gives the still logo and every moment of the phone's launch animation.
 */
object RalentiMark {
    val Green = Color(0xFFB6F000)

    // The still logo's box, in the drawing's units: from the ▶'s top to the ground, where the arc's feet stand.
    const val X0 = -34.02f
    const val X1 = 33.52f
    const val TOP = -79.93f
    const val GROUND = -18.23f            // −R0·cos(span/2): the baseline the feet stand on
    const val WIDTH = X1 - X0
    const val HEIGHT = GROUND - TOP

    private const val R0 = 33f            // the ball's radius, to the middle of its band
    private const val W = 12f             // the band's thickness
    private const val RC = 2f             // the feet's rounded corners
    private const val DROP = R0 + W / 2 - GROUND + 2  // how high the ball starts: whole, above the ground

    // Timing (seconds), as in reference.html: the ▶ falls, squashes on contact, the ball sinks.
    const val FALL = .85f
    const val SQUASH = .22f
    const val SINK = 1.9f
    const val END = FALL + SQUASH + SINK

    private val triangle = Path().apply {
        moveTo(-28.02f, -73.93f); lineTo(19.98f, -53.93f); lineTo(-28.02f, -33.93f); close()
    }
    private const val BX = -28.02f
    private const val BY = -33.93f

    /** What the ▶ takes out of the arc (its shadow): the ▶'s stroke, the strip under its base, its two corners. */
    private val cut = Path().apply {
        Paint().apply { style = Paint.Style.STROKE; strokeWidth = 12f; strokeJoin = Paint.Join.ROUND }
            .getFillPath(triangle, this)
        addPath(Path().apply {
            moveTo(-28.79f, -35.77f); lineTo(19.21f, -55.77f); lineTo(23.44f, -45.62f); lineTo(-24.56f, -25.62f); close()
        })
        addCircle(BX, BY, 9f, Path.Direction.CW)
        addCircle(19.98f, -53.93f, 9f, Path.Direction.CW)
        op(this, Path(), Path.Op.UNION)  // one shape, so that it can be taken out
    }

    private val fill = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.FILL }
    private val line = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        style = Paint.Style.STROKE; strokeJoin = Paint.Join.ROUND; strokeCap = Paint.Cap.ROUND
    }
    private val outline = Paint().apply { style = Paint.Style.STROKE; strokeWidth = 2 * RC; strokeJoin = Paint.Join.ROUND }

    /** The ball's band above a ground at [ground] (in the ball's own units), its feet cut flat with rounded corners. */
    private fun band(ground: Float, masked: Boolean): Path {
        val ro = R0 + W / 2 - RC
        val ri = R0 - W / 2 + RC
        val ring = Path().apply {
            addCircle(0f, 0f, ro, Path.Direction.CW)
            op(Path().apply { addCircle(0f, 0f, ri, Path.Direction.CW) }, Path.Op.DIFFERENCE)
        }
        val y = ground - RC
        if (y < ro) ring.op(Path().apply { addRect(RectF(-100f, -100f, 100f, y), Path.Direction.CW) }, Path.Op.INTERSECT)
        val out = Path()
        outline.getFillPath(ring, out)
        out.op(ring, Path.Op.UNION)
        if (masked) out.op(cut, Path.Op.DIFFERENCE)
        return out
    }

    private val easeIn = { t: Float -> t * t * t }
    private val easeOut = { t: Float -> 1 - (1 - t).pow(3) }

    /** The ball's seams: a football's pentagons, or a basketball's lines. */
    private fun seams(c: android.graphics.Canvas, basket: Boolean, color: Int, alpha: Float) {
        val ri = R0 - W / 2
        c.save()
        c.clipPath(Path().apply { addCircle(0f, 0f, ri + .5f, Path.Direction.CW) })
        fill.color = color; fill.alpha = (alpha * 255).toInt()
        line.color = color; line.alpha = fill.alpha
        if (basket) {
            val k = ri
            line.strokeWidth = W * .42f
            c.drawLine(0f, -k * 1.1f, 0f, k * 1.1f, line)
            c.drawLine(-k * 1.1f, 0f, k * 1.1f, 0f, line)
            for (s in listOf(-1f, 1f)) c.drawPath(Path().apply {
                moveTo(s * k * .78f, -k * .9f); quadTo(s * k * .2f, 0f, s * k * .78f, k * .9f)
            }, line)
        } else {
            val a = ri * .40f
            line.strokeWidth = W * .2f
            fun pts(cx: Float, cy: Float, rad: Float, rot: Double) = (0..4).map { i ->
                val t = rot + i * 2 * PI / 5
                floatArrayOf(cx + rad * sin(t).toFloat(), cy - rad * cos(t).toFloat())
            }
            fun poly(q: List<FloatArray>) {
                val p = Path().apply { moveTo(q[0][0], q[0][1]); q.drop(1).forEach { lineTo(it[0], it[1]) }; close() }
                c.drawPath(p, fill); c.drawPath(p, line)
            }
            val centre = pts(0f, 0f, a, 0.0)
            poly(centre)
            centre.forEachIndexed { i, (x, y) ->
                val t = i * 2 * PI / 5
                val d = ri * 1.12f
                val q = pts(d * sin(t).toFloat(), -d * cos(t).toFloat(), a * .95f, t + PI)
                poly(q)
                c.drawLine(x, y, q[0][0], q[0][1], line)
                val m = t + PI / 5
                c.drawLine(q[4][0], q[4][1], ri * 1.2f * sin(m).toFloat(), -ri * 1.2f * cos(m).toFloat(), line)
            }
        }
        c.restore()
    }

    /**
     * The logo at moment [t] of the launch (seconds, from the start of the fall; [END] or more: the still logo), drawn
     * with its units scaled by [scale] and the origin (the ball's centre at rest) at ([ox], [oy]).
     */
    fun DrawScope.draw(t: Float = END, scale: Float, ox: Float, oy: Float, color: Color = Green, basket: Boolean = false) {
        val argb = color.toArgb()
        val tt = t.coerceIn(0f, END)
        val fy = if (tt < FALL) -(1 - easeIn(tt / FALL)) * 95f else 0f
        val sq = if (tt >= FALL && tt < FALL + SQUASH) 1 - .07f * sin(PI * (tt - FALL) / SQUASH).toFloat() else 1f
        val u = if (tt < FALL) 0f else ((tt - FALL) / (SQUASH + SINK)).coerceAtMost(1f)
        val y = -DROP * (1 - if (tt < FALL) 0f else easeOut(u))  // the ball's lift above its rest
        val fadeFrom = FALL + SQUASH + SINK * .45f
        val seams = if (tt < fadeFrom) 1f else (1 - (tt - fadeFrom) / (END - fadeFrom)).coerceAtLeast(0f)
        drawIntoCanvas { cv ->
            val c = cv.nativeCanvas
            c.save()
            c.translate(ox, oy); c.scale(scale, scale)
            // The ball and its ▶ move together; the ground stays.
            c.save(); c.translate(0f, y)
            fill.color = argb; fill.alpha = 255
            c.drawPath(band(GROUND - y, masked = tt >= FALL), fill)
            c.restore()
            if (seams > 0f) {
                c.save()
                c.clipRect(-200f, -1000f, 200f, GROUND)
                c.translate(0f, y)
                seams(c, basket, argb, seams)
                c.restore()
            }
            c.save(); c.translate(0f, y + fy)
            c.translate(BX, BY); c.scale(2 - sq, sq); c.translate(-BX, -BY)
            line.color = argb; line.alpha = 255; line.strokeWidth = 12f; line.strokeCap = Paint.Cap.BUTT
            c.drawPath(triangle, line)
            line.strokeCap = Paint.Cap.ROUND
            c.restore()
            c.restore()
        }
    }
}

/** The still logo, as tall as [Modifier]'s height allows: its box from the ▶'s top to the ground, nothing below. */
@androidx.compose.runtime.Composable
fun RalentiMarkStill(modifier: Modifier, color: Color = RalentiMark.Green) {
    Canvas(modifier) {
        val s = minOf(size.width / RalentiMark.WIDTH, size.height / RalentiMark.HEIGHT)
        val ox = (size.width - RalentiMark.WIDTH * s) / 2 - RalentiMark.X0 * s
        val oy = size.height - (size.height - RalentiMark.HEIGHT * s) / 2 - RalentiMark.GROUND * s
        with(RalentiMark) { draw(scale = s, ox = ox, oy = oy, color = color) }
    }
}
