<!-- source: DeepWiki mcp.deepwiki.com · repo MobSF/Mobile-Security-Framework-MobSF · extra page Frida Instrumentation (Android) · fetched 2026-11-16 -->

# Frida Instrumentation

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



This document describes iOS-specific Frida instrumentation capabilities in MobSF's dynamic analysis framework. It covers script organization, instrumentation modes, built-in security bypass scripts, auxiliary hooks for runtime analysis, and RPC-based dynamic class/method inspection. For Android Frida instrumentation, see [3.1.2](#3.1.2). For iOS Corellium integration and device management, see [3.2.1](#3.2.1).

## Overview

MobSF uses Frida to perform runtime instrumentation of iOS applications during dynamic analysis. The `Frida` class orchestrates script injection, manages the Frida session lifecycle, and handles communication with the Frida server running on the iOS device (physical jailbroken device or Corellium VM). The system supports multiple instrumentation modes and provides a library of pre-built scripts for jailbreak detection bypass, data dumping, and method tracing.

Sources: [mobsf/DynamicAnalyzer/views/ios/frida_core.py:1-340]()

## Architecture

```mermaid
graph TB
    subgraph "Web UI"
        UI["dynamic_analyzer.html<br/>Script Selection UI"]
    end
    
    subgraph "API Layer"
        API["ios_instrument()<br/>tests_frida.py:41-122"]
    end
    
    subgraph "Frida Core"
        FC["Frida Class<br/>frida_core.py:32-340"]
        
        FC --> spawn["spawn()<br/>Spawn app with PID"]
        FC --> session["session(pid, bundle_id)<br/>Attach to existing process"]
        FC --> ps["ps()<br/>Enumerate processes"]
        FC --> get_script["get_script()<br/>Assemble final script"]
        FC --> api_handler["api_handler(api)<br/>Call RPC functions"]
    end
    
    subgraph "Script Organization"
        default["default/<br/>jailbreak_bypass.js"]
        dump["dump/<br/>data-dir.js<br/>nsuserdefaults.js<br/>crypto.js, etc."]
        auxiliary["Auxiliary Scripts<br/>Generated in Python"]
        rpc["rpc/<br/>RPC export functions"]
        custom["Custom Code<br/>User-defined JS"]
    end
    
    subgraph "Frida Server"
        FServer["frida-server<br/>iOS Device/VM"]
        Device["get_remote_device()<br/>frida.get_remote_device()"]
    end
    
    subgraph "Output Files"
        frida_log["mobsf_frida_out.txt"]
        dump_file["mobsf_dump_file.txt"]
        container_file["mobsf_app_container_path.txt"]
        rpc_classes["mobsf_rpc_classes.txt"]
        rpc_methods["mobsf_rpc_methods.txt"]
    end
    
    UI --> API
    API --> FC
    
    get_script --> default
    get_script --> dump
    get_script --> auxiliary
    get_script --> rpc
    get_script --> custom
    
    spawn --> Device
    session --> Device
    ps --> Device
    Device --> FServer
    
    FC --> frida_log
    FC --> dump_file
    FC --> container_file
    api_handler --> rpc_classes
    api_handler --> rpc_methods
    
    style FC fill:#f9f9f9
    style get_script fill:#e8f4f8
```

**Diagram: iOS Frida Instrumentation Architecture**

The `Frida` class is initialized with connection parameters, bundle ID, and script selections. The `get_script()` method assembles the final JavaScript by combining default scripts, dump scripts, auxiliary scripts, RPC exports, and custom code. The assembled script is injected via `spawn()` (new app instance) or `session()` (existing process). Responses are handled by `frida_response()` which writes to output files based on message prefixes.

Sources: [mobsf/DynamicAnalyzer/views/ios/frida_core.py:32-340](), [mobsf/DynamicAnalyzer/views/ios/tests_frida.py:41-122]()

## Script Organization

Frida scripts are organized in the directory structure `TOOLS_DIR/frida_scripts/ios/` with the following subdirectories:

| Directory | Purpose | Selection Method |
|-----------|---------|------------------|
| `default/` | Built-in security bypass scripts (jailbreak detection) | Checkbox selection: `default_hooks` |
| `dump/` | Data extraction scripts (cookies, keychain, NSUserDefaults, etc.) | Checkbox selection: `dump_hooks` |
| `rpc/` | RPC function exports for dynamic class/method inspection | Automatically included (wildcard `*`) |
| N/A | Auxiliary scripts | Generated dynamically in Python based on `auxiliary_hooks` |
| N/A | Custom code | User-provided JavaScript from code editor |

