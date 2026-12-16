<!-- source: DeepWiki mcp.deepwiki.com · repo MobSF/Mobile-Security-Framework-MobSF · page 3 Dynamic Analysis · fetched 2026-11-16 -->

# Dynamic Analysis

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



Dynamic Analysis performs runtime testing of mobile applications through device instrumentation, network traffic interception, and behavioral monitoring. This page documents the runtime analysis framework for Android and iOS platforms.

For static code analysis, see [Static Analysis](#2).

## Architecture Overview

The dynamic analysis subsystem consists of platform-specific execution environments (Android via ADB, iOS via Corellium/SSH), a Frida-based instrumentation layer, and an HTTP proxy for traffic interception.

### Core Components and Classes

```mermaid
graph TB
    subgraph "Entry Points"
        android_dynamic_analysis["android_dynamic_analysis()"]
        dynamic_analyzer["dynamic_analyzer()"]
        ios_dynamic_analyzer["ios_dynamic_analyzer()"]
    end
    
    subgraph "Android Environment - Environment class"
        connect_n_mount["connect_n_mount()"]
        mobsfy_init["mobsfy_init()"]
        install_apk["install_apk()"]
        configure_proxy["configure_proxy()"]
        frida_setup["frida_setup()"]
        xposed_setup["xposed_setup()"]
        adb_command["adb_command()"]
    end
    
    subgraph "Instrumentation Layer"
        FridaAndroid["Frida class (Android)"]
        FridaiOS["Frida class (iOS)"]
        spawn["spawn()"]
        session["session()"]
        get_script["get_script()"]
    end
    
    subgraph "Network Proxy"
        start_proxy["start_proxy()"]
        stop_httptools["stop_httptools()"]
        create_ca["create_ca()"]
        install_mobsf_ca["install_mobsf_ca()"]
    end
    
    subgraph "Testing Operations"
        start_activity["start_activity()"]
        activity_tester["activity_tester()"]
        start_deeplink["start_deeplink()"]
        tls_tests["tls_tests()"]
        collect_logs["collect_logs()"]
        download_data["download_data()"]
    end
    
    android_dynamic_analysis --> connect_n_mount
    dynamic_analyzer --> mobsfy_init
    dynamic_analyzer --> install_apk
    dynamic_analyzer --> configure_proxy
    
    mobsfy_init --> frida_setup
    mobsfy_init --> xposed_setup
    
    configure_proxy --> start_proxy
    configure_proxy --> install_mobsf_ca
    
    FridaAndroid --> spawn
    FridaAndroid --> session
    FridaAndroid --> get_script
    
    FridaiOS --> spawn
    FridaiOS --> session
```

Sources:
- [mobsf/DynamicAnalyzer/views/android/environment.py:43-735]()
- [mobsf/DynamicAnalyzer/views/android/dynamic_analyzer.py:52-347]()
- [mobsf/DynamicAnalyzer/views/android/tests_common.py:1-292]()
- [mobsf/DynamicAnalyzer/tools/webproxy.py]()

## Android Dynamic Analysis

Android dynamic analysis executes applications on Android devices/emulators with runtime instrumentation via Frida (Android 5+) or Xposed (Android 4.x). The subsystem requires ADB connectivity and root access for system-level operations.

### Environment Class and Setup

The `Environment` class [mobsf/DynamicAnalyzer/views/android/environment.py:43-735]() manages device lifecycle, proxy configuration, and instrumentation framework installation.

#### MobSFy Initialization Sequence

```mermaid
sequenceDiagram
    participant DynAnalyzer as "dynamic_analyzer()"
    participant Env as "Environment"
    participant ADB as "ADB Command"
    participant Device as "Android Device"
    participant Proxy as "Web Proxy"
    
    DynAnalyzer->>Env: connect_n_mount()
    Env->>ADB: adb kill-server
    Env->>ADB: adb start-server
    Env->>ADB: adb connect <identifier>
    Env->>ADB: adb root
    Env->>ADB: adb remount
    Env->>Device: system_check()
    
    DynAnalyzer->>Env: is_mobsfyied(version)
    alt Not MobSFyed
        DynAnalyzer->>Env: mobsfy_init()
        alt Android < 5
            Env->>Env: xposed_setup()
            Env->>Device: Install Xposed APKs
            Env->>Device: Install Droidmon, JustTrustMe, etc.
        else Android >= 5
            Env->>Env: frida_setup()
            Env->>Device: Download frida-server binary
            Env->>Device: Push to /system/fd_server
            Env->>Device: chmod 755 /system/fd_server
        end
        Env->>Env: mobsf_agents_setup()
        Env->>Env: create_ca()
        Env->>Env: install_mobsf_ca('install')
        Env->>Device: Push CA cert to /system/etc/security/cacerts/
    end
    
    DynAnalyzer->>Env: configure_proxy(package, request)
    Env->>Proxy: start_proxy(PROXY_PORT, project)
    DynAnalyzer->>Env: set_global_proxy(version)
    DynAnalyzer->>Env: enable_adb_reverse_tcp(version)
    
    DynAnalyzer->>Env: install_apk(apk_path, package, reinstall)
    Env->>Device: adb install -r -t -d <apk>
```

Sources:
- [mobsf/DynamicAnalyzer/views/android/environment.py:82-115]()
- [mobsf/DynamicAnalyzer/views/android/environment.py:585-600]()
- [mobsf/DynamicAnalyzer/views/android/dynamic_analyzer.py:119-236]()

#### Key Environment Methods

| Method | Purpose | Line Reference |
|--------|---------|----------------|
| `connect_n_mount()` | ADB connection, root restart, remount /system | [82-115]() |
| `mobsfy_init()` | Initialize Frida/Xposed based on Android version | [585-600]() |
| `frida_setup()` | Download and install frida-server binary | [683-713]() |
| `xposed_setup()` | Install Xposed framework and modules | [619-682]() |
| `install_mobsf_ca()` | Install MobSF CA certificate to /system | [199-228]() |
| `set_global_proxy()` | Configure device global HTTP proxy | [230-251]() |
| `install_apk()` | Install APK with verification disabled | [131-158]() |
| `adb_command()` | Wrapper for subprocess ADB execution | [159-176]() |
| `is_mobsfyied()` | Check if device has MobSF agents installed | [563-584]() |

Sources:
- [mobsf/DynamicAnalyzer/views/android/environment.py:43-735]()

#### Android Version Detection

The system identifies three runtime environments:

```python
# mobsf/DynamicAnalyzer/views/android/environment.py:350-383
def get_environment(self):
    """Identify the environment."""
    # Checks ro.boot.serialno, ro.serialno, ro.build.user
    # Returns: 'emulator', 'genymotion', 'corellium', or ''
```

For Android < 5.0, Xposed modules are installed:
- ClipDump.apk (clipboard monitoring)
- Droidmon.apk (API monitoring)
- JustTrustMe.apk (SSL pinning bypass)
- RootCloak (root detection bypass)
- SSLUnpinning, ProxyOn, AndroidBluePill

For Android >= 5.0, Frida server is used. The binary is downloaded based on device architecture (arm, arm64, x86, x86_64) and pushed to `/system/fd_server`.

Sources:
- [mobsf/DynamicAnalyzer/views/android/environment.py:350-383]()
- [mobsf/DynamicAnalyzer/views/android/environment.py:619-682]()
- [mobsf/DynamicAnalyzer/views/android/environment.py:683-713]()

### Frida Instrumentation Layer

The `Frida` class manages script injection and process instrumentation for Android applications.

#### Script Loading and Execution

```mermaid
graph TB
    subgraph "Frida Class Methods"
        Frida["Frida class"]
        Frida --> spawn["spawn(package)"]
        Frida --> session["session(package)"]
        Frida --> get_script["get_script(src_type)"]
        Frida --> frida_response["frida_response(message, data)"]
    end
    
    subgraph "Script Types - get_script()"
        default_hooks["default_hooks"]
        auxiliary_hooks["auxiliary_hooks"]
        custom_hooks["custom_hooks"]
    end
    
    subgraph "Default Scripts Location"
        api_monitor["/frida_scripts/android/default/api-monitor.js"]
        ssl_pinning_bypass["/frida_scripts/android/default/ssl-pinning-bypass.js"]
        root_bypass["/frida_scripts/android/default/root-bypass.js"]
        debugger_checks["/frida_scripts/android/default/debugger-checks.js"]
        clipboard_monitor["/frida_scripts/android/default/clipboard-monitor.js"]
    end
    
    subgraph "Auxiliary Scripts Location"
        enum_classes["/frida_scripts/android/auxiliary/enum-classes.js"]
        string_catch["/frida_scripts/android/auxiliary/string-catch.js"]
        string_compare["/frida_scripts/android/auxiliary/string-compare.js"]
        enum_methods["/frida_scripts/android/auxiliary/enum-methods.js"]
        class_pattern["/frida_scripts/android/auxiliary/class-pattern.js"]
        class_trace["/frida_scripts/android/auxiliary/class-trace.js"]
    end
    
    get_script --> default_hooks
    get_script --> auxiliary_hooks
    get_script --> custom_hooks
    
    default_hooks --> api_monitor
    default_hooks --> ssl_pinning_bypass
    default_hooks --> root_bypass
    default_hooks --> debugger_checks
    default_hooks --> clipboard_monitor
    
    auxiliary_hooks --> enum_classes
    auxiliary_hooks --> string_catch
    auxiliary_hooks --> string_compare
    auxiliary_hooks --> enum_methods
    auxiliary_hooks --> class_pattern
    auxiliary_hooks --> class_trace
```

Sources:
- [mobsf/DynamicAnalyzer/views/android/frida_core.py:27-281]()
- [mobsf/DynamicAnalyzer/tools/frida_scripts/android/]()

#### Frida Process Lifecycle

The `spawn()` method launches the application in suspended mode, injects scripts, and resumes execution:

```python
# mobsf/DynamicAnalyzer/views/android/frida_core.py
def spawn(self, package):
    """Spawn and instrument a process."""
    # 1. Get combined script from default + auxiliary + custom
    # 2. device = frida.get_usb_device()
    # 3. pid = device.spawn([package])
    # 4. session = device.attach(pid)
    # 5. script = session.create_script(js_code)
    # 6. script.on('message', self.frida_response)
    # 7. script.load()
    # 8. device.resume(pid)
```

The `session()` method attaches to a running process:

```python
def session(self, package):
    """Attach to a running process."""
    # Similar to spawn but uses device.get_process(package).pid
    # and attaches instead of spawning
```

Message handling via `frida_response()` processes intercepted data and logs to `frida_out.txt`.

Sources:
- [mobsf/DynamicAnalyzer/views/android/frida_core.py:27-281]()

#### Default Script Capabilities

| Script | File | Functionality |
|--------|------|---------------|
| API Monitor | `api-monitor.js` | Hooks sensitive Android APIs (crypto, network, storage) |
| SSL Pinning Bypass | `ssl-pinning-bypass.js` | Disables certificate validation in common libraries |
| Root Detection Bypass | `root-bypass.js` | Hooks root checking methods |
| Debugger Checks | `debugger-checks.js` | Bypasses anti-debugging checks |
| Clipboard Monitor | `clipboard-monitor.js` | Monitors clipboard read/write operations |

Sources:
- [mobsf/DynamicAnalyzer/tools/frida_scripts/android/default/]()

### Testing Operations

Testing functions are exposed through REST endpoints and the web UI. Each operation is protected by `@login_required` and `@permission_required(Permissions.SCAN)` decorators.

#### Core Testing Functions

| Function | Endpoint | Purpose | Implementation |
|----------|----------|---------|----------------|
| `start_activity()` | POST | Launch specific activity and capture screenshot | [mobsf/DynamicAnalyzer/views/android/tests_common.py:53-79]() |
| `start_deeplink()` | POST | Launch app via deeplink URI | [mobsf/DynamicAnalyzer/views/android/tests_common.py:87-105]() |
| `activity_tester()` | POST | Iterate through exported/all activities | [mobsf/DynamicAnalyzer/views/android/tests_common.py:113-168]() |
| `download_data()` | POST | Archive and download /data/data/package/ | [mobsf/DynamicAnalyzer/views/android/tests_common.py:176-205]() |
| `collect_logs()` | POST | Download logcat and dumpsys output | [mobsf/DynamicAnalyzer/views/android/tests_common.py:213-251]() |
| `tls_tests()` | POST | Execute TLS/SSL security tests | [mobsf/DynamicAnalyzer/views/android/tests_common.py:259-291]() |
| `logcat()` | GET/POST | Stream logcat in real-time via SSE | [mobsf/DynamicAnalyzer/views/android/dynamic_analyzer.py:264-304]() |

Sources:
- [mobsf/DynamicAnalyzer/views/android/tests_common.py:1-292]()
- [mobsf/DynamicAnalyzer/views/android/dynamic_analyzer.py:264-304]()

#### Activity Testing Flow

The `activity_tester()` function retrieves activities from `StaticAnalyzerAndroid` model:

```python
# Exported activities test
activities = python_list(static_android_db.EXPORTED_ACTIVITIES)

# All activities test
activities = python_list(static_android_db.ACTIVITIES)

# For each activity:
env.launch_n_capture(package, activity, outfile)
```

The `launch_n_capture()` method [mobsf/DynamicAnalyzer/views/android/environment.py:543-552]() uses:
```python
adb_command(['am', 'start', '-n', package + '/' + activity], shell=True)
# Wait ACTIVITY_TESTER_SLEEP seconds (default: 3)
screen_shot(outfile)
```

Sources:
- [mobsf/DynamicAnalyzer/views/android/tests_common.py:113-168]()
- [mobsf/DynamicAnalyzer/views/android/environment.py:543-552]()

#### Screen Capture Methods

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `screen_shot()` | Single screenshot to file | `adb shell screencap -p`, `adb pull` |
| `screen_stream()` | Base64-encoded stream for UI | `adb shell screencap -p`, `adb cat`, base64 encode |

Both methods write to `/data/local/` on the device, then retrieve the PNG file.

Sources:
- [mobsf/DynamicAnalyzer/views/android/environment.py:309-327]()

#### Data Collection and Cleanup

The `collect_logs()` function performs teardown operations:

```python
# Download logcat filtered by package
logcat = env.adb_command(['logcat', '-d', package + ':V', '*:*'])

# Download dumpsys output
dumpsys = env.adb_command(['dumpsys'], True)

# Stop application
env.adb_command(['am', 'force-stop', package], True)

# Remove global proxy
env.unset_global_proxy()
```

Sources:
- [mobsf/DynamicAnalyzer/views/android/tests_common.py:213-251]()
- [mobsf/DynamicAnalyzer/views/android/environment.py:252-276]()

### Network Traffic Interception

MobSF includes an HTTP/HTTPS proxy for traffic analysis. The proxy is configured during environment setup via `configure_proxy()`.

#### Proxy Architecture

```mermaid
graph LR
    App["Android App"]
    GlobalProxy["Device Global Proxy<br/>settings global http_proxy"]
    ADBReverse["ADB Reverse TCP<br/>tcp:1337 -> tcp:1337"]
    HTTPTools["httptools Proxy<br/>Port 1337"]
    ProxyUI["httptools Web UI<br/>Dashboard"]
    
    App --> GlobalProxy
    GlobalProxy --> ADBReverse
    ADBReverse --> HTTPTools
    HTTPTools --> ProxyUI
    HTTPTools --> Internet["Internet"]
```

Sources:
- [mobsf/DynamicAnalyzer/views/android/environment.py:191-198]()
- [mobsf/DynamicAnalyzer/tools/webproxy.py]()

#### Proxy Configuration Steps

```python
# mobsf/DynamicAnalyzer/views/android/environment.py:191-198
def configure_proxy(self, project, request):
    """HTTPS Proxy."""
    self.install_mobsf_ca('install')  # Push CA cert
    proxy_port = settings.PROXY_PORT  # Default: 1337
    stop_httptools(get_http_tools_url(request))
    start_proxy(proxy_port, project)
```

The `install_mobsf_ca()` method [mobsf/DynamicAnalyzer/views/android/environment.py:199-228]() calculates the CA certificate hash and pushes it to `/system/etc/security/cacerts/{hash}.0`.

For Android 5+, ADB reverse TCP forwards traffic from the device to the host:
```python
# mobsf/DynamicAnalyzer/views/android/environment.py:277-301
def enable_adb_reverse_tcp(self, version):
    tcp = 'tcp:{}'.format(proxy_port)
    subprocess.Popen([get_adb(), '-s', self.identifier, 'reverse', tcp, tcp])
```

Global proxy is set via Android settings:
```python
# mobsf/DynamicAnalyzer/views/android/environment.py:230-251
adb_command(['settings', 'put', 'global', 'http_proxy', 
             '{}:{}'.format(proxy_ip, proxy_port)], True)
```

Sources:
- [mobsf/DynamicAnalyzer/views/android/environment.py:191-301]()
- [mobsf/DynamicAnalyzer/tools/webproxy.py]()

### Device Package Management

The `Environment` class includes methods for managing packages on the connected device:

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `get_device_packages()` | List installed 3rd-party packages with MD5 hashes | `dict[md5] = (package, apk_path)` |
| `get_apk()` | Download APK from device by checksum | `'apk'` or `'apks'` or `False` |
| `get_apk_packages()` | Get APK file paths for a package | `str` (package: path) |
| `download_apk_packages()` | Pull APK(s) from device, handle split APKs | `'apk'` or `'apks'` |

The `get_device_packages()` method [mobsf/DynamicAnalyzer/views/android/environment.py:410-438]() executes:
```bash
adb shell pm list packages -f -3  # Third-party packages only
adb shell md5sum -b <apk_path>
```

This enables on-device static analysis by downloading installed APKs via `trigger_static_analysis()` [mobsf/DynamicAnalyzer/views/android/dynamic_analyzer.py:309-347]().

Sources:
- [mobsf/DynamicAnalyzer/views/android/environment.py:410-505]()
- [mobsf/DynamicAnalyzer/views/android/dynamic_analyzer.py:309-347]()

## iOS Dynamic Analysis

iOS dynamic analysis operates on Corellium virtual devices or jailbroken physical devices via SSH. The system uses Frida for instrumentation and supports iOS-specific monitoring capabilities.

### Corellium Integration

Corellium provides on-demand iOS virtual machines accessible via REST API. MobSF interfaces with Corellium for VM provisioning, app installation, and network capture.

#### Corellium API Operations

```mermaid
graph TB
    subgraph "Corellium API Endpoints"
        authenticate["POST /api/v1/tokens<br/>authenticate()"]
        create_instance["POST /api/v1/instances<br/>create_instance()"]
        list_instances["GET /api/v1/instances<br/>instances()"]
        instance_info["GET /api/v1/instances/{id}<br/>instance_info()"]
        start_instance["POST /api/v1/instances/{id}/start"]
        install_app["POST /api/v1/instances/{id}/apps<br/>install_app()"]
        console_url["GET /api/v1/instances/{id}/console<br/>console_url()"]
        network_capture["GET /api/v1/instances/{id}/agent/v1/pcap<br/>start_stream()"]
    end
    
    subgraph "SSH Operations"
        ssh_jumphost["SSH Jumphost<br/>Port 22"]
        ssh_tunnel["SSH Port Forward<br/>tcp:27042 -> localhost:27042"]
        frida_connection["Frida Connection<br/>frida.get_device_manager()"]
    end
    
    authenticate --> create_instance
    create_instance --> start_instance
    start_instance --> install_app
    start_instance --> console_url
    console_url --> ssh_jumphost
    ssh_jumphost --> ssh_tunnel
    ssh_tunnel --> frida_connection
```

Sources:
- [mobsf/DynamicAnalyzer/views/ios/corellium.py]()
- [mobsf/DynamicAnalyzer/views/ios/frida_core.py:30-321]()

The Corellium integration is managed through several API wrapper functions. The `authenticate()` function obtains a token, `create_instance()` provisions an iOS VM with specified iOS version, and `install_app()` deploys the IPA file.

SSH connectivity is established through Corellium's jumphost. The `console_url()` function returns SSH connection details including host, port, and credentials. Port forwarding enables Frida communication:

```python
# SSH tunnel for Frida server (port 27042)
ssh -L 27042:localhost:27042 <user>@<jumphost> -p <port>
```

Sources:
- [mobsf/DynamicAnalyzer/views/ios/corellium.py]()

### iOS Frida Instrumentation

The iOS `Frida` class [mobsf/DynamicAnalyzer/views/ios/frida_core.py:30-321]() provides similar functionality to Android but with iOS-specific scripts and device management.

#### iOS Script Organization

```mermaid
graph TB
    subgraph "iOS Frida Class"
        Frida_iOS["Frida class"]
        spawn_ios["spawn(bundle_id)"]
        session_ios["session(bundle_id)"]
        get_script_ios["get_script(src_type)"]
        ssh_frida_server["ssh_frida_server()"]
    end
    
    subgraph "Script Categories"
        default_scripts["default_scripts"]
        dump_scripts["dump_scripts"]
        auxiliary_scripts["auxiliary_scripts"]
        custom_scripts["custom_script"]
    end
    
    subgraph "Default Scripts"
        jailbreak_bypass["/ios/default/jailbreak-bypass.js"]
    end
    
    subgraph "Dump Scripts"
        network_dump["/ios/dump/network.js"]
        crypto_dump["/ios/dump/crypto.js"]
        cookies_dump["/ios/dump/cookies.js"]
        file_access["/ios/dump/file-access.js"]
        json_dump["/ios/dump/json.js"]
        sqlite_dump["/ios/dump/sqlite.js"]
        keychain_dump["/ios/dump/keychain.js"]
        text_inputs["/ios/dump/text-inputs.js"]
    end
    
    subgraph "Auxiliary Scripts"
        enum_classes_ios["/ios/auxiliary/enum-classes.js"]
        enum_class_methods["/ios/auxiliary/enum-class-methods.js"]
        string_capture_ios["/ios/auxiliary/string-capture.js"]
        string_compare_ios["/ios/auxiliary/string-compare.js"]
        class_trace_ios["/ios/auxiliary/class-trace.js"]
    end
    
    Frida_iOS --> spawn_ios
    Frida_iOS --> session_ios
    Frida_iOS --> get_script_ios
    
    get_script_ios --> default_scripts
    get_script_ios --> dump_scripts
    get_script_ios --> auxiliary_scripts
    get_script_ios --> custom_scripts
    
    default_scripts --> jailbreak_bypass
    
    dump_scripts --> network_dump
    dump_scripts --> crypto_dump
    dump_scripts --> cookies_dump
    dump_scripts --> file_access
    dump_scripts --> json_dump
    dump_scripts --> sqlite_dump
    dump_scripts --> keychain_dump
    dump_scripts --> text_inputs
    
    auxiliary_scripts --> enum_classes_ios
    auxiliary_scripts --> enum_class_methods
    auxiliary_scripts --> string_capture_ios
    auxiliary_scripts --> string_compare_ios
    auxiliary_scripts --> class_trace_ios
```

Sources:
- [mobsf/DynamicAnalyzer/views/ios/frida_core.py:30-321]()
- [mobsf/DynamicAnalyzer/tools/frida_scripts/ios/]()

#### iOS-Specific Monitoring

The dump scripts intercept iOS-specific APIs:

| Script | Target APIs | Purpose |
|--------|-------------|---------|
| `keychain.js` | `SecItemAdd`, `SecItemCopyMatching`, `SecItemUpdate`, `SecItemDelete` | Monitor keychain operations |
| `network.js` | `NSURLSession`, `NSURLConnection` methods | Track HTTP/HTTPS requests |
| `sqlite.js` | `sqlite3_prepare_v2`, `sqlite3_bind_*` | Log SQL queries and parameters |
| `cookies.js` | `NSHTTPCookieStorage` methods | Monitor cookie read/write |
| `file-access.js` | `NSFileManager` methods | Track filesystem operations |

The `string-compare.js` auxiliary script [mobsf/DynamicAnalyzer/tools/frida_scripts/ios/auxiliary/string-compare.js:1-27]() hooks Objective-C string comparison:

```javascript
// Intercept __NSCFString isEqualToString:
ObjC.classes.__NSCFString['- isEqualToString:'].implementation
// Also hooks NSTaggedPointerString isEqualToString:
```

Sources:
- [mobsf/DynamicAnalyzer/tools/frida_scripts/ios/dump/]()
- [mobsf/DynamicAnalyzer/tools/frida_scripts/ios/auxiliary/string-compare.js:1-27]()

#### Device Connection and Frida Server

For physical devices, Frida server is started via SSH:

```python
# mobsf/DynamicAnalyzer/views/ios/frida_core.py
def ssh_frida_server(self):
    """Start frida-server via SSH."""
    # SSH to device, kill existing frida-server, restart
    # Uses paramiko SSHClient
```

The `spawn()` and `session()` methods use `frida.get_device_manager()` to connect via USB or remote device.

Sources:
- [mobsf/DynamicAnalyzer/views/ios/frida_core.py:30-321]()

### iOS Testing Operations

iOS testing functions follow a similar structure to Android, exposed through REST endpoints.

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `instrument()` | Spawn app with Frida instrumentation | [mobsf/DynamicAnalyzer/views/ios/tests_frida.py]() |
| `live_api()` | Attach to running process | [mobsf/DynamicAnalyzer/views/ios/tests_frida.py]() |
| `list_apps()` | List installed applications | Queries device via SSH |
| `dump_data()` | Download application data directory | SCP transfer from device |
| `screenshot()` | Capture screen via `xcuitest` or `devicectl` | SSH command execution |

iOS-specific capabilities include WebInspector enablement for Safari debugging and data directory extraction via SCP.

Sources:
- [mobsf/DynamicAnalyzer/views/ios/tests_frida.py]()
- [mobsf/DynamicAnalyzer/views/ios/operations.py]()

## Common Features and Capabilities

### Frida Scripting

Both Android and iOS dynamic analysis rely heavily on Frida for instrumentation. The systems provide several types of scripts:

1. **Default Scripts**: Basic instrumentation for common tasks
   - API monitoring
   - Security bypass (SSL pinning, root/jailbreak detection)
   - Debugger detection bypass
   
2. **Auxiliary Scripts**: Additional analysis capabilities
   - Class enumeration
   - Method tracing
   - String monitoring
   - Pattern matching

3. **Custom Scripts**: User-provided JavaScript for specific testing needs

The UI includes a code editor for custom Frida scripts and checkboxes to enable/disable built-in scripts.

Sources:
- [mobsf/DynamicAnalyzer/views/android/frida_core.py:43-96]()
- [mobsf/DynamicAnalyzer/views/ios/frida_core.py:62-119]()
- [mobsf/templates/dynamic_analysis/android/dynamic_analyzer.html:177-247]()

### Security Testing

Dynamic Analysis in MobSF provides several security-focused testing capabilities:

| Security Test | Android | iOS | Description |
|---------------|---------|-----|-------------|
| API Monitoring | ✓ | ✓ | Track sensitive API calls |
| SSL Pinning Bypass | ✓ | ✓ | Bypass certificate pinning |
| Root/Jailbreak Detection Bypass | ✓ | ✓ | Bypass platform security checks |
| TLS/SSL Security Tests | ✓ | - | Test network security configurations |
| Runtime Cryptography Analysis | ✓ | ✓ | Monitor cryptographic operations |
| Deeplink Testing | ✓ | - | Test URL scheme handling |
| File System Access Monitoring | ✓ | ✓ | Track file operations |
| Data Storage Analysis | ✓ | ✓ | Examine stored data |

These tests help identify security vulnerabilities that may not be apparent in static analysis.

Sources:
- [mobsf/DynamicAnalyzer/views/android/tests_common.py:209-291]()
- [mobsf/templates/dynamic_analysis/android/dynamic_analyzer.html:177-202]()
- [mobsf/templates/dynamic_analysis/ios/dynamic_analyzer.html:167-231]()

## Integration with Static Analysis

Dynamic Analysis complements Static Analysis in MobSF, providing runtime verification of potential issues identified in static code review. The system allows:

1. Triggering static analysis from dynamic analysis (downloading APK from device)
2. Cross-referencing dynamic findings with static analysis results
3. Combining both approaches in a comprehensive security assessment

This integration provides a more complete view of application security by examining both code and runtime behavior.

Sources:
- [mobsf/DynamicAnalyzer/views/android/dynamic_analyzer.py:307-347]()

## Conclusion

MobSF's Dynamic Analysis provides a comprehensive framework for testing mobile applications at runtime, enabling security assessments that go beyond static code analysis. By supporting both Android and iOS platforms with platform-specific features and a common set of security testing capabilities, it offers a powerful tool for identifying security vulnerabilities in mobile applications.

The combination of device environment setup, Frida instrumentation, and specialized testing features creates a flexible system that can adapt to various testing requirements and application types.

---

