<!-- source: DeepWiki mcp.deepwiki.com · repo MobSF/Mobile-Security-Framework-MobSF · extra page Frida Instrumentation (iOS) · fetched 2026-11-16 -->

# Frida Instrumentation (iOS)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mobsf/DynamicAnalyzer/tools/frida_scripts/android/auxiliary/string_compare.js](mobsf/DynamicAnalyzer/tools/frida_scripts/android/auxiliary/string_compare.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/android/default/debugger_check_bypass.js](mobsf/DynamicAnalyzer/tools/frida_scripts/android/default/debugger_check_bypass.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/android/default/root_bypass.js](mobsf/DynamicAnalyzer/tools/frida_scripts/android/default/root_bypass.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/android/others/helper-convert.js](mobsf/DynamicAnalyzer/tools/frida_scripts/android/others/helper-convert.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/android/others/helper-jni-hook-by-address.js](mobsf/DynamicAnalyzer/tools/frida_scripts/android/others/helper-jni-hook-by-address.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/android/others/helper-trace-jni.js](mobsf/DynamicAnalyzer/tools/frida_scripts/android/others/helper-trace-jni.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/android/others/hook-logging.js](mobsf/DynamicAnalyzer/tools/frida_scripts/android/others/hook-logging.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/android/others/trace-file.js](mobsf/DynamicAnalyzer/tools/frida_scripts/android/others/trace-file.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/ios/default/jailbreak_bypass.js](mobsf/DynamicAnalyzer/tools/frida_scripts/ios/default/jailbreak_bypass.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/ios/dump/data-dir.js](mobsf/DynamicAnalyzer/tools/frida_scripts/ios/dump/data-dir.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/ios/dump/nsuserdefaults.js](mobsf/DynamicAnalyzer/tools/frida_scripts/ios/dump/nsuserdefaults.js)
- [mobsf/DynamicAnalyzer/tools/frida_scripts/ios/others/ui-enable-webinspector.js](mobsf/DynamicAnalyzer/tools/frida_scripts/ios/others/ui-enable-webinspector.js)
- [mobsf/DynamicAnalyzer/views/android/frida_core.py](mobsf/DynamicAnalyzer/views/android/frida_core.py)
- [mobsf/DynamicAnalyzer/views/android/tests_frida.py](mobsf/DynamicAnalyzer/views/android/tests_frida.py)
- [mobsf/DynamicAnalyzer/views/ios/frida_core.py](mobsf/DynamicAnalyzer/views/ios/frida_core.py)
- [mobsf/DynamicAnalyzer/views/ios/tests_frida.py](mobsf/DynamicAnalyzer/views/ios/tests_frida.py)
- [mobsf/templates/dynamic_analysis/android/dynamic_analyzer.html](mobsf/templates/dynamic_analysis/android/dynamic_analyzer.html)
- [mobsf/templates/dynamic_analysis/ios/dynamic_analyzer.html](mobsf/templates/dynamic_analysis/ios/dynamic_analyzer.html)
- [scripts/entrypoint.sh](scripts/entrypoint.sh)

</details>



This page documents the iOS Frida instrumentation subsystem: the `Frida` class in `mobsf/DynamicAnalyzer/views/ios/frida_core.py`, the SSH tunnel mechanism for reaching Corellium-hosted Frida servers, the bundled script categories, and how `frida_response` routes messages to output files.

