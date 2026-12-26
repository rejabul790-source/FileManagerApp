from pathlib import Path

p = Path("app/src/main/java/com/example/filemanager/MainActivity.kt")
s = p.read_text(encoding="utf-8")

imports = [
    "import android.util.Log",
    "import android.view.Gravity",
    "import android.view.View",
    "import android.view.ViewGroup",
    "import android.widget.FrameLayout",
    "import androidx.compose.foundation.layout.height",
    "import androidx.compose.runtime.DisposableEffect",
    "import com.unity3d.ads.BannerAd",
    "import com.unity3d.ads.BannerLoadConfiguration",
    "import com.unity3d.ads.BannerLoadListener",
    "import com.unity3d.ads.BannerShowListener",
    "import com.unity3d.ads.BannerSize",
    "import com.unity3d.ads.UnityAdsError",
]
lines = s.splitlines()
package_index = next((i for i, line in enumerate(lines) if line.startswith("package ")), None)
if package_index is None:
    raise SystemExit("MainActivity.kt package declaration missing")
for imp in imports:
    if imp not in lines:
        lines.insert(package_index + 1, imp)
s = "\n".join(lines) + "\n"

anchor = """            bottomBar = {
                Column {
                    NavigationBar"""
replacement = """            bottomBar = {
                Column {
                    UnityBannerAd()
                    NavigationBar"""
if "UnityBannerAd()" not in s:
    if anchor not in s:
        raise SystemExit("Could not find Scaffold bottom navigation insertion point")
    s = s.replace(anchor, replacement, 1)

banner = r'''
@Composable
fun UnityBannerAd() {
    val activity = LocalContext.current as Activity
    var loadedBanner by remember { mutableStateOf<BannerAd?>(null) }

    DisposableEffect(activity) {
        val showListener = object : BannerShowListener {
            override fun onImpression(ad: BannerAd) {
                Log.i("UnityAds", "Banner impression recorded")
            }
            override fun onClicked(ad: BannerAd) {
                Log.i("UnityAds", "Banner clicked")
            }
            override fun onFailedToShow(ad: BannerAd, error: UnityAdsError) {
                Log.e("UnityAds", "Banner failed to show: ${error.message}")
            }
        }
        val config = BannerLoadConfiguration.Builder(
            "BP_Banner_Android",
            BannerSize(320, 50)
        ).withListener(showListener).build()

        BannerAd.load(config, object : BannerLoadListener {
            override fun onBannerLoaded(ad: BannerAd?, error: UnityAdsError?) {
                if (ad != null && error == null) {
                    loadedBanner = ad
                    Log.i("UnityAds", "Banner loaded: BP_Banner_Android")
                } else {
                    Log.e("UnityAds", "Banner load failed: ${error?.message}")
                }
            }
        })

        onDispose {
            loadedBanner?.view?.let { view ->
                (view.parent as? ViewGroup)?.removeView(view)
            }
        }
    }

    val adView = loadedBanner?.view
    if (adView != null) {
        AndroidView(
            factory = { context -> FrameLayout(context) },
            update = { container ->
                if (adView.parent !== container) {
                    (adView.parent as? ViewGroup)?.removeView(adView)
                    container.removeAllViews()
                    container.addView(
                        adView,
                        FrameLayout.LayoutParams(
                            ViewGroup.LayoutParams.WRAP_CONTENT,
                            ViewGroup.LayoutParams.WRAP_CONTENT,
                            Gravity.CENTER
                        )
                    )
                }
            },
            modifier = Modifier.fillMaxWidth().height(50.dp)
        )
    }
}

'''
if "fun UnityBannerAd()" not in s:
    marker = "@Composable\nfun AdGate("
    if marker not in s:
        raise SystemExit("Could not find AdGate insertion point")
    s = s.replace(marker, banner + marker, 1)

p.write_text(s, encoding="utf-8")
print("Unity banner integration added to the persistent bottom navigation area.")
