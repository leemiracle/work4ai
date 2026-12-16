<!-- source: DeepWiki mcp.deepwiki.com · repo MobSF/Mobile-Security-Framework-MobSF · extra page Runtime Testing and Data Collection · fetched 2026-11-16 -->

# Runtime Testing and Data Collection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mobsf/DynamicAnalyzer/tools/frida_scripts/android/auxiliary/string_compare.js](mobsf/DynamicAnalyzer/tools/frida_scripts/android/auxiliary/string_compare.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/ios/auxiliary/string-compare.js](mobsf/DynamicAnalyzer/tools/frida_scripts/ios/auxiliary/string-compare.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/ios/default/jailbreak_bypass.js](mobsf/DynamicAnalyzer/tools/frida_scripts/ios/default/jailbreak_bypass.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/ios/dump/data-dir.js](mobsf/DynamicAnalyzer/tools/frida_scripts/ios/dump/data-dir.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/ios/dump/nsuserdefaults.js](mobsf/DynamicAnalyzer/tools/frida_scripts/ios/dump/nsuserdefaults.js)
- [mobsf/DynamicAnalyzer/views/android/dynamic_analyzer.py](mobsf/DynamicAnalyzer/views/android/dynamic_analyzer.py)
- [mobsf/DynamicAnalyzer/views/android/environment.py](mobsf/DynamicAnalyzer/views/android/environment.py)
- [mobsf/DynamicAnalyzer/views/android/frida_core.py](mobsf/DynamicAnalyzer/views/android/frida_core.py)
- [mobsf/DynamicAnalyzer/views/android/tests_common.py](mobsf/DynamicAnalyzer/views/android/tests_common.py)
- [mobsf/DynamicAnalyzer/views/android/tests_frida.py](mobsf/DynamicAnalyzer/views/android/tests_frida.py)
- [mobsf/DynamicAnalyzer/views/ios/frida_core.py](mobsf/DynamicAnalyzer/views/ios/frida_core.py)
- [mobsf/DynamicAnalyzer/views/ios/tests_frida.py](mobsf/DynamicAnalyzer/views/ios/tests_frida.py)
- [mobsf/templates/dynamic_analysis/android/dynamic_analyzer.html](mobsf/templates/dynamic_analysis/android/dynamic_analyzer.html)
- [mobsf/templates/dynamic_analysis/ios/dynamic_analyzer.html](mobsf/templates/dynamic_analysis/ios/dynamic_analyzer.html)

</details>



This page documents the interactive testing actions available during an active Android dynamic analysis session: launching activities, firing deep links, automated activity traversal, capturing device data, collecting logs, and running TLS/SSL security tests.