The `get_scripts()` method loads scripts from disk:

```mermaid
graph LR
    A["get_scripts(script_type, selected_scripts)"] --> B["Iterate frida_dir/script_type/*.js"]
    B --> C{Selected?}
    C -->|Yes| D["Read script content"]
    C -->|No| E["Skip"]
    D --> F["Append to combined_script[]"]
    F --> G["Return header + combined_script"]
```

**Diagram: Script Loading Logic**

Sources: [mobsf/DynamicAnalyzer/views/ios/frida_core.py:65-78]()

## Instrumentation Modes

MobSF supports three instrumentation modes:

### Spawn Mode

Spawns a new instance of the target application and injects scripts immediately:

```mermaid
sequenceDiagram
    participant UI as Web UI
    participant API as ios_instrument()
    participant Frida as Frida.spawn()
    participant Device as frida.get_remote_device()
    participant App as iOS App
    
    UI->>API: POST frida_action=spawn
    API->>Frida: spawn()
    Frida->>Frida: clean_up()
    Frida->>Device: spawn([bundle_id])
    Device-->>Frida: PID
    Note over Frida: Store in global _PID
    Frida->>API: Return
    API->>Frida: session(None, None)
    Frida->>Device: attach(_PID)
    Device-->>Frida: session
    Frida->>Frida: create_script(get_script())
    Frida->>App: Inject & load script
```

**Diagram: Spawn Mode Execution Flow**

Sources: [mobsf/DynamicAnalyzer/views/ios/frida_core.py:178-209](), [mobsf/DynamicAnalyzer/views/ios/tests_frida.py:98-100]()

### Session Mode

Attaches to an already running process (frontmost app or existing spawn):

```mermaid
graph TD
    A["session(pid, bundle_id)"] --> B{pid provided?}
    B -->|Yes| C["Use provided pid and bundle_id"]
    B -->|No| D["Get frontmost app"]
    D --> E{Frontmost != _PID?}
    E -->|Yes| F["Update _PID to frontmost.pid"]
    E -->|No| G["Keep current _PID"]
    C --> H["device.attach(_PID)"]
    F --> H
    G --> H
    H --> I{Attach failed?}
    I -->|Yes| J["spawn() again"]
    J --> K["device.attach(_PID)"]
    I -->|No| L["create_script()"]
    K --> L
    L --> M["script.on('message', frida_response)"]
    M --> N["script.load()"]
    N --> O["device.resume(_PID)"]
    O --> P["api_handler(script.exports_sync)"]
```

**Diagram: Session Mode Logic Flow**

Sources: [mobsf/DynamicAnalyzer/views/ios/frida_core.py:210-254]()

### Process Enumeration

The `ps()` method enumerates running applications for attachment:

```mermaid
graph LR
    A["ps()"] --> B["device.enumerate_applications(scope='minimal')"]
    B --> C{ServerNotRunning?}
    C -->|Yes| D["frida_ssh_forward()"]
    D --> E["Retry enumerate"]
    C -->|No| F["Iterate processes"]
    E --> F
    F --> G["Filter PID != 0"]
    G --> H["Return list of<br/>{pid, name, identifier}"]
```

**Diagram: Process Enumeration Flow**

Sources: [mobsf/DynamicAnalyzer/views/ios/frida_core.py:256-277]()

## Script Assembly and Injection

The `get_script()` method assembles the final JavaScript code:

```mermaid
graph TD
    A["get_script()"] --> B["Initialize rpc_list, scripts[]"]
    B --> C["Append self.code (custom)"]
    C --> D["Extend get_scripts('default', self.defaults)"]
    D --> E["Extend get_scripts('dump', self.dump)"]
    E --> F["Extend get_scripts('rpc', ['*'])"]
    F --> G["Extend get_auxiliary()"]
    G --> H["Assemble RPC exports string"]
    H --> I["Combine all scripts"]
    I --> J{Bridge loader available?}
    J -->|Yes| K["inject_bridge_support(final, 'objc')"]
    J -->|No| L["Use final as-is"]
    K --> M["Return final script"]
    L --> M
```

**Diagram: Script Assembly Process**

