<!-- source: DeepWiki mcp.deepwiki.com · repo MobSF/Mobile-Security-Framework-MobSF · extra page Environment Setup · fetched 2026-11-16 -->

# Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/docker-compose.yml](docker/docker-compose.yml)
- [docker/docker-compose_swarm.yml](docker/docker-compose_swarm.yml)
- [docker/nginx.conf](docker/nginx.conf)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/android/default/debugger_check_bypass.js](mobsf/DynamicAnalyzer/tools/frida_scripts/android/default/debugger_check_bypass.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/android/default/root_bypass.js](mobsf/DynamicAnalyzer/tools/frida_scripts/android/default/root_bypass.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/android/others/helper-convert.js](mobsf/DynamicAnalyzer/tools/frida_scripts/android/others/helper-convert.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/android/others/helper-jni-hook-by-address.js](mobsf/DynamicAnalyzer/tools/frida_scripts/android/others/helper-jni-hook-by-address.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/android/others/helper-trace-jni.js](mobsf/DynamicAnalyzer/tools/frida_scripts/android/others/helper-trace-jni.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/android/others/hook-logging.js](mobsf/DynamicAnalyzer/tools/frida_scripts/android/others/hook-logging.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/android/others/trace-file.js](mobsf/DynamicAnalyzer/tools/frida_scripts/android/others/trace-file.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/ios/auxiliary/string-compare.js](mobsf/DynamicAnalyzer/tools/frida_scripts/ios/auxiliary/string-compare.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/ios/others/ui-enable-webinspector.js](mobsf/DynamicAnalyzer/tools/frida_scripts/ios/others/ui-enable-webinspector.js)
- [mobsf/DynamicAnalyzer/tools/webproxy.py](mobsf/DynamicAnalyzer/tools/webproxy.py)
- [mobsf/DynamicAnalyzer/views/android/dynamic_analyzer.py](mobsf/DynamicAnalyzer/views/android/dynamic_analyzer.py)
- [mobsf/DynamicAnalyzer/views/android/environment.py](mobsf/DynamicAnalyzer/views/android/environment.py)
- [mobsf/DynamicAnalyzer/views/android/frida_server_download.py](mobsf/DynamicAnalyzer/views/android/frida_server_download.py)
- [mobsf/DynamicAnalyzer/views/android/tests_common.py](mobsf/DynamicAnalyzer/views/android/tests_common.py)
- [mobsf/StaticAnalyzer/views/common/firebase.py](mobsf/StaticAnalyzer/views/common/firebase.py)
- [mobsf/StaticAnalyzer/views/ios/icon_analysis.py](mobsf/StaticAnalyzer/views/ios/icon_analysis.py)
- [scripts/entrypoint.sh](scripts/entrypoint.sh)

</details>



This page documents the `Environment` class in `mobsf/DynamicAnalyzer/views/android/environment.py`, which is responsible for the full lifecycle of preparing an Android device or emulator for dynamic analysis. This includes ADB connectivity, device fingerprinting, MobSFying (agent installation), Root CA deployment, and proxy configuration.