For Android Frida instrumentation, see [3.1.2](#3.1.2). For the Corellium API classes that provide the SSH connection string used here, see [3.2.1](#3.2.1). For the overall iOS dynamic analysis flow, see [3.2](#3.2).

---

## Overview

iOS dynamic analysis in MobSF runs against Corellium virtual devices. Because the Frida server inside a Corellium VM is not directly reachable from the host, the iOS `Frida` class sets up an SSH tunnel through the Corellium bastion host before attaching. The instrumentation entry point is the `ios_instrument` view in `mobsf/DynamicAnalyzer/views/ios/tests_frida.py`.

**Instrumentation flow diagram**

```mermaid
sequenceDiagram
    participant "Browser (dynamic_analyzer.html)" as UI
    participant "ios_instrument (tests_frida.py)" as View
    participant "CorelliumInstanceAPI" as CAPI
    participant "Frida (frida_core.py)" as FCore
    participant "ssh_jumphost_port_forward (corellium_ssh.py)" as SSH
    participant "frida.get_remote_device()" as FridaLib

    UI->>View: "POST /ios_instrument (action, bundle_id, instance_id, hooks, code)"
    View->>CAPI: "get_ssh_connection_string(instance_id)"
    CAPI-->>View: "ssh_string"
    View->>FCore: "Frida(ssh_string, hash, bundle_id, defaults, dump, auxiliary, extras, code)"
    View->>FCore: "spawn() or session(pid, bundle_id)"
    FCore->>FridaLib: "get_remote_device().spawn([bundle_id])"
    alt "ServerNotRunningError"
        FCore->>SSH: "ssh_jumphost_port_forward(ssh_string) [Thread]"
        FCore->>FridaLib: "retry get_remote_device().spawn()"
    end
    FCore->>FridaLib: "device.attach(_PID)"
    FCore->>FridaLib: "session.create_script(get_script())"
    FridaLib-->>FCore: "frida_response(message, data) [callback]"
```

Sources: [mobsf/DynamicAnalyzer/views/ios/tests_frida.py:41-122](), [mobsf/DynamicAnalyzer/views/ios/frida_core.py:178-254]()

---

## The `Frida` Class

**File:** `mobsf/DynamicAnalyzer/views/ios/frida_core.py`

### Constructor

```
Frida(ssh_string, app_hash, bundle_id, defaults, dump, auxiliary, extras, code)
```

| Parameter | Type | Purpose |
|---|---|---|
| `ssh_string` | `str` | SSH connection string from `CorelliumInstanceAPI.get_ssh_connection_string()` |
| `app_hash` | `str` | MD5 hash of the IPA; used as the upload directory name |
| `bundle_id` | `str` | iOS bundle identifier (e.g. `com.example.app`) |
| `defaults` | `list[str]` | Script stems to load from the `default/` directory |
| `dump` | `list[str]` | Script stems to load from the `dump/` directory |
| `auxiliary` | `list[str]` | Inline-generated auxiliary hook identifiers |
| `extras` | `dict` | Parameters for auxiliary scripts (e.g. `class_name`, `class_search`, `method_search`, `class_trace`) |
| `code` | `str` | Custom Frida JavaScript from the code editor |

The constructor sets up paths for output files relative to `settings.UPLD_DIR / hash`:

| Attribute | File | Purpose |
|---|---|---|
| `frida_log` | `mobsf_frida_out.txt` | General Frida log (shown in UI) |
| `dump_file` | `mobsf_dump_file.txt` | Data dumped by trace scripts (`[MBSFDUMP]` prefix) |
| `container_file` | `mobsf_app_container_path.txt` | App container path from RPC `get_container()` |

Sources: [mobsf/DynamicAnalyzer/views/ios/frida_core.py:32-63]()

### Key Methods

| Method | Description |
|---|---|
| `get_scripts(script_type, selected_scripts)` | Reads `.js` files from `frida_scripts/ios/{script_type}/`, returning matching file contents |
| `get_auxiliary()` | Generates inline Frida script strings for selected auxiliary actions |
| `get_script(nolog=False)` | Assembles the final combined script from all categories |
| `frida_ssh_forward()` | Launches `ssh_jumphost_port_forward` in a daemon thread |
| `spawn()` | Calls `frida.get_remote_device().spawn([bundle_id])`; falls back to SSH tunnel on `ServerNotRunningError` |
| `session(pid, bundle_id)` | Attaches to `_PID`, creates and loads the combined script, runs the session loop |
| `ps()` | Calls `frida.get_remote_device().enumerate_applications()` to list running PIDs |
| `api_handler(api)` | Invokes RPC exports (`get_container`, `getLoadedClasses`, `getMethods`, `getImplementations`) |
| `clean_up()` | Deletes `frida_log`, `dump_file`, and `container_file` before a fresh spawn |
| `write_log(file_path, data)` | Appends `data` to a file in UTF-8 with error replacement |

Sources: [mobsf/DynamicAnalyzer/views/ios/frida_core.py:65-339]()

---

## SSH Tunnel and Port Forwarding

Corellium instances expose the Frida server only over SSH. The `frida_ssh_forward()` method wraps `ssh_jumphost_port_forward` from `mobsf/DynamicAnalyzer/views/ios/corellium_ssh.py` in a daemon thread with a 3-second startup delay.

**When it triggers:** Inside `spawn()`, if `frida.get_remote_device().spawn()` raises `frida.ServerNotRunningError`, the method calls `frida_ssh_forward()` and retries the spawn. Similarly in `ps()`, if the initial device call fails, the SSH tunnel is established before retrying.

```mermaid
flowchart TD
    A["spawn() called"] --> B["frida.get_remote_device().spawn(bundle_id)"]
    B --> C{"Success?"}
    C -- "Yes" --> D["_PID set"]
    C -- "ServerNotRunningError" --> E["frida_ssh_forward() [Thread]"]
    E --> F["sleep(3)"]
    F --> G["retry: frida.get_remote_device().spawn()"]
    G --> D
    D --> H["session(None, None) [Thread]"]
    H --> I["device.attach(_PID)"]
    I --> J["session.create_script(get_script())"]
    J --> K["script.on('message', frida_response)"]
    K --> L["script.load()"]
    L --> M["api_handler(script.exports_sync)"]
    M --> N["sys.stdin.read() — blocks until report generation"]
    N --> O["script.unload(); session.detach()"]
```

Sources: [mobsf/DynamicAnalyzer/views/ios/frida_core.py:163-254]()

---

## Script Assembly Pipeline

`get_script()` combines four categories in order, wrapped in an `rpc.exports` block and a 1-second `setTimeout`.

**Script assembly diagram**

```mermaid
flowchart LR
    subgraph "get_script() assembly"
        code["self.code (custom editor)"]
        default_scripts["get_scripts('default', self.defaults)"]
        dump_scripts["get_scripts('dump', self.dump)"]
        rpc_scripts["get_scripts('rpc', ['*'])"]
        aux_scripts["get_auxiliary()"]
        bridge["bridge_loader.inject_bridge_support(final, 'objc')"]
    end

    code --> combined["combined = join all scripts"]
    default_scripts --> combined
    dump_scripts --> combined
    aux_scripts --> combined
    rpc_scripts --> rpc_block["rpc.exports = { ... }"]
    rpc_block --> final["final = rpc_block + setTimeout(combined, 1000)"]
    combined --> final
    final --> bridge --> output["script string returned"]
```

The bridge injection (`inject_bridge_support` with `'objc'`) is only applied when Frida 17.0.0+ is detected via `get_bridge_loader().is_required_and_available()`. This differs from Android, which passes `'java'` to the same bridge loader.

Sources: [mobsf/DynamicAnalyzer/views/ios/frida_core.py:108-138]()

---

## Script Categories and Bundled Scripts

Scripts are stored under `mobsf/DynamicAnalyzer/tools/frida_scripts/ios/` and organized into subdirectories by category.

### Default Scripts (`default/`)

Loaded when the stem name appears in `self.defaults`. The UI exposes one default script:

| UI Label | Script Stem | File |
|---|---|---|
| Jailbreak Detection Bypass | `jailbreak_bypass` | `default/jailbreak_bypass.js` |

`jailbreak_bypass.js` hooks `stat64`, `stat` in `libSystem.B.dylib`, resolves all Objective-C methods with `*jail*` in their name via `ApiResolver('objc')`, intercepts `fileExistsAtPath` and `canOpenURL`, and replaces return values to prevent common jailbreak checks from succeeding.

Sources: [mobsf/DynamicAnalyzer/tools/frida_scripts/ios/default/jailbreak_bypass.js:1-219]()

### Dump (Trace) Scripts (`dump/`)

Each script prefixes its output with `[MBSFDUMP]`, causing `frida_response` to route it to `mobsf_dump_file.txt` rather than the general Frida log.

| UI Label | Script Stem | What It Captures |
|---|---|---|
| Network | `network` | Network calls |
| Crypto | `crypto` | Cryptographic operations |
| Cookies | `cookies` | HTTP cookie access |
| File Access | `file-access` | File system reads/writes |
| Json Data | `json` | JSON serialization/deserialization |
| Sqlite Query | `sqlite` | SQLite database queries |
| Data Directory | `data-dir` | File paths + `NSFileProtectionKey` values for app home directory |
| Keychain | `keychain` | Keychain read/write operations |
| NSLog | `nslog` | `NSLog` output |
| Text Inputs | `text-inputs` | Text field values |
| URL Credential Storage | `nsurlcredentialstorage` | `NSURLCredentialStorage` access |
| User Defaults | `nsuserdefaults` | All keys/values from `NSUserDefaults` |
| Pasteboard | `pasteboard` | `UIPasteboard` access |

`data-dir.js` enumerates `NSFileManager` contents of the app home directory via `NSProcessInfo.processInfo().environment()["HOME"]` and reports the `NSFileProtectionKey` attribute for each file.

`nsuserdefaults.js` reads the full `dictionaryRepresentation()` of the default `NSUserDefaults` store and sends it as a JSON object.

Sources: [mobsf/DynamicAnalyzer/tools/frida_scripts/ios/dump/data-dir.js:1-65](), [mobsf/DynamicAnalyzer/tools/frida_scripts/ios/dump/nsuserdefaults.js:1-35]()

### RPC Scripts (`rpc/`)

All files in `rpc/` are loaded unconditionally (`['*']`). These define the `rpc.exports` object that `api_handler` calls via `script.exports_sync`. The `get_container()` RPC export retrieves the app's sandbox container path, written to `mobsf_app_container_path.txt`.

Sources: [mobsf/DynamicAnalyzer/views/ios/frida_core.py:65-78](), [mobsf/DynamicAnalyzer/views/ios/frida_core.py:279-325]()

### Auxiliary Scripts (inline-generated)

Auxiliary scripts are generated as strings by functions imported from `mobsf/DynamicAnalyzer/views/ios/frida_auxiliary_scripts.py`. They do not correspond to `.js` files on disk.

| UI Label | `auxiliary` Value | Generator Function | `extras` Key Required |
|---|---|---|---|
| Enumerate Classes | `enum_class` | `get_loaded_classes()` | — |
| Enumerate Classes & Methods | `enum_class_methods` | `get_loaded_classes_methods()` | — |
| Capture Strings | `string_capture` | `string_capture()` | — |
| Capture String Comparisons | `string_compare` | `string_compare()` | — |
| Enumerate Class Methods | `enum_methods` | `get_methods(class_name)` | `class_name` |
| Search Class Pattern | `search_class` | `class_pattern(class_search)` | `class_search` |
| Find Classes with Specific Method | `search_method` | `classes_with_method(method_search)` | `method_search` |
| Trace Class Methods | `trace_class` | `class_trace(class_trace)` | `class_trace` |

Sources: [mobsf/DynamicAnalyzer/views/ios/frida_core.py:80-106]()

---

## `frida_response` Callback

The `frida_response` method is registered as the Frida `message` event handler. It routes output to different files based on message prefixes.

**Message routing diagram**

```mermaid
flowchart TD
    msg["message from Frida script (frida_response)"]
    msg --> check_payload{"'payload' in message?"}
    check_payload -- "No" --> log_error["logger.error('[Frida] ...')"]
    check_payload -- "Yes" --> get_msg["msg = message['payload']"]
    get_msg --> check_dump{"'[MBSFDUMP]' in msg?"}
    check_dump -- "Yes" --> write_dump["write_log(dump_file, msg)"]
    check_dump -- "No" --> check_jb{"msg.startswith('[Jailbreak Detection Bypass]')?"}
    check_jb -- "Yes" --> write_frida1["write_log(frida_log, msg)"]
    check_jb -- "No" --> check_aux{"msg.startswith('[AUXILIARY]')?"}
    check_aux -- "Yes" --> reformat["replace '[AUXILIARY]' with '[*]'"]
    reformat --> write_frida2["write_log(frida_log, msg)"]
    check_aux -- "No" --> debug_log["logger.debug('[Frida] ...')"]
    debug_log --> write_frida3["write_log(frida_log, msg)"]
```

| Prefix | Destination File | Notes |
|---|---|---|
| `[MBSFDUMP]` | `mobsf_dump_file.txt` | All dump/trace scripts use this prefix |
| `[Jailbreak Detection Bypass]` | `mobsf_frida_out.txt` | From `jailbreak_bypass.js` |
| `[AUXILIARY]` | `mobsf_frida_out.txt` | Reformatted to `[*]` before writing |
| (anything else) | `mobsf_frida_out.txt` | Also logged at DEBUG level |
| (no payload) | — | Logged at ERROR level only |

Sources: [mobsf/DynamicAnalyzer/views/ios/frida_core.py:140-161]()

---

## `ios_instrument` View

**File:** `mobsf/DynamicAnalyzer/views/ios/tests_frida.py`

The `ios_instrument` view handles `POST /ios_instrument`. It is the HTTP entry point for all Frida actions from the iOS dynamic analyzer UI.

| POST Parameter | Description |
|---|---|
| `frida_action` | `spawn`, `session`, `ps`, or `get` |
| `instance_id` | Corellium instance ID |
| `bundle_id` | App bundle identifier |
| `hash` | MD5 hash of the IPA |
| `default_hooks` | Comma-separated default script stems |
| `dump_hooks` | Comma-separated dump script stems |
| `auxiliary_hooks` | Comma-separated auxiliary identifiers |
| `frida_code` | Custom JavaScript from code editor |
| `pid` | (Optional) PID for attach action |
| `new_bundle_id` | (Optional) Bundle ID for attach-to-different-process |
| `class_name`, `class_search`, `method_search`, `class_trace` | (Optional) extras for auxiliary scripts |

Actions:

| `frida_action` | Behavior |
|---|---|
| `spawn` | Calls `Frida.spawn()`, then starts `Frida.session(None, None)` in a daemon thread |
| `session` | Starts `Frida.session(None, None)` in a daemon thread (no re-spawn) |
| `ps` | Calls `Frida.ps()` synchronously, returns process list |
| `get` | Calls `Frida.get_script(nolog=True)` and returns the assembled script text |

When `pid` is provided, `session()` is passed `(int(pid), new_bundle_id)` to attach to a different process.

Sources: [mobsf/DynamicAnalyzer/views/ios/tests_frida.py:41-122]()

---

## UI Integration

The iOS dynamic analyzer template at `mobsf/templates/dynamic_analysis/ios/dynamic_analyzer.html` renders the Frida control panel in the center column.

**Script selection panels:**

| Panel | HTML name attribute | Maps to constructor argument |
|---|---|---|
| Default Frida Scripts | `default_hooks` | `defaults` |
| Trace Frida Scripts | `dump_hooks` | `dump` |
| Auxiliary Frida Scripts | `auxiliary` | `auxiliary` |

**Instrumentation buttons:**

| Button ID | Action sent | Description |
|---|---|---|
| `#run` | `spawn` | Run button (app install + spawn) |
| `#frida_spawn` | `spawn` | Spawn & Inject |
| `#frida_session` | `session` | Re-inject into existing session |
| `#frida_attach` | `ps` + modal | Opens process list, then attaches |

The **Frida Logs** section polls `{% url 'frida_logs' %}?hash={{ hash }}&stream=1` every 3 seconds via `setInterval` and renders the contents of `mobsf_frida_out.txt` into the `#frida-logs` `<pre>` element.

The **Frida Code Editor** uses CodeMirror with JavaScript mode and JSHint linting. The editor content is saved to `sessionStorage` under the key `"code"` and restored on page load. The "Available Scripts" `<select>` is populated by calling `{% url 'list_frida_scripts' %}` with `device: 'ios'`.

Sources: [mobsf/templates/dynamic_analysis/ios/dynamic_analyzer.html:173-298](), [mobsf/templates/dynamic_analysis/ios/dynamic_analyzer.html:783-806]()

---

## Differences from Android Frida Instrumentation

| Aspect | iOS (`frida_core.py`) | Android (`frida_core.py`) |
|---|---|---|
| Device target | `frida.get_remote_device()` | `frida.get_device(get_device(), FRIDA_TIMEOUT)` |
| SSH tunnel | Required for Corellium; `frida_ssh_forward()` on `ServerNotRunningError` | Not applicable |
| Script categories | `default`, `dump`, `rpc`, auxiliary | `default`, `rpc`, auxiliary (no `dump` category) |
| Bridge type | `'objc'` | `'java'` |
| Output files | `frida_log`, `dump_file`, `container_file` | `frida_log`, `api_mon`, `deps`, `clipboard` |
| API monitor | Not present | `mobsf_api_monitor.txt` + Live API Monitor page |
| Constructor `ssh_string` param | Required | Not present |

Sources: [mobsf/DynamicAnalyzer/views/ios/frida_core.py:32-63](), [mobsf/DynamicAnalyzer/views/android/frida_core.py:30-46]()

---

