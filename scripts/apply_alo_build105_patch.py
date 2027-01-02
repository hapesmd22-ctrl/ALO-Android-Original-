from pathlib import Path

MAIN = Path("app/src/main/java/com/alo/app/AloV6.kt")
GRADLE = Path("app/build.gradle.kts")
main = MAIN.read_text(encoding="utf-8")
gradle = GRADLE.read_text(encoding="utf-8")

def once(source, old, new, label):
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"Build105 {label}: expected exactly one anchor, found {count}")
    return source.replace(old, new, 1)

# Add a real perspective matrix to the existing Leda face group. The existing
# audio-reactive mouth, blinking, hair, orbit and particle renderer stays intact.
main = once(
    main,
    """        // Face group: restrained head motion, neck and shoulders.
        canvas.save()
        canvas.rotate(sway, cx, cy + bob)""",
    """        // Build105: perspective head movement. Camera creates a true 3D projection
        // matrix while keeping the established Canvas renderer and Android compatibility.
        val depthTiltX = (kotlin.math.sin(t * .63).toFloat() * 2.8f + active * 1.1f).coerceIn(-4.2f, 4.2f)
        val depthTiltY = (kotlin.math.sin(t * .47 + .6).toFloat() * 4.0f + active * 1.4f).coerceIn(-5.4f, 5.4f)
        val avatarCamera = android.graphics.Camera()
        val avatarMatrix = android.graphics.Matrix()
        avatarCamera.save()
        avatarCamera.rotateX(depthTiltX)
        avatarCamera.rotateY(depthTiltY)
        avatarCamera.getMatrix(avatarMatrix)
        avatarCamera.restore()
        avatarMatrix.preTranslate(-cx, -cy)
        avatarMatrix.postTranslate(cx, cy)

        // Face group: perspective head motion, neck and shoulders.
        canvas.save()
        canvas.concat(avatarMatrix)
        canvas.rotate(sway, cx, cy + bob)""",
    "3D perspective face transform"
)

main = once(
    main,
    """        // Face silhouette and soft cheek light.
        val face = android.graphics.RectF(cx-base*.59f, cy-base*.86f+bob, cx+base*.59f, cy+base*.72f+bob)
        fill.shader = android.graphics.LinearGradient(face.left, face.top, face.right, face.bottom,
            intArrayOf(Color.rgb(255, 218, 236), Color.rgb(246, 190, 212), Color.rgb(190, 145, 192)),
            null, android.graphics.Shader.TileMode.CLAMP)
        canvas.drawOval(face, fill)
        fill.shader = null""",
    """        // Face silhouette with a moving specular highlight to reinforce 3D volume.
        val face = android.graphics.RectF(cx-base*.59f, cy-base*.86f+bob, cx+base*.59f, cy+base*.72f+bob)
        fill.shader = android.graphics.LinearGradient(face.left, face.top, face.right, face.bottom,
            intArrayOf(Color.rgb(255, 218, 236), Color.rgb(246, 190, 212), Color.rgb(190, 145, 192)),
            null, android.graphics.Shader.TileMode.CLAMP)
        canvas.drawOval(face, fill)
        fill.shader = null
        val lightDrift = kotlin.math.sin(t * .52).toFloat() * base * .10f
        fill.shader = android.graphics.RadialGradient(
            cx - base*.23f + lightDrift, cy - base*.43f + bob, base*.78f,
            intArrayOf(Color.argb(82, 255, 255, 255), Color.argb(24, 255, 235, 250), Color.TRANSPARENT),
            floatArrayOf(0f, .48f, 1f), android.graphics.Shader.TileMode.CLAMP
        )
        canvas.drawOval(face, fill)
        fill.shader = null""",
    "moving 3D face lighting"
)

if gradle.count("versionCode = 115") != 1 or gradle.count('versionName = "104.0-Voice-Reliability-Upgrade"') != 1:
    raise SystemExit("Build105 version anchor mismatch; refusing unsafe version update")
gradle = gradle.replace("versionCode = 115", "versionCode = 116", 1)
gradle = gradle.replace(
    'versionName = "104.0-Voice-Reliability-Upgrade"',
    'versionName = "105.0-3D-Avatar-Depth-Upgrade"',
    1
)
MAIN.write_text(main, encoding="utf-8")
GRADLE.write_text(gradle, encoding="utf-8")
print("Build105: perspective-projected Shilpi avatar depth and dynamic face lighting applied.")