For the higher-level view of how `dynamic_analyzer()` calls into this class, see [Android Dynamic Analysis](#3.1). For the Frida instrumentation that runs after the environment is set up, see [Frida Instrumentation (Android)](#3.1.2).

---

## Overview

Before any app can be analyzed dynamically, MobSF must connect to the Android runtime over ADB, verify it is writable, confirm or install MobSF agents, push a Root CA certificate for HTTPS interception, and configure a global HTTP proxy. All of this is orchestrated through the `Environment` class.

The constant `ANDROID_API_SUPPORTED = 30` (line 40) defines the maximum supported Android API level for dynamic analysis.

**Supported environments** detected by the class:

| Environment | Detection Criteria | `get_environment()` return value |
|---|---|---|
| Android Studio Emulator | `ro.boot.serialno` or `ro.build.user` contains `EMULATOR` | `'emulator'` |
| Genymotion | `ro.manufacturer.geny-def` or `ro.genymotion.version` set | `'genymotion'` |
| Corellium ARM Android | `ro.boot.serialno` contains `corellium` | `'corellium'` |
| Unknown | None of the above | `''` (warning logged) |

Sources: [mobsf/DynamicAnalyzer/views/android/environment.py:40-382]()

---

## Class Initialization

```
Environment(identifier=None)
```

[mobsf/DynamicAnalyzer/views/android/environment.py:43-52]()

| Attribute | Value |
|---|---|
| `self.identifier` | ADB device serial (from arg or `get_device()` utility) |
| `self.tools_dir` | `settings.TOOLS_DIR` — path to bundled tool assets |
| `self.frida_str` | `b'MobSF-Frida-{frida_version}'` — marker written to device |
| `self.xposed_str` | `b'MobSF-Xposed'` — marker written to device for Xposed environments |

The `identifier` is the ADB device serial (e.g., `emulator-5554` or `192.168.1.100:5555`). If not provided, `get_device()` from `mobsf.MobSF.utils` resolves it from `settings`.

Sources: [mobsf/DynamicAnalyzer/views/android/environment.py:43-52]()

---

## ADB Command Wrapper

All ADB calls go through `adb_command(cmd_list, shell=False, silent=False)`.

[mobsf/DynamicAnalyzer/views/android/environment.py:159-175]()

It prepends `[adb, '-s', self.identifier]` to every command, optionally inserting `shell` between the device flag and the command. Failures are swallowed when `silent=True`. This wrapper is used by nearly every other method in the class.

**Title: ADB Command Wrapper Data Flow**

```mermaid
flowchart LR
    caller["caller method"]
    adb_command["adb_command(cmd_list, shell, silent)"]
    get_adb["get_adb()"]
    subprocess["subprocess.check_output"]
    result["raw bytes output"]

    caller --> adb_command
    adb_command --> get_adb
    get_adb -->|"adb binary path"| adb_command
    adb_command --> subprocess
    subprocess --> result
    result --> caller
```

Sources: [mobsf/DynamicAnalyzer/views/android/environment.py:159-175]()

---

## ADB Connection and System Check: `connect_n_mount()`

This is the primary entry point called by `dynamic_analyzer()` before any other setup.

[mobsf/DynamicAnalyzer/views/android/environment.py:82-115]()

**Title: connect_n_mount() Execution Sequence**

```mermaid
sequenceDiagram
    participant DA as "dynamic_analyzer()"
    participant E as "Environment"
    participant ADB as "adb subprocess"
    participant SYS as "system_check()"

    DA->>E: connect_n_mount()
    E->>ADB: kill-server
    E->>ADB: start-server
    E->>ADB: connect {identifier}
    ADB-->>E: output
    E->>E: check_connect_error(output)
    E->>ADB: adb root
    E->>ADB: connect {identifier}
    E->>E: get_environment()
    E->>ADB: remount
    E->>SYS: system_check(runtime)
    SYS-->>E: True / False
    E-->>DA: True / False
```

`system_check()` verifies:
1. Android API level is within `ANDROID_API_SUPPORTED` (≤ 30).
2. `/system` is writable by attempting `touch /system/test` and checking for `Read-only` in stderr.

Sources: [mobsf/DynamicAnalyzer/views/android/environment.py:82-115](), [mobsf/DynamicAnalyzer/views/android/environment.py:506-541]()

---

## MobSFying: Checking and Initializing the Device

### `is_mobsfyied(android_version)`

[mobsf/DynamicAnalyzer/views/android/environment.py:563-583]()

Checks if the device was previously prepared by reading a marker file from `/system/`:

| Android Version | Marker File | Expected Content |
|---|---|---|
| `< 5` | `/system/.mobsf-x` | `self.xposed_str` (`b'MobSF-Xposed'`) |
| `>= 5` | `/system/.mobsf-f` | `self.frida_str` (`b'MobSF-Frida-{version}'`) |

If the file is absent or the content does not match, the device is considered not MobSFyed (e.g., outdated Frida version).

### `mobsfy_init()`

[mobsf/DynamicAnalyzer/views/android/environment.py:585-600]()

Dispatches based on Android version:

- **Android < 5**: calls `xposed_setup(version)` then `mobsf_agents_setup('xposed')`
- **Android ≥ 5**: calls `frida_setup()` then `mobsf_agents_setup('frida')`

**Title: mobsfy_init() Dispatch and Agent Setup**

```mermaid
flowchart TD
    mobsfy_init["mobsfy_init()"]
    get_ver["get_android_version()"]
    check["version < 5?"]
    xposed["xposed_setup(version)"]
    frida["frida_setup()"]
    agents_x["mobsf_agents_setup('xposed')"]
    agents_f["mobsf_agents_setup('frida')"]
    done["return version"]

    mobsfy_init --> get_ver
    get_ver --> check
    check -->|"Yes"| xposed
    check -->|"No"| frida
    xposed --> agents_x
    frida --> agents_f
    agents_x --> done
    agents_f --> done
```

Sources: [mobsf/DynamicAnalyzer/views/android/environment.py:563-600]()

---

## Frida Server Setup: `frida_setup()`

[mobsf/DynamicAnalyzer/views/android/environment.py:683-712]()

1. Reads device CPU ABI via `getprop ro.product.cpu.abi`.
2. Maps ABI to a Frida architecture string:

| ABI | Frida arch |
|---|---|
| `armeabi-v7a`, `armeabi` | `arm` |
| `arm64-v8a` | `arm64` |
| `x86` | `x86` |
| `x86_64` | `x86_64` |

3. Calls `fserver.update_frida_server(frida_arch, frida_version)` from `frida_server_download.py` to download the binary to `settings.DWD_DIR` if it does not already exist.
4. Pushes the binary to `/system/fd_server` on the device and sets permissions to `755`.

`run_frida_server()` [mobsf/DynamicAnalyzer/views/android/environment.py:714-734]() starts `/system/fd_server` in a background daemon thread via ADB shell. If it is already running in the process list, the start is skipped.

Sources: [mobsf/DynamicAnalyzer/views/android/environment.py:683-734](), [mobsf/DynamicAnalyzer/views/android/frida_server_download.py:55-80]()

---

## Xposed Setup: `xposed_setup(android_version)`

[mobsf/DynamicAnalyzer/views/android/environment.py:619-681]()

Used only for Android < 5 (KitKat and below). Installs several APKs from `settings.TOOLS_DIR/onDevice/xposed/`:

| Package | Purpose |
|---|---|
| `ClipDump.apk` | Clipboard monitoring agent |
| `Xposed.apk` (< 5) or `XposedInstaller_3.1.5.apk` (≥ 5) | Xposed framework |
| `Droidmon.apk` | API call logging (KitKat only) |
| `JustTrustMe.apk` | SSL pinning bypass |
| `mobi.acpm.sslunpinning_v2_...apk` | Additional SSL unpinning |
| `mobi.acpm.proxyon_v1_...apk` | Proxy enablement |
| `com.devadvance.rootcloak2_...apk` | Root detection cloaking |
| `AndroidBluePill.apk` | Anti-detection |

After installation, the Xposed installer activity is launched. The `dynamic_analyzer()` caller then requires a manual device reboot to activate the framework.

Sources: [mobsf/DynamicAnalyzer/views/android/environment.py:619-681]()

---

## Agent Marker Files: `mobsf_agents_setup(agent)`

[mobsf/DynamicAnalyzer/views/android/environment.py:602-617]()

After agent installation, this method:

1. Calls `create_ca()` to ensure the mitmproxy Root CA exists on the host.
2. Calls `install_mobsf_ca('install')` to push the CA to the device.
3. Writes an agent marker file to `/system/.mobsf-f` (Frida) or `/system/.mobsf-x` (Xposed) containing the agent version string. This file is read by `is_mobsfyied()` on subsequent analyses to detect stale installations.

Sources: [mobsf/DynamicAnalyzer/views/android/environment.py:602-617]()

---

## Root CA Installation: `install_mobsf_ca(action)`

[mobsf/DynamicAnalyzer/views/android/environment.py:199-228]()

Pushes or removes the mitmproxy Root CA certificate so HTTPS traffic can be intercepted.

1. Reads the PEM file path via `get_ca_file()` from `mobsf/DynamicAnalyzer/tools/webproxy.py`.
2. Computes the Android-format CA filename hash from the certificate's subject using OpenSSL's MD5-based subject hash:
   ```
   /system/etc/security/cacerts/{hex_hash}.0
   ```
3. On `action='install'`: pushes the PEM file to the computed path and sets permissions `644`.
4. On `action='remove'`: removes the file via `adb shell rm`.

Sources: [mobsf/DynamicAnalyzer/views/android/environment.py:199-228](), [mobsf/DynamicAnalyzer/tools/webproxy.py:59-77]()

---

## Proxy Configuration

### `configure_proxy(project, request)`

[mobsf/DynamicAnalyzer/views/android/environment.py:191-197]()

Orchestrates the full proxy setup:
1. Installs the MobSF Root CA (`install_mobsf_ca('install')`).
2. Stops any existing httptools instance (`stop_httptools`).
3. Starts httptools in capture mode on `settings.PROXY_PORT` for the given `project` (package name).

### `set_global_proxy(version)`

[mobsf/DynamicAnalyzer/views/android/environment.py:230-250]()

Sets the Android system-wide HTTP proxy via `adb shell settings put global http_proxy`:

| Android Version | Proxy IP Source |
|---|---|
| `< 5` | `get_proxy_ip(self.identifier)` (network-reachable IP) |
| `>= 5` | `settings.PROXY_IP` (direct setting) |

Versions below 4.4 are not supported — only a manual setup warning is logged.

### `unset_global_proxy()`

[mobsf/DynamicAnalyzer/views/android/environment.py:252-275]()

Clears the global proxy by deleting `http_proxy`, `global_http_proxy_host`, and `global_http_proxy_port` settings and resetting to `:0`.

### `enable_adb_reverse_tcp(version)`

[mobsf/DynamicAnalyzer/views/android/environment.py:277-300]()

Android 5+ only. Sets up `adb reverse tcp:{PROXY_PORT} tcp:{PROXY_PORT}` so that the device can reach MobSF's proxy on `localhost` without needing a routable IP. If the stderr contains `error: closed`, it logs a warning suggesting manual proxy configuration.

**Title: Proxy Setup Data Flow**

```mermaid
flowchart LR
    DA["dynamic_analyzer()"]
    configure_proxy["configure_proxy(project, request)"]
    install_ca["install_mobsf_ca('install')"]
    stop_httptools["stop_httptools()"]
    start_proxy["start_proxy(port, project)"]
    enable_tcp["enable_adb_reverse_tcp(version)"]
    set_proxy["set_global_proxy(version)"]
    device["/system/etc/security/cacerts/"]
    httptools["httptools capture process"]
    adb_reverse["adb reverse tcp"]

    DA --> configure_proxy
    configure_proxy --> install_ca
    configure_proxy --> stop_httptools
    configure_proxy --> start_proxy
    DA --> enable_tcp
    DA --> set_proxy
    install_ca --> device
    start_proxy --> httptools
    enable_tcp --> adb_reverse
```

Sources: [mobsf/DynamicAnalyzer/views/android/environment.py:191-300](), [mobsf/DynamicAnalyzer/tools/webproxy.py:40-56]()

---

## Dynamic Analyzer Integration

The `dynamic_analyzer()` view in `mobsf/DynamicAnalyzer/views/android/dynamic_analyzer.py` calls into `Environment` in the following sequence:

**Title: dynamic_analyzer() Environment Setup Call Sequence**

```mermaid
sequenceDiagram
    participant View as "dynamic_analyzer()"
    participant Env as "Environment"
    participant FS as "frida_server_download"

    View->>Env: Environment(identifier)
    View->>Env: connect_n_mount()
    Env-->>View: True / False

    View->>Env: get_android_version()
    Env-->>View: version (float)

    View->>Env: is_mobsfyied(version)
    Env-->>View: True / False

    alt "Not MobSFyed"
        View->>Env: mobsfy_init()
        Env->>FS: update_frida_server(arch, version)
        FS-->>Env: True / False
        Env-->>View: version / False
    end

    View->>Env: dz_cleanup(checksum)
    View->>Env: configure_proxy(package, request)
    View->>Env: enable_adb_reverse_tcp(version)
    View->>Env: set_global_proxy(version)
    View->>Env: install_apk(apk_path, package, reinstall)
    Env-->>View: status, output
```

Sources: [mobsf/DynamicAnalyzer/views/android/dynamic_analyzer.py:119-236](), [mobsf/DynamicAnalyzer/views/android/environment.py:43-734]()

---

## Device Information Methods

These utility methods query device properties and are used throughout the setup and runtime phases:

| Method | ADB Command | Returns |
|---|---|---|
| `get_android_version()` | `getprop ro.build.version.release` | `float` (e.g., `12.0`) |
| `get_android_arch()` | `getprop ro.product.cpu.abi` | `str` (e.g., `arm64-v8a`) |
| `get_android_sdk()` | `getprop ro.build.version.sdk` | `str` (e.g., `'30'`) |
| `get_environment()` | multiple `getprop` calls | `'emulator'`, `'genymotion'`, `'corellium'`, or `''` |

Sources: [mobsf/DynamicAnalyzer/views/android/environment.py:350-408]()

---

## Additional Utility Methods

| Method | Description |
|---|---|
| `dz_cleanup(bin_hash)` | Removes screenshot cache and recreates the screenshots directory for a fresh analysis run. |
| `start_clipmon()` | Starts the `opensecurity.clipdump/.ClipDumper` service for clipboard monitoring (Xposed environments). |
| `screen_shot(outfile)` | Captures a screenshot to `/data/local/screen.png` and pulls it to a local path. |
| `screen_stream()` | Captures and returns a base64-encoded PNG for live screen streaming. |
| `install_apk(apk_path, package, reinstall)` | Installs an APK, optionally uninstalling first, and verifies installation via `pm list packages`. |
| `android_component(bin_hash, comp)` | Reads activities, services, receivers, providers, libraries, or exported activities from the `StaticAnalyzerAndroid` model for the given MD5. |
| `get_device_packages()` | Lists all third-party packages on the device with their APK paths and MD5 checksums. |
| `get_apk(checksum, package)` | Downloads the APK from the device to `settings.UPLD_DIR` for on-device static analysis. |
| `launch_n_capture(package, activity, outfile)` | Launches an activity via `am start` and captures a screenshot after a configurable sleep (`ACTIVITY_TESTER_SLEEP`, default 3s). |
| `run_app(package)` | Launches an app's main launcher activity via `monkey`. |

Sources: [mobsf/DynamicAnalyzer/views/android/environment.py:177-562]()

---

