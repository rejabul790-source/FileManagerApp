from pathlib import Path
p = Path("app/src/main/java/com/example/filemanager/NewScreens.kt")
s = p.read_text()
start = s.index("@Composable\nfun HomeScreen(onOpen: (String) -> Unit) {")
end = s.index("\n// ----------------------------------------------------------------- Tools", start)
new = r'''@Composable
fun HomeScreen(onOpen: (String) -> Unit) {
    val ctx = LocalContext.current
    val clipboard = LocalClipboardManager.current
    var dlLink by remember { mutableStateOf("") }
    val thumb = rememberThumbLoader()
    var hasAll by remember { mutableStateOf(Storage.hasAccess(ctx)) }
    var hasMed by remember { mutableStateOf(Storage.hasMedia(ctx)) }
    val ok = hasAll || hasMed
    val legacy = rememberLauncherForActivityResult(ActivityResultContracts.RequestMultiplePermissions()) {
        hasAll = Storage.hasAccess(ctx); hasMed = Storage.hasMedia(ctx); Scanner.invalidate()
    }
    LaunchedEffect(Unit) {
        while (true) {
            val a = Storage.hasAccess(ctx); val m = Storage.hasMedia(ctx)
            if (a != hasAll || m != hasMed) { hasAll = a; hasMed = m; Scanner.invalidate() }
            delay(1000)
        }
    }
    LaunchedEffect(ok, Scanner.cache == null) { if (ok && Scanner.cache == null) Scanner.ensure() }
    val all = Scanner.cache
    val sizes = remember(all) {
        val m = HashMap<String, Long>()
        all?.forEach { f ->
            val k = Storage.kindOf(f.name)
            m[k] = (m[k] ?: 0L) + f.size
            if (f.path.contains("/Download/")) m["Downloads"] = (m["Downloads"] ?: 0L) + f.size
        }
        m
    }
    fun sub(k: String): String = if (all == null) "…" else Storage.size(sizes[k] ?: 0L)
    val internal = remember { Storage.usedTotalOf(Storage.root().path) }
    val usedPct = if (internal.second > 0L) (internal.first * 100L / internal.second).toInt().coerceIn(0,100) else 0
    val rows = listOf(
        listOf(
            Cat("Photos", R.drawable.ic_images, Color(0xFF00CFFF), "lib:Images"),
            Cat("Videos", R.drawable.ic_videos, Color(0xFF9B4DFF), "lib:Videos"),
            Cat("Music", R.drawable.ic_music, Color(0xFFFF168B), "lib:Music"),
            Cat("Documents", R.drawable.ic_docs, Color(0xFFFF8A00), "lib:Documents")
        ),
        listOf(
            Cat("Apps", R.drawable.ic_apk, Color(0xFF00D98B), "lib:APK"),
            Cat("Downloads", R.drawable.ic_downloads, Color(0xFF00AFFF), "downloads"),
            Cat("Archives", R.drawable.ic_zip, Color(0xFF9B4DFF), "lib:ZIP"),
            Cat("Cloud", R.drawable.ic_cloud, Color(0xFF00BFFF), "cloud")
        )
    )
    LazyColumn(
        Modifier.fillMaxSize().padding(horizontal = 12.dp),
        verticalArrangement = Arrangement.spacedBy(11.dp)
    ) {
        item {
            Row(Modifier.fillMaxWidth().padding(top = 12.dp, bottom = 2.dp), verticalAlignment = Alignment.CenterVertically) {
                IconImg(R.drawable.ic_folder, 50)
                Spacer(Modifier.width(10.dp))
                Column(Modifier.weight(1f)) {
                    Text("File Manager", fontSize = 21.sp, fontWeight = FontWeight.ExtraBold, color = Color.White)
                    Text("Manage • Clean • Browse • Share", fontSize = 11.sp, color = Color(0xFF8EDBFF))
                }
                Image(painterResource(R.drawable.ic_search), null,
                    Modifier.size(43.dp).clip(RoundedCornerShape(14.dp)).clickable { onOpen("search") })
                Spacer(Modifier.width(7.dp))
                Text("♛ Pro", fontSize = 12.sp, fontWeight = FontWeight.Bold, color = Color(0xFFFFD45B),
                    modifier = Modifier.clip(RoundedCornerShape(20.dp)).background(Color(0xFF57328C)).clickable { onOpen("tools") }.padding(horizontal = 10.dp, vertical = 9.dp))
            }
        }
        item {
            NeonCard(Modifier.fillMaxWidth(), highlight = true) {
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Box(Modifier.size(96.dp), contentAlignment = Alignment.Center) {
                        Canvas(Modifier.fillMaxSize()) {
                            drawArc(Color(0xFF18335F), -90f, 360f, false, style = Stroke(10.dp.toPx(), cap = StrokeCap.Round))
                            drawArc(Color(0xFF00D7FF), -90f, usedPct * 3.6f, false, style = Stroke(10.dp.toPx(), cap = StrokeCap.Round))
                            drawArc(Color(0xFFB64BFF), 90f, 90f, false, style = Stroke(10.dp.toPx(), cap = StrokeCap.Round))
                        }
                        Column(horizontalAlignment = Alignment.CenterHorizontally) {
                            Text("$usedPct%", fontSize = 23.sp, fontWeight = FontWeight.ExtraBold)
                            Text("Used", fontSize = 10.sp, color = Color.LightGray)
                        }
                    }
                    Spacer(Modifier.width(12.dp))
                    Column(Modifier.weight(1f)) {
                        Text("Phone Storage", fontSize = 17.sp, fontWeight = FontWeight.Bold)
                        Text(Storage.size(internal.first) + " / " + Storage.size(internal.second), fontSize = 12.sp, color = Color(0xFFBBD9FF))
                        Spacer(Modifier.height(9.dp))
                        LinearProgressIndicator(progress = { usedPct / 100f }, modifier = Modifier.fillMaxWidth().height(7.dp).clip(RoundedCornerShape(8.dp)), color = Color(0xFF00D7FF), trackColor = Color(0xFF34456E))
                        Spacer(Modifier.height(8.dp))
                        Text("● Photos     ● Videos     ● Apps     ● Other", fontSize = 9.sp, color = Color(0xFFBBD9FF))
                        Text(sub("Images") + "     " + sub("Videos") + "     " + sub("APK"), fontSize = 10.sp, color = Color.White)
                    }
                }
            }
        }
        if (!hasAll || !hasMed) item {
            NeonCard(Modifier.fillMaxWidth()) {
                Text("Grant access to show and count your files:", fontWeight = FontWeight.SemiBold)
                Spacer(Modifier.height(8.dp))
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    if (!hasMed) Button(onClick = { legacy.launch(Storage.mediaPermissions()) }) { Text("Photos / Videos / Audio", fontSize = 11.sp) }
                    if (!hasAll) OutlinedButton(onClick = { openAccess(ctx) {
                        legacy.launch(arrayOf(android.Manifest.permission.READ_EXTERNAL_STORAGE, android.Manifest.permission.WRITE_EXTERNAL_STORAGE))
                    } }) { Text("All files", fontSize = 11.sp) }
                }
            }
        }
        item {
            NeonCard(Modifier.fillMaxWidth(), highlight = true) {
                Text("Download from a link", fontWeight = FontWeight.Bold, fontSize = 16.sp)
                Spacer(Modifier.height(7.dp))
                OutlinedTextField(value = dlLink, onValueChange = { dlLink = it }, singleLine = true,
                    placeholder = { Text("Paste file link (https://...)") }, colors = neonFieldColors(), modifier = Modifier.fillMaxWidth())
                Spacer(Modifier.height(7.dp))
                Row(horizontalArrangement = Arrangement.spacedBy(7.dp)) {
                    OutlinedButton(onClick = { clipboard.getText()?.text?.let { dlLink = it } }) { Text("Paste") }
                    Button(onClick = { if (startDownload(ctx, dlLink)) { dlLink = ""; onOpen("downloads") } }) { Text("Download") }
                    OutlinedButton(onClick = { onOpen("browser") }) { Text("Browser") }
                }
            }
        }
        item {
            Column(verticalArrangement = Arrangement.spacedBy(9.dp)) {
                rows.forEach { row ->
                    Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        row.forEach { c ->
                            Column(Modifier.weight(1f).height(116.dp).clip(RoundedCornerShape(18.dp))
                                .background(Brush.verticalGradient(listOf(c.color.copy(alpha=.28f), Color(0xFF101B43))))
                                .border(1.dp, c.color.copy(alpha=.8f), RoundedCornerShape(18.dp))
                                .clickable { onOpen(c.target) }.padding(vertical=8.dp),
                                horizontalAlignment = Alignment.CenterHorizontally, verticalArrangement = Arrangement.Center) {
                                IconImg(c.icon, 43)
                                Text(c.label, fontSize=11.sp, fontWeight=FontWeight.SemiBold, maxLines=1)
                                Text(when(c.label) {
                                    "Photos" -> sub("Images")
                                    "Videos" -> sub("Videos")
                                    "Music" -> sub("Music")
                                    "Documents" -> sub("Documents")
                                    "Apps" -> sub("APK")
                                    "Downloads" -> sub("Downloads")
                                    "Archives" -> "ZIP / RAR"
                                    else -> "Drive"
                                }, fontSize=9.sp, color=Color(0xFFB7D7F5), maxLines=1)
                            }
                        }
                    }
                }
            }
        }
        item {
            NeonCard(Modifier.fillMaxWidth()) {
                Row(Modifier.fillMaxWidth(), verticalAlignment=Alignment.CenterVertically) {
                    Text("✦ Smart Tools", fontSize=16.sp, fontWeight=FontWeight.Bold, modifier=Modifier.weight(1f))
                    Text("View All  →", fontSize=11.sp, color=Color(0xFF55DFFF), modifier=Modifier.clickable { onOpen("tools") })
                }
                Spacer(Modifier.height(10.dp))
                Row(Modifier.fillMaxWidth(), horizontalArrangement=Arrangement.SpaceBetween) {
                    ToolItem(R.drawable.ic_cleanup, "Cleanup") { onOpen("cleanup") }
                    ToolItem(R.drawable.ic_analysis, "Duplicate\nFiles") { onOpen("analysis") }
                    ToolItem(R.drawable.ic_bin, "Recycle Bin") { onOpen("bin") }
                    ToolItem(R.drawable.ic_cloud, "Cloud") { onOpen("cloud") }
                }
            }
        }
        item {
            Row(Modifier.fillMaxWidth().clip(RoundedCornerShape(18.dp))
                .background(Brush.horizontalGradient(listOf(Color(0xFF5A17C8), Color(0xFFB100B9), Color(0xFF1735B9))))
                .clickable { onOpen("tools") }.padding(13.dp), verticalAlignment=Alignment.CenterVertically) {
                Text("♛", fontSize=31.sp)
                Spacer(Modifier.width(9.dp))
                Column(Modifier.weight(1f)) {
                    Text("Upgrade to Pro", fontSize=17.sp, fontWeight=FontWeight.ExtraBold)
                    Text("Remove Ads • More Tools • Cloud Backup", fontSize=9.sp)
                    Text("Faster & Safer File Management", fontSize=9.sp)
                }
                Text("Go Pro  →", fontSize=11.sp, fontWeight=FontWeight.Bold,
                    modifier=Modifier.clip(RoundedCornerShape(24.dp)).background(Color(0xFFE58BFF)).padding(horizontal=10.dp, vertical=9.dp))
            }
        }
        item {
            NeonCard(Modifier.fillMaxWidth()) {
                Row(Modifier.fillMaxWidth().clickable { onOpen("browser") }, verticalAlignment=Alignment.CenterVertically) {
                    Text("◎", fontSize=34.sp, color=Color(0xFF00D7FF))
                    Spacer(Modifier.width(10.dp))
                    Column(Modifier.weight(1f)) {
                        Text("Built-in Browser", fontSize=16.sp, fontWeight=FontWeight.Bold)
                        Text("Browse, Download & Manage Files", fontSize=10.sp, color=Color(0xFFBBD9FF))
                    }
                    Text("›", fontSize=28.sp, color=Color(0xFF62DFFF))
                }
            }
        }
        item { BannerAd() }
        item {
            val recent = remember(all) {
                (all ?: emptyList()).asSequence().filter { it.size > 0L && !it.path.contains("/.") && !it.path.contains("/cache/") }
                    .sortedByDescending { it.modified }.take(10).toList()
            }
            if (recent.isNotEmpty()) {
                Text("Recent files", fontWeight=FontWeight.Bold, fontSize=16.sp, modifier=Modifier.padding(top=2.dp, bottom=3.dp))
                LazyRow(horizontalArrangement=Arrangement.spacedBy(9.dp)) {
                    items(recent, key = { it.path }) { f ->
                        val kind = Storage.kindOf(f.name)
                        Column(Modifier.width(86.dp).clickable { openPath(ctx, File(f.path)) }) {
                            Box(Modifier.size(86.dp).clip(RoundedCornerShape(13.dp)).background(Color(0xFF14234D)), contentAlignment=Alignment.Center) {
                                if (kind == "Images" || kind == "Videos") AsyncImage(model=File(f.path), imageLoader=thumb, contentDescription=null, contentScale=ContentScale.Crop, modifier=Modifier.fillMaxSize())
                                else IconImg(kindIcon(kind), 38)
                            }
                            Text(f.name, fontSize=10.sp, maxLines=2, overflow=TextOverflow.Ellipsis)
                        }
                    }
                }
            }
        }
        item { Spacer(Modifier.height(8.dp)) }
    }
}'''
p.write_text(s[:start] + new + s[end:])