The final script structure:
```javascript
rpc.exports = {
  getLoadedClasses: function() { ... },
  getMethods: function() { ... },
  // ... other RPC functions
};

setTimeout(function() {
  // Custom code
  // Default scripts
  // Dump scripts
  // Auxiliary scripts
}, 1000)
```

Sources: [mobsf/DynamicAnalyzer/views/ios/frida_core.py:108-138](), [mobsf/DynamicAnalyzer/views/common/frida.py]()

## Default Scripts

### Jailbreak Detection Bypass

The primary default script is `jailbreak_bypass.js`, which hooks multiple jailbreak detection mechanisms:

| Hook Type | Implementation | Description |
|-----------|----------------|-------------|
| Native `stat64` | Intercepts `libSystem.B.dylib!stat64` | Returns `-1` for jailbreak-related paths |
| Native `stat` | Intercepts `libSystem.B.dylib!stat` | Returns `-1` for jailbreak-related paths |
| ObjC pattern | Enumerates `*[* *jail**]` | Replaces return value with `0x0` |
| File existence | Enumerates `*[* fileExistsAtPath*]` | Returns `0x0` for jailbreak paths |
| URL scheme | Enumerates `*[* canOpenURL*]` | Returns `0x0` for `cydia://` URLs |

**Protected Paths:**
The script maintains a comprehensive list of jailbreak-related paths including:
- `/Applications/Cydia.app`
- `/bin/bash`, `/bin/su`
- `/usr/sbin/frida-server`
- `/Library/MobileSubstrate/MobileSubstrate.dylib`
- `/private/var/lib/cydia`
- And 80+ additional paths

Sources: [mobsf/DynamicAnalyzer/tools/frida_scripts/ios/default/jailbreak_bypass.js:1-220]()

## Dump Scripts

Dump scripts extract sensitive data from the running application and write to `mobsf_dump_file.txt` with the prefix `[MBSFDUMP]`:

### Data Directory Dumping

`data-dir.js` lists files in the app's home directory with their data protection keys:

```javascript
function getDataProtectionKeysForAllPaths() {
    // Lists NSFileProtectionKey for all files
    // Returns: [{path: "...", fileProtectionKey: "..."}]
}
```

Output format: `{'[MBSFDUMP] datadir': [{path: "...", fileProtectionKey: "..."}, ...]}`

Sources: [mobsf/DynamicAnalyzer/tools/frida_scripts/ios/dump/data-dir.js:1-139]()

### NSUserDefaults Dumping

`nsuserdefaults.js` extracts application preferences:

```javascript
function ns_userdefaults() {
    var NSUserDefaults = ObjC.classes.NSUserDefaults;
    var NSDictionary = NSUserDefaults.alloc().init().dictionaryRepresentation();
    send(JSON.stringify({'[MBSFDUMP] nsuserdefaults': convertNsDictionaryToJson(NSDictionary)}));
}
```

Sources: [mobsf/DynamicAnalyzer/tools/frida_scripts/ios/dump/nsuserdefaults.js:1-35]()

### Other Dump Scripts

Additional dump scripts follow the same pattern for:
- `crypto.js` - Crypto operations (CCCrypt, SecKey operations)
- `cookies.js` - HTTP cookies from NSHTTPCookieStorage
- `file-access.js` - File I/O operations
- `json.js` - JSON serialization/deserialization
- `keychain.js` - Keychain queries
- `network.js` - Network requests
- `nslog.js` - NSLog messages
- `pasteboard.js` - Clipboard data
- `sqlite.js` - SQLite queries
- `text-inputs.js` - Text field input
- `nsurlcredentialstorage.js` - Stored credentials

All dump scripts send data with the `[MBSFDUMP]` prefix for consistent parsing.

Sources: [mobsf/DynamicAnalyzer/views/ios/frida_core.py:65-78]()

## Auxiliary Scripts

Auxiliary scripts are generated dynamically in Python for runtime analysis:

```mermaid
graph TD
    A["get_auxiliary()"] --> B{auxiliary type?}
    B -->|enum_class| C["get_loaded_classes()"]
    B -->|enum_class_methods| D["get_loaded_classes_methods()"]
    B -->|string_capture| E["string_capture()"]
    B -->|string_compare| F["string_compare()"]
    B -->|enum_methods| G["get_methods(class_name)"]
    B -->|search_class| H["class_pattern(pattern)"]
    B -->|search_method| I["classes_with_method(method)"]
    B -->|trace_class| J["class_trace(class_list)"]
    
    C --> K["Return JavaScript string"]
    D --> K
    E --> K
    F --> K
    G --> K
    H --> K
    I --> K
    J --> K
```