For the environment setup that precedes these actions (ADB connection, MobSFying, proxy configuration), see [Environment Setup](#3.1.1). For Frida instrumentation and API monitoring, see [Frida Instrumentation (Android)](#3.1.2). For the overall dynamic analysis session entry point, see [Android Dynamic Analysis](#3.1).

---

## Session Context

After `dynamic_analyzer()` ([mobsf/DynamicAnalyzer/views/android/dynamic_analyzer.py:119-236]()) sets up the environment and installs the APK, the user interacts with the app through a set of AJAX-driven testing actions rendered in `dynamic_analyzer.html`. Each action is handled by a dedicated view function in `tests_common.py`, all of which instantiate `Environment()` to run ADB commands against the connected device.

**Runtime testing actions flow:**

```mermaid
graph TD
    subgraph "Browser (dynamic_analyzer.html)"
        UI1["\"#expactt - Exported Activity Tester\""]
        UI2["\"#actt - Activity Tester\""]
        UI3["\"start_activity form\""]
        UI4["\"start_deeplink form\""]
        UI5["\"#logstream - Logcat Stream\""]
        UI6["\"#stop - Generate Report\""]
        UI7["\"#tls_test modal\""]
    end

    subgraph "View Functions (tests_common.py)"
        V1["\"activity_tester(test='exported')\""]
        V2["\"activity_tester(test='all')\""]
        V3["\"start_activity()\""]
        V4["\"start_deeplink()\""]
        V5["\"collect_logs()\""]
        V6["\"download_data()\""]
        V7["\"tls_tests()\""]
    end

    subgraph "Logcat Streaming (dynamic_analyzer.py)"
        V8["\"logcat() - SSE stream\""]
    end

    subgraph "Environment (environment.py)"
        E1["\"launch_n_capture()\""]
        E2["\"adb_command()\""]
    end

    subgraph "Output (UPLD_DIR/hash/):"
        O1["\"screenshots-apk/expact-N.png\""]
        O2["\"screenshots-apk/act-N.png\""]
        O3["\"screenshots-apk/act-{activity}.png\""]
        O4["\"logcat.txt\""]
        O5["\"dump.txt\""]
        O6["\"{package}.tar\""]
    end

    UI1 --> V1
    UI2 --> V2
    UI3 --> V3
    UI4 --> V4
    UI5 --> V8
    UI6 --> V5
    UI7 --> V7
    V1 --> E1 --> O1
    V2 --> E1 --> O2
    V3 --> E1 --> O3
    V4 --> E2
    V5 --> E2 --> O4
    V5 --> E2 --> O5
    V6 --> E2 --> O6
    V7 --> E2
```

Sources: [mobsf/DynamicAnalyzer/views/android/tests_common.py:1-291](), [mobsf/DynamicAnalyzer/views/android/dynamic_analyzer.py:262-304](), [mobsf/templates/dynamic_analysis/android/dynamic_analyzer.html:96-115]()

---

## Testing Action Reference

All testing endpoints in `tests_common.py` require `@login_required`, `@permission_required(Permissions.SCAN)`, and `@require_http_methods(['POST'])`. They all accept an API mode flag and return JSON via `send_response()`.

| Function | URL parameter(s) | ADB/action | Output |
|---|---|---|---|
| `start_activity` | `hash`, `activity` | `am start -n package/activity` | `screenshots-apk/act-{activity}.png` |
| `start_deeplink` | `hash`, `url` | `am start -a VIEW -d url` | (none) |
| `activity_tester` | `hash`, `test` | `am start -n` per activity | `screenshots-apk/{expact\|act}-N.png` |
| `download_data` | `hash` | `tar + pull /data/data/package` | `{package}.tar` |
| `collect_logs` | `hash` | `logcat -d`, `dumpsys` | `logcat.txt`, `dump.txt` |
| `tls_tests` | `hash` | delegates to `run_tls_tests()` | TLS result dict |

Sources: [mobsf/DynamicAnalyzer/views/android/tests_common.py:50-291]()

---

## start_activity

**Function:** `start_activity()` — [mobsf/DynamicAnalyzer/views/android/tests_common.py:53-79]()

Launches a single named activity and captures a screenshot. The activity name is validated against the regex `^[\w]+(\.[\w]+)*$`.

**Flow:**
1. Receives `activity` (e.g. `com.example.MainActivity`) and `hash`.
2. Looks up `PACKAGE_NAME` from `StaticAnalyzerAndroid`.
3. Calls `env.launch_n_capture(package, activity, outfile)`.

`launch_n_capture()` — [mobsf/DynamicAnalyzer/views/android/environment.py:543-551]():

```
adb shell am start -n package/activity
→ wait ACTIVITY_TESTER_SLEEP seconds (default 3, configurable via settings)
→ adb shell screencap -p /data/local/screen.png
→ adb pull /data/local/screen.png <outfile>
```

Screenshot is saved to `{UPLD_DIR}/{hash}/screenshots-apk/act-{activity}.png`.

Sources: [mobsf/DynamicAnalyzer/views/android/tests_common.py:53-79](), [mobsf/DynamicAnalyzer/views/android/environment.py:543-551]()

---

## start_deeplink

**Function:** `start_deeplink()` — [mobsf/DynamicAnalyzer/views/android/tests_common.py:87-105]()

Fires an `android.intent.action.VIEW` intent with the given URL to test deep link handling. The URL is checked via `cmd_injection_check()` before being passed to ADB.

```
adb shell am start -a android.intent.action.VIEW -d <url>
```

The deep link UI in the template ([mobsf/templates/dynamic_analysis/android/dynamic_analyzer.html:286-326]()) is populated from `deeplinks` (a dict parsed from `StaticAnalyzerAndroid.BROWSABLE_ACTIVITIES`), allowing scheme, host, and path to be assembled from dropdowns before firing.

Sources: [mobsf/DynamicAnalyzer/views/android/tests_common.py:87-105](), [mobsf/templates/dynamic_analysis/android/dynamic_analyzer.html:286-326]()

---

## activity_tester

**Function:** `activity_tester()` — [mobsf/DynamicAnalyzer/views/android/tests_common.py:113-168]()

Iterates through all exported activities (`test='exported'`) or all activities (`test='all'`) and launches each in sequence, capturing a screenshot per activity.

**Flow:**

```mermaid
sequenceDiagram
    participant "Browser" as B
    participant "activity_tester()" as AT
    participant "StaticAnalyzerAndroid" as DB
    participant "Environment.launch_n_capture()" as LC
    participant "Device" as D

    B->>AT: "POST hash, test='exported'|'all'"
    AT->>DB: "query EXPORTED_ACTIVITIES or ACTIVITIES"
    DB-->>AT: "list of activity names"
    loop "for each activity"
        AT->>LC: "launch_n_capture(package, activity, outfile)"
        LC->>D: "am start -n package/activity"
        LC->>D: "screencap + pull → expact-N.png or act-N.png"
    end
    AT-->>B: "{status: ok}"
```

- Exported activity screenshots: `expact-N.png`
- All-activity screenshots: `act-N.png`

The activity lists come from `StaticAnalyzerAndroid.EXPORTED_ACTIVITIES` and `StaticAnalyzerAndroid.ACTIVITIES` respectively, which are populated during static analysis.

Sources: [mobsf/DynamicAnalyzer/views/android/tests_common.py:113-168](), [mobsf/DynamicAnalyzer/views/android/environment.py:543-551]()

---

## download_data

**Function:** `download_data()` — [mobsf/DynamicAnalyzer/views/android/tests_common.py:176-205]()

Pulls the app's private data directory from the device as a tar archive.

**Steps:**
1. Stops httptools proxy (`stop_httptools()`).
2. Archives the app data directory on-device:
   ```
   adb shell tar -cvf /data/local/{package}.tar /data/data/{package}/
   ```
3. Pulls the archive to the host:
   ```
   adb pull /data/local/{package}.tar {UPLD_DIR}/{hash}/{package}.tar
   ```
4. Stops the ADB server (`adb kill-server`).

The resulting `.tar` file can be inspected for files written by the app at runtime (databases, shared preferences, caches, etc.).

Sources: [mobsf/DynamicAnalyzer/views/android/tests_common.py:176-205]()

---

## collect_logs

**Function:** `collect_logs()` — [mobsf/DynamicAnalyzer/views/android/tests_common.py:213-251]()

Triggered by the **Generate Report** button (`#stop`). Collects logcat and dumpsys output, then tears down the session state.

**Steps in order:**

| Step | ADB command | Output file |
|---|---|---|
| Logcat dump | `adb logcat -d {package}:V *:*` | `{hash}/logcat.txt` |
| Dumpsys dump | `adb shell dumpsys` | `{hash}/dump.txt` |
| Xposed log (Android < 5 only) | via `download_xposed_log()` | `{hash}/` |
| Force-stop app | `adb shell am force-stop {package}` | — |
| Unset global proxy | `settings delete global http_proxy` | — |

The `logcat.txt` file is what `android_dynamic_analysis()` checks to determine whether a dynamic report exists for an app ([mobsf/DynamicAnalyzer/views/android/dynamic_analyzer.py:68-70]()). Its presence sets `DYNAMIC_REPORT_EXISTS = True` in the dashboard listing.

Sources: [mobsf/DynamicAnalyzer/views/android/tests_common.py:213-251](), [mobsf/DynamicAnalyzer/views/android/dynamic_analyzer.py:67-77]()

---

## tls_tests

**Function:** `tls_tests()` — [mobsf/DynamicAnalyzer/views/android/tests_common.py:259-291]()

Available only on Android 5+ (gated in the template at [mobsf/templates/dynamic_analysis/android/dynamic_analyzer.html:100-103]()). Runs a structured suite of network security tests against the running app.

The function delegates to `run_tls_tests()` from `tests_tls.py` with a fixed `test_duration` of 25 seconds. After the tests complete (success or exception), the proxy is always re-enabled via `env.configure_proxy(package, request)`.

**The four tests run:**

| Test | Proxy State | CA State | What it detects |
|---|---|---|---|
| TLS Misconfiguration Test | MITM proxy on | No Root CA | App bypasses certificate errors (equivalent to no TLS) |
| TLS Pinning / CT Test | MITM proxy on | Root CA installed | Whether the app enforces pinning or certificate transparency |
| TLS Pinning / CT Bypass Test | MITM proxy on | Root CA installed + Frida bypass | Whether MobSF's generic bypass defeats pinning |
| Cleartext Traffic Test | MITM proxy on | — | HTTP (non-TLS) traffic detected |

Results are returned as the `tls_tests` field in the JSON response.

Sources: [mobsf/DynamicAnalyzer/views/android/tests_common.py:259-291](), [mobsf/templates/dynamic_analysis/android/dynamic_analyzer.html:490-563]()

---

## Logcat Streaming

**Function:** `logcat()` — [mobsf/DynamicAnalyzer/views/android/dynamic_analyzer.py:262-304]()

Two modes:

1. **Page mode** (`GET package=...`): renders `dynamic_analysis/android/logcat.html` template with the package name.
2. **Stream mode** (`GET app_package=...`): returns a `StreamingHttpResponse` with `content_type='text/event-stream'`. Uses `shelljob.proc.Group` to run `adb logcat {package}:V *:*` and yields each output line as an SSE event (`data:{line}\n\n`).

The live stream is initiated from the **Logcat Stream** button (`#logstream`) in the UI.

Sources: [mobsf/DynamicAnalyzer/views/android/dynamic_analyzer.py:262-304]()

---

## Data Files Written to Disk

All output files are written under `{settings.UPLD_DIR}/{md5_hash}/`.

```mermaid
graph LR
    subgraph "UPLD_DIR/hash/"
        F1["\"logcat.txt\"\n(collect_logs)"]
        F2["\"dump.txt\"\n(collect_logs)"]
        F3["\"{package}.tar\"\n(download_data)"]
        F4["\"screenshots-apk/act-{activity}.png\"\n(start_activity)"]
        F5["\"screenshots-apk/act-N.png\"\n(activity_tester all)"]
        F6["\"screenshots-apk/expact-N.png\"\n(activity_tester exported)"]
        F7["\"mobsf_api_monitor.txt\"\n(Frida API monitor)"]
        F8["\"mobsf_frida_out.txt\"\n(Frida logs)"]
        F9["\"mobsf_app_clipboard.txt\"\n(clipboard dump)"]
        F10["\"mobsf_app_deps.txt\"\n(runtime deps)"]
    end

    subgraph "Producing functions"
        P1["\"collect_logs()\""]
        P2["\"download_data()\""]
        P3["\"launch_n_capture()\""]
        P4["\"Frida.frida_response()\"\n(frida_core.py)"]
    end

    P1 --> F1
    P1 --> F2
    P2 --> F3
    P3 --> F4
    P3 --> F5
    P3 --> F6
    P4 --> F7
    P4 --> F8
    P4 --> F9
    P4 --> F10
```

The `logcat.txt` file has special significance: `android_dynamic_analysis()` checks for its existence to set `DYNAMIC_REPORT_EXISTS` in the app listing, indicating that at least one full collection cycle was completed.

Sources: [mobsf/DynamicAnalyzer/views/android/tests_common.py:65-68](), [mobsf/DynamicAnalyzer/views/android/tests_common.py:191-198](), [mobsf/DynamicAnalyzer/views/android/tests_common.py:227-240](), [mobsf/DynamicAnalyzer/views/android/dynamic_analyzer.py:68-70](), [mobsf/DynamicAnalyzer/views/android/frida_core.py:128-141]()

---

## Input Validation

Each endpoint performs validation before reaching `Environment.adb_command()`:

| Endpoint | Validation |
|---|---|
| `start_activity` | `is_md5(hash)`, regex `^[\w]+(\.[\w]+)*$` on activity name |
| `start_deeplink` | `is_md5(hash)`, `cmd_injection_check(url)` |
| `activity_tester` | `is_md5(hash)` |
| `download_data` | `is_md5(hash)`, package name from DB only |
| `collect_logs` | `is_md5(hash)`, package name from DB only |
| `tls_tests` | `is_md5(hash)`, package name from DB only |

All failing validations return via `invalid_params(api)`, which sends `{'status': 'failed', 'message': 'Invalid parameters'}`.

Sources: [mobsf/DynamicAnalyzer/views/android/tests_common.py:60-63](), [mobsf/DynamicAnalyzer/views/android/tests_common.py:93-96](), [mobsf/DynamicAnalyzer/views/android/tests_common.py:120-122](), [mobsf/DynamicAnalyzer/views/android/tests_common.py:184-189](), [mobsf/DynamicAnalyzer/views/android/tests_common.py:222-228](), [mobsf/DynamicAnalyzer/views/android/tests_common.py:268-275]()

---