# Keep the redesigned build installable as a new app update.
g = Path("app/build.gradle.kts")
gs = g.read_text()
if "versionCode = 16" not in gs or 'versionName = "2.1.0"' not in gs:
    raise SystemExit("Unexpected Gradle version values; refusing unsafe edit")
gs = gs.replace("versionCode = 16", "versionCode = 23", 1)
gs = gs.replace('versionName = "2.1.0"', 'versionName = "3.0.0"', 1)
g.write_text(gs)
print("Version 3.0.0 / 23 set.")


# Files tab row: no permanent checkboxes; enter selection by long-press.
screens = Path("app/src/main/java/com/example/filemanager/Screens.kt")
ss = screens.read_text(encoding="utf-8")

# combinedClickable is experimental in this Compose version; opt in at file scope.
if not ss.startswith("@file:OptIn(androidx.compose.foundation.ExperimentalFoundationApi::class)"):
    ss = "@file:OptIn(androidx.compose.foundation.ExperimentalFoundationApi::class)\n" + ss
imp = "import androidx.compose.foundation.combinedClickable"
if imp not in ss:
    anchor = "import androidx.compose.foundation.clickable"
    if anchor not in ss:
        raise SystemExit("clickable import not found")
    ss = ss.replace(anchor, anchor + "\n" + imp, 1)
old = """                Row(
                    Modifier.fillMaxWidth().clickable {
                        if (selected.isNotEmpty()) toggle(e.file.path) else openEntry(e)
                    },
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    Checkbox(
                        checked = selected.contains(e.file.path),
                        onCheckedChange = { toggle(e.file.path) }
                    )"""
new = """                Row(
                    Modifier.fillMaxWidth().combinedClickable(
                        onClick = {
                            if (selected.isNotEmpty()) toggle(e.file.path) else openEntry(e)
                        },
                        onLongClick = { toggle(e.file.path) }
                    ),
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    if (selected.isNotEmpty()) {
                        Checkbox(
                            checked = selected.contains(e.file.path),
                            onCheckedChange = { toggle(e.file.path) }
                        )
                    }"""
if old not in ss:
    raise SystemExit("Expected Files list row not found; stopping safely")
ss = ss.replace(old, new, 1)
screens.write_text(ss, encoding="utf-8")
print("Files list updated: checkboxes only appear after long-press.")