**Diagram: Auxiliary Script Selection**

Sources: [mobsf/DynamicAnalyzer/views/ios/frida_core.py:80-106]()

### Class Enumeration

```javascript
// get_loaded_classes()
send("[AUXILIARY] Enumerating Objective-C Classes");
Object.keys(ObjC.classes).forEach(function(className) {
    send("[AUXILIARY] " + className);
});
```

### Method Enumeration

```javascript
// get_methods(class_name)
var targetClass = ObjC.classes[className];
var methods = targetClass.$ownMethods;
methods.forEach(function(method) {
    send("[AUXILIARY] " + className + "." + method);
});
```

### Class Pattern Search

```javascript
// class_pattern(pattern)
Object.keys(ObjC.classes).forEach(function(className) {
    if (className.match(new RegExp(pattern))) {
        send("[AUXILIARY] Match: " + className);
    }
});
```

### Method Tracing

```javascript
// class_trace(class_list)
classes.forEach(function(className) {
    var targetClass = ObjC.classes[className];
    targetClass.$ownMethods.forEach(function(method) {
        Interceptor.attach(targetClass[method].implementation, {
            onEnter: function(args) {
                send("[AUXILIARY] Call: " + className + "." + method);
            }
        });
    });
});
```

Sources: [mobsf/DynamicAnalyzer/views/ios/frida_auxiliary_scripts.py]()

## RPC Functions

RPC functions enable dynamic inspection via `script.exports_sync`:

| RPC Function | Purpose | Parameters | Output File |
|--------------|---------|------------|-------------|
| `getLoadedClasses` | List all loaded classes | Optional pattern (regex) | `mobsf_rpc_classes.txt` |
| `getMethods` | List methods in a class | `className`, optional `methodPattern` | `mobsf_rpc_methods.txt` |
| `getImplementations` | Find method implementations | `className`, `methodName` | `mobsf_rpc_impl.txt` |
| `get_container` | Get app container path | None | `mobsf_app_container_path.txt` |

### RPC Invocation Flow

```mermaid
sequenceDiagram
    participant UI as Web UI
    participant API as ios_instrument()
    participant Frida as Frida.session()
    participant Script as Frida Script
    participant Handler as api_handler()
    
    UI->>API: POST with extras<br/>{rclass_action, rclass_pattern}
    API->>Frida: session()
    Frida->>Script: create_script(get_script())
    Script-->>Frida: script.exports_sync
    Frida->>Handler: api_handler(api)
    Handler->>Script: api.getLoadedClasses(pattern)
    Script-->>Handler: [class1, class2, ...]
    Handler->>Handler: Write to mobsf_rpc_classes.txt
```

**Diagram: RPC Function Invocation**

Sources: [mobsf/DynamicAnalyzer/views/ios/frida_core.py:279-325]()

### RPC Handler Implementation

The `api_handler()` method processes RPC requests based on `extras` parameters:

| Parameter | Action | RPC Call |
|-----------|--------|----------|
| `rclass_action=raction` | Enumerate all classes | `api.getLoadedClasses()` |
| `rclass_pattern` | Search classes by pattern | `api.getLoadedClasses('/pattern/i')` |
| `rclass_name + rmethod_name` | Get specific methods | `api.getMethods(class)` |
| `rmethod_pattern` | Get methods matching pattern | `api.getMethods(class, '/pattern/i')` |
| `rclass_name + rmethod_name` (impl) | Get implementations | `api.getImplementations(class, method)` |

Sources: [mobsf/DynamicAnalyzer/views/ios/frida_core.py:279-325]()

## Response Handling

The `frida_response()` method processes messages from injected scripts:

```mermaid
graph TD
    A["frida_response(message, data)"] --> B{Has payload?}
    B -->|No| C["Log error message"]
    B -->|Yes| D{Message prefix?}
    
    D -->|"[MBSFDUMP]"| E["Write to mobsf_dump_file.txt"]
    D -->|"[Jailbreak Detection Bypass]"| F["Write to mobsf_frida_out.txt"]
    D -->|"[AUXILIARY]"| G["Replace prefix with [*]<br/>Write to mobsf_frida_out.txt"]
    D -->|Other| H["Log debug message<br/>Write to mobsf_frida_out.txt"]
```

**Diagram: Message Routing Logic**

