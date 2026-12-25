# Windows (experimental)

Use PowerShell from the root of this fork. Install Python 3.10 or newer as
`python`, a JDK 21+ (Android Studio's bundled JBR works), Android SDK with a
platform installed, and Windows curl. Use an Android project with
`gradlew.bat` and Compose UI tooling 1.10 or newer. Android Gradle Plugin
can reject non-ASCII project paths on Windows. In that case use a checkout
such as `C:\src\my-app`. The Prevue checkout itself can contain spaces and Korean.

## CLI

```powershell
$preview = 'C:\src\my-app\app\src\main\java\example\HomeScreen.kt'
.\plugin\bin\prevue.cmd setup
.\plugin\bin\prevue.cmd doctor $preview
.\plugin\bin\prevue.cmd warmup $preview
.\plugin\bin\prevue.cmd show $preview
```

Warmup runs the project's Gradle wrapper. Only use trusted projects.
The first render loads the Windows layoutlib DLLs. Save the Kotlin file to redraw.
Run `.\plugin\bin\prevue.cmd stop --project C:\src\my-app` to stop its server.
Set `ANDROID_HOME` for a nonstandard SDK or `PREVUE_JDK` for a specific server JDK.

## Codex MCP

Register the Python stdio entry point directly on Windows. The marketplace
manifest still uses the Unix shell launcher. Keep the checkout at the registered path.

```powershell
$entry = (Resolve-Path .\plugin\cli\clients\mcp\prevue_mcp.py).Path
codex mcp add prevue --env PYTHONUTF8=1 -- (Get-Command python.exe).Source -X utf8 $entry
codex mcp get prevue
```

Start a new Codex session and request the previews for the Kotlin file.
Use `doctor` to check prerequisites. If the client restricts network access,
`show` can report `NeedsApproval`. Registration does not change sandbox policy.
Run `codex mcp remove prevue` to unregister.

Windows uses normal JVM startup without the optional AOT cache. Shutdown
uses the server's HTTP endpoint. If a server hangs, the launcher does not
force-kill an unverified Windows PID.