Output files:
- `mobsf_frida_out.txt` - General Frida logs, auxiliary output, bypass notifications
- `mobsf_dump_file.txt` - Structured data from dump scripts (JSON format)
- `mobsf_app_container_path.txt` - App container path from RPC
- `mobsf_rpc_classes.txt` - Class enumeration results
- `mobsf_rpc_methods.txt` - Method enumeration results
- `mobsf_rpc_impl.txt` - Implementation search results

Sources: [mobsf/DynamicAnalyzer/views/ios/frida_core.py:140-161]()

## Bridge Loader (Frida 17.0.0+)

Starting with Frida 17.0.0, JavaScript bridges are required for Java/ObjC interop. The `BridgeLoader` class automatically injects bridge support:

```mermaid
graph TD
    A["get_script()"] --> B{Bridge required?}
    B -->|Yes| C["bridge_loader.is_required_and_available()"]
    C -->|True| D["bridge_loader.inject_bridge_support(script, 'objc')"]
    C -->|False| E["Use script as-is"]
    D --> F["Return augmented script"]
    E --> F
    
    B -->|No| E
```

**Diagram: Bridge Injection Logic**

The bridge loader prepends necessary bridge code to enable `ObjC.classes`, `ObjC.available`, and other Objective-C runtime APIs in Frida 17.0.0+.

Sources: [mobsf/DynamicAnalyzer/views/ios/frida_core.py:123-137](), [mobsf/DynamicAnalyzer/views/common/frida.py]()

## SSH Port Forwarding

For Corellium VMs (which use SSH bastion hosts), Frida server is not directly reachable. The `frida_ssh_forward()` method establishes an SSH tunnel:

```mermaid
graph LR
    A["spawn()"] --> B{ServerNotRunning?}
    B -->|Yes| C["frida_ssh_forward()"]
    C --> D["ssh_jumphost_port_forward(ssh_string)"]
    D --> E["Open SSH tunnel:<br/>localhost:27042 -> device:27042"]
    E --> F["time.sleep(3)"]
    F --> G["Retry frida.get_remote_device()"]
```

**Diagram: SSH Tunnel Setup for Corellium**

This enables Frida client to connect to `localhost:27042` which forwards to the Frida server on the Corellium VM.

Sources: [mobsf/DynamicAnalyzer/views/ios/frida_core.py:163-176](), [mobsf/DynamicAnalyzer/views/ios/corellium_ssh.py]()

## API Endpoint

The `ios_instrument()` function provides the REST API endpoint:

**Endpoint:** `POST /dynamic_analysis/ios_instrument`

**Parameters:**
- `frida_action` - `spawn`, `session`, `ps`, or `get`
- `instance_id` - Corellium instance ID
- `bundle_id` - iOS bundle identifier
- `hash` - MD5 hash of IPA
- `default_hooks` - Comma-separated list of default scripts
- `dump_hooks` - Comma-separated list of dump scripts
- `auxiliary_hooks` - Comma-separated list of auxiliary scripts
- `frida_code` - Custom JavaScript code
- `pid` - (Optional) PID to attach to
- `new_bundle_id` - (Optional) Different bundle ID to attach to
- `class_name`, `class_search`, `method_search`, `class_trace` - Auxiliary parameters

**Response:**
```json
{
  "status": "ok" | "failed",
  "message": "..." | [process_list] | injected_code
}
```

Sources: [mobsf/DynamicAnalyzer/views/ios/tests_frida.py:38-122]()

## UI Integration

The dynamic analyzer UI provides script selection and code editing:

**Script Selection Checkboxes:**
- Default: `jailbreak_bypass`
- Dump: `network`, `crypto`, `cookies`, `file-access`, `json`, `sqlite`, `data-dir`, `keychain`, `nslog`, `text-inputs`, `nsurlcredentialstorage`, `nsuserdefaults`, `pasteboard`
- Auxiliary: `enum_class`, `enum_class_methods`, `string_capture`, `string_compare`, `enum_methods`, `search_class`, `search_method`, `trace_class`

**Code Editor:**
CodeMirror instance with JavaScript mode and JSHint linting for custom code entry.

**Action Buttons:**
- `Run` - Start app without instrumentation
- `Spawn & Inject` - Spawn new instance with scripts
- `Inject` - Inject into existing session
- `Attach` - Attach to selected process
- `Injected Code` - View assembled script

Sources: [mobsf/templates/dynamic_analysis/ios/dynamic_analyzer.html:172-298]()

---

