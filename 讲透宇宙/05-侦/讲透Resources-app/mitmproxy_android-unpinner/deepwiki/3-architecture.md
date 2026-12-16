<!-- source: DeepWiki mcp.deepwiki.com · repo mitmproxy/android-unpinner · page 3 Architecture · fetched 2026-11-16 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [android_unpinner/__main__.py](android_unpinner/__main__.py)

</details>



This document provides a high-level overview of android-unpinner's system architecture, explaining how the major components work together to bypass certificate pinning on non-rooted Android devices. For detailed information about specific components, see:
- CLI command reference: [CLI Interface](#3.1)
- APK modification internals: [APK Processing Pipeline](#3.2)
- ADB and JDWP protocol details: [Device Communication](#3.3)
- Frida gadget deployment: [Runtime Instrumentation](#3.4)

## Overview

The android-unpinner architecture consists of four major subsystems that work together in a pipeline to patch, deploy, and instrument Android applications:

```mermaid
graph TB
    subgraph "1. User Interface"
        CLI["CLI Entry Point<br/>(android_unpinner.__main__.cli)"]
    end
    
    subgraph "2. APK Modification"
        XAPK["XAPK Processor<br/>(process_xapks)"]
        PATCH["APK Patcher<br/>(patch_apk_file)"]
        FRIDA_TOOLS["frida_tools.apk<br/>(make_debuggable)"]
        BUILD["Build Tools<br/>(zipalign, sign)"]
    end
    
    subgraph "3. Device Operations"
        ADB_WRAPPER["ADB Wrapper<br/>(platform_tools.adb)"]
        INSTALL["APK Installer<br/>(install_apk)"]
        COPY["Resource Copier<br/>(copy_files)"]
    end
    
    subgraph "4. Runtime Injection"
        START["App Launcher<br/>(start_app_on_device)"]
        JDWP["JDWP Client<br/>(jdwplib.JDWPClient)"]
        GADGET["Frida Gadget<br/>(libgadget.so)"]
    end
    
    CLI --> XAPK
    XAPK --> PATCH
    PATCH --> FRIDA_TOOLS
    FRIDA_TOOLS --> BUILD
    BUILD --> INSTALL
    INSTALL --> ADB_WRAPPER
    INSTALL --> COPY
    COPY --> START
    START --> JDWP
    JDWP --> GADGET
```

**Sources:** [android_unpinner/__main__.py:1-471]()

The tool operates in two distinct phases:

1. **Offline Phase**: APK modification, signing, and installation
2. **Runtime Phase**: Process injection and script execution via JDWP

This separation allows the tool to work on non-rooted devices by leveraging Android's debugging infrastructure rather than requiring system-level privileges.

## System Layers

The architecture is organized into distinct layers, each with specific responsibilities:

### Layer Architecture

```mermaid
graph TB
    subgraph "Layer 1: CLI Orchestration"
        L1_CLI["click.group()<br/>Command dispatcher"]
        L1_CMDS["Commands:<br/>all_cmd, install_cmd,<br/>patch_apks, start_app,<br/>push_resources"]
    end
    
    subgraph "Layer 2: Business Logic"
        L2_PATCH["patch_apk_files()<br/>APK modification workflow"]
        L2_INSTALL["install_apk()<br/>Device installation"]
        L2_COPY["copy_files()<br/>Gadget deployment"]
        L2_START["start_app_on_device()<br/>Launch & inject"]
    end
    
    subgraph "Layer 3: Vendor Integrations"
        L3_FRIDA["vendor.frida_tools.apk<br/>AndroidManifest patching"]
        L3_BUILD["vendor.build_tools<br/>zipalign, sign, package_name"]
        L3_PLATFORM["vendor.platform_tools<br/>adb wrapper"]
        L3_GADGET["vendor.gadget_files<br/>Architecture selection"]
    end
    
    subgraph "Layer 4: Protocol Implementation"
        L4_JDWP["jdwplib.JDWPClient<br/>Debug protocol"]
        L4_ADB["subprocess calls<br/>adb commands"]
    end
    
    subgraph "Layer 5: Target Runtime"
        L5_DEVICE["Android Device<br/>Non-rooted"]
        L5_APP["Target Application<br/>Modified APK"]
    end
    
    L1_CLI --> L1_CMDS
    L1_CMDS --> L2_PATCH
    L1_CMDS --> L2_INSTALL
    L1_CMDS --> L2_COPY
    L1_CMDS --> L2_START
    
    L2_PATCH --> L3_FRIDA
    L2_PATCH --> L3_BUILD
    L2_INSTALL --> L3_PLATFORM
    L2_COPY --> L3_PLATFORM
    L2_COPY --> L3_GADGET
    L2_START --> L3_PLATFORM
    L2_START --> L4_JDWP
    
    L3_FRIDA --> L4_ADB
    L3_BUILD --> L4_ADB
    L3_PLATFORM --> L4_ADB
    
    L4_JDWP --> L5_DEVICE
    L4_ADB --> L5_DEVICE
    L5_DEVICE --> L5_APP
```

**Sources:** [android_unpinner/__main__.py:247-470]()

| Layer | Responsibility | Key Components |
|-------|---------------|----------------|
| CLI Orchestration | User interaction, command routing | `cli()`, `all_cmd()`, `install_cmd()` |
| Business Logic | Workflow coordination, error handling | `patch_apk_files()`, `install_apk()`, `start_app_on_device()` |
| Vendor Integrations | Third-party tool abstraction | `frida_tools`, `build_tools`, `platform_tools` |
| Protocol Implementation | Low-level device communication | `jdwplib.JDWPClient`, ADB subprocess calls |
| Target Runtime | Execution environment | Android OS, modified application |

## Component Interaction Flow

### Complete Unpinning Workflow

```mermaid
flowchart TD
    START["User: android-unpinner all app.apk"]
    
    PARSE["CLI Parser<br/>(click decorators)"]
    VALIDATE["Input Validation<br/>(Path.exists)"]
    
    XAPK_CHECK{"XAPK file?<br/>(find_apks_in_xapk)"}
    EXTRACT["zipfile.ZipFile.extractall()<br/>Extract split APKs"]
    
    PATCH_LOOP["For each APK:<br/>(patch_apk_files)"]
    MAKE_DEBUG["frida_tools.apk.make_debuggable()<br/>Modify AndroidManifest.xml"]
    ZIPALIGN["build_tools.zipalign()<br/>Optimize alignment"]
    SIGN["build_tools.sign()<br/>APK signature"]
    
    CHECK_INSTALLED{"Package exists?<br/>(get_packages)"}
    UNINSTALL["adb uninstall<br/>Remove old app"]
    
    INSTALL{"Multiple APKs?"}
    INSTALL_SINGLE["adb install"]
    INSTALL_MULTI["adb install-multiple"]
    
    DETECT_ARCH["adb shell getprop<br/>ro.product.cpu.abi"]
    SELECT_GADGET["Select gadget_files[abi]<br/>(arm/arm64/x86/x86_64)"]
    PUSH_GADGET["adb push libgadget.so<br/>/data/local/tmp/"]
    PUSH_CONFIG["adb push libgadget.config.so<br/>/data/local/tmp/"]
    PUSH_SCRIPTS["adb push scripts/*<br/>/data/local/tmp/android-unpinner/"]
    
    SET_DEBUG["adb shell am set-debug-app -w"]
    RESOLVE["adb shell cmd package resolve-activity"]
    START_APP["adb shell am start -n"]
    
    GET_PID["adb shell pidof<br/>Retry loop (5x)"]
    FORWARD["adb forward tcp:0 jdwp:{pid}<br/>Get local port"]
    
    JDWP_CONNECT["JDWPClient('127.0.0.1', port)"]
    BREAKPOINT["advance_to_breakpoint()<br/>Landroid/app/Activity;.onCreate"]
    
    COPY_GADGET["client.exec()<br/>cp /data/local/tmp/libgadget.so"]
    COPY_CONFIG["client.exec()<br/>cp libgadget.config.so"]
    LOAD_GADGET["client.load()<br/>System.load()"]
    
    RESUME["send_command(RESUME_VM)<br/>Continue execution"]
    DONE["App running with<br/>unpinning active"]
    
    START --> PARSE
    PARSE --> VALIDATE
    VALIDATE --> XAPK_CHECK
    
    XAPK_CHECK -->|Yes| EXTRACT
    XAPK_CHECK -->|No| PATCH_LOOP
    EXTRACT --> PATCH_LOOP
    
    PATCH_LOOP --> MAKE_DEBUG
    MAKE_DEBUG --> ZIPALIGN
    ZIPALIGN --> SIGN
    
    SIGN --> CHECK_INSTALLED
    CHECK_INSTALLED -->|Yes| UNINSTALL
    CHECK_INSTALLED -->|No| INSTALL
    UNINSTALL --> INSTALL
    
    INSTALL -->|Single| INSTALL_SINGLE
    INSTALL -->|Multiple| INSTALL_MULTI
    INSTALL_SINGLE --> DETECT_ARCH
    INSTALL_MULTI --> DETECT_ARCH
    
    DETECT_ARCH --> SELECT_GADGET
    SELECT_GADGET --> PUSH_GADGET
    PUSH_GADGET --> PUSH_CONFIG
    PUSH_CONFIG --> PUSH_SCRIPTS
    
    PUSH_SCRIPTS --> SET_DEBUG
    SET_DEBUG --> RESOLVE
    RESOLVE --> START_APP
    
    START_APP --> GET_PID
    GET_PID --> FORWARD
    FORWARD --> JDWP_CONNECT
    
    JDWP_CONNECT --> BREAKPOINT
    BREAKPOINT --> COPY_GADGET
    COPY_GADGET --> COPY_CONFIG
    COPY_CONFIG --> LOAD_GADGET
    
    LOAD_GADGET --> RESUME
    RESUME --> DONE
```

**Sources:** [android_unpinner/__main__.py:338-356](), [android_unpinner/__main__.py:193-239](), [android_unpinner/__main__.py:170-191]()

This workflow represents the `all` command, which executes the complete pipeline. Other commands expose individual stages for flexibility.

## Core Processing Modules

### Module Dependencies

```mermaid
graph LR
    subgraph "Main Module"
        MAIN["__main__.py<br/>Entry point & orchestration"]
    end
    
    subgraph "Protocol Layer"
        JDWP["jdwplib.py<br/>JDWPClient class<br/>Commands enum<br/>Binary protocol"]
    end
    
    subgraph "Vendor Modules"
        FRIDA["vendor/frida_tools/__init__.py<br/>apk.py (make_debuggable)"]
        BUILD["vendor/build_tools/__init__.py<br/>zipalign(), sign(),<br/>package_name()"]
        PLATFORM["vendor/platform_tools/__init__.py<br/>adb(), set_device()"]
        GADGET_CONFIG["vendor/__init__.py<br/>gadget_config_file_*<br/>gadget_files dict"]
    end
    
    subgraph "Binary Assets"
        ADB_BIN["platform_tools/darwin/<br/>platform_tools/linux/<br/>platform_tools/win32/"]
        BUILD_BIN["build_tools/darwin/<br/>build_tools/linux/<br/>build_tools/win32/"]
        GADGET_BIN["frida/arm/libgadget.so<br/>frida/arm64/libgadget.so<br/>frida/x86/libgadget.so<br/>frida/x86_64/libgadget.so"]
        SCRIPTS["scripts/httptoolkit-unpinner.js<br/>scripts/hide-debugger.js"]
    end
    
    MAIN --> JDWP
    MAIN --> FRIDA
    MAIN --> BUILD
    MAIN --> PLATFORM
    MAIN --> GADGET_CONFIG
    
    PLATFORM --> ADB_BIN
    BUILD --> BUILD_BIN
    GADGET_CONFIG --> GADGET_BIN
    GADGET_CONFIG --> SCRIPTS
```

**Sources:** [android_unpinner/__main__.py:1-21]()

### Key Constants and Configuration

The main module defines critical constants used throughout the system:

| Constant | Value | Purpose |
|----------|-------|---------|
| `LIBGADGET` | `"libgadget.so"` | Frida gadget library name |
| `LIBGADGET_CONF` | `"libgadget.config.so"` | Gadget configuration file name |
| `gadget_config_file` | `gadget_config_file_script_directory` | Default gadget mode (script execution) |
| `force` | `False` | Global flag for skipping confirmation prompts |

**Sources:** [android_unpinner/__main__.py:22-28]()

The `gadget_config_file` can be switched to `gadget_config_file_listen` via the `--listen` flag, which changes the gadget behavior from executing scripts to exposing a Frida server for manual scripting.

## Data Flow and Transformations

### APK Transformation Pipeline

```mermaid
flowchart LR
    INPUT["Original APK<br/>or XAPK"]
    
    subgraph "XAPK Processing"
        DETECT["Detect .xapk extension"]
        UNZIP["zipfile.ZipFile.extractall()"]
        FIND["Walk directory tree<br/>Find *.apk files"]
    end
    
    subgraph "APK Patching"
        READ["Read APK structure"]
        MANIFEST["Parse AndroidManifest.xml<br/>(binary XML format)"]
        INJECT["Inject debuggable=true<br/>application attribute"]
        REPACK["Repackage APK"]
    end
    
    subgraph "Build Processing"
        ALIGN["zipalign -f 4<br/>Align to 4-byte boundaries"]
        SIGN_APK["apksigner sign<br/>--ks android-unpinner.jks"]
        VERIFY["apksigner verify"]
    end
    
    OUTPUT["*.unpinned.apk<br/>Ready for installation"]
    
    INPUT --> DETECT
    DETECT -->|XAPK| UNZIP
    DETECT -->|APK| READ
    UNZIP --> FIND
    FIND --> READ
    
    READ --> MANIFEST
    MANIFEST --> INJECT
    INJECT --> REPACK
    
    REPACK --> ALIGN
    ALIGN --> SIGN_APK
    SIGN_APK --> VERIFY
    VERIFY --> OUTPUT
```

**Sources:** [android_unpinner/__main__.py:30-51](), [android_unpinner/__main__.py:107-153]()

### Runtime Injection Sequence

```mermaid
sequenceDiagram
    participant User
    participant CLI as __main__.py
    participant ADB as platform_tools.adb()
    participant Device as Android Device
    participant JDWP as jdwplib.JDWPClient
    participant App as Target App Process
    
    User->>CLI: start_app_on_device(package_name)
    CLI->>ADB: shell am set-debug-app -w
    ADB->>Device: Configure debuggable mode
    
    CLI->>ADB: shell cmd package resolve-activity
    ADB->>Device: Get main activity name
    Device-->>CLI: Activity class name
    
    CLI->>ADB: shell am start -n {activity}
    ADB->>Device: Launch app (suspended)
    Device->>App: Create process (waiting for debugger)
    
    CLI->>ADB: shell pidof {package_name}
    ADB->>Device: Query PID
    Device-->>CLI: Process ID
    
    CLI->>ADB: forward tcp:0 jdwp:{pid}
    ADB-->>CLI: Local port number
    
    CLI->>JDWP: JDWPClient("127.0.0.1", port)
    JDWP->>Device: JDWP handshake
    Device-->>JDWP: Connection established
    
    JDWP->>JDWP: advance_to_breakpoint("Activity", "onCreate")
    JDWP->>App: Set breakpoint on Activity.onCreate
    JDWP->>App: Resume VM
    App-->>JDWP: Breakpoint hit event
    
    JDWP->>App: exec("cp /data/local/tmp/libgadget.so ...")
    JDWP->>App: exec("cp /data/local/tmp/libgadget.config.so ...")
    JDWP->>App: load("/data/data/{pkg}/libgadget.so")
    App->>App: System.load() executes
    App->>App: Frida gadget initializes
    App->>App: Load & execute scripts
    
    JDWP->>App: send_command(RESUME_VM)
    App->>App: Continue execution
    App-->>User: App running with unpinning active
```

**Sources:** [android_unpinner/__main__.py:193-239]()

## Architecture-Specific Component Selection

The system automatically selects the correct binary components based on host and target platforms:

### Platform Selection Logic

```mermaid
graph TB
    subgraph "Host Platform Detection"
        HOST["sys.platform"]
        HOST --> HOST_CHECK{"Platform value?"}
    end
    
    subgraph "Darwin (macOS)"
        D_ADB["darwin/adb"]
        D_AAPT["darwin/aapt2"]
        D_ALIGN["darwin/zipalign"]
        D_SIGN["darwin/apksigner"]
    end
    
    subgraph "Linux"
        L_ADB["linux/adb"]
        L_AAPT["linux/aapt2"]
        L_ALIGN["linux/zipalign"]
        L_SIGN["linux/apksigner"]
    end
    
    subgraph "Windows"
        W_ADB["win32/adb.exe"]
        W_AAPT["win32/aapt2.exe"]
        W_ALIGN["win32/zipalign.exe"]
        W_SIGN["win32/apksigner.bat"]
    end
    
    subgraph "Target Architecture Detection"
        TARGET["adb shell getprop<br/>ro.product.cpu.abi"]
        TARGET --> TARGET_CHECK{"ABI value?"}
    end
    
    subgraph "ARM Variants"
        ARM32["armeabi-v7a<br/>→ gadget_files['arm']"]
        ARM64["arm64-v8a<br/>→ gadget_files['arm64']"]
    end
    
    subgraph "x86 Variants"
        X86_32["x86<br/>→ gadget_files['x86']"]
        X86_64["x86_64<br/>→ gadget_files['x86_64']"]
    end
    
    HOST_CHECK -->|darwin| D_ADB
    HOST_CHECK -->|darwin| D_AAPT
    HOST_CHECK -->|darwin| D_ALIGN
    HOST_CHECK -->|darwin| D_SIGN
    
    HOST_CHECK -->|linux| L_ADB
    HOST_CHECK -->|linux| L_AAPT
    HOST_CHECK -->|linux| L_ALIGN
    HOST_CHECK -->|linux| L_SIGN
    
    HOST_CHECK -->|win32| W_ADB
    HOST_CHECK -->|win32| W_AAPT
    HOST_CHECK -->|win32| W_ALIGN
    HOST_CHECK -->|win32| W_SIGN
    
    TARGET_CHECK -->|armeabi-v7a| ARM32
    TARGET_CHECK -->|arm64-v8a| ARM64
    TARGET_CHECK -->|x86| X86_32
    TARGET_CHECK -->|x86_64| X86_64
```

**Sources:** [android_unpinner/__main__.py:176-183]()

The architecture detection happens at runtime during the `copy_files()` function, with a fallback to `arm64` if the detected ABI is not in the `gadget_files` dictionary. The special case mapping `armeabi-v7a` → `arm` ensures compatibility with 32-bit ARM devices.

## Configuration Modes

The system supports two Frida gadget configuration modes:

### Gadget Configuration Selection

```mermaid
graph LR
    subgraph "Configuration Options"
        DEFAULT["Default Mode<br/>--listen not specified"]
        LISTEN["Listen Mode<br/>--listen flag"]
    end
    
    subgraph "Configuration Files"
        SCRIPT_DIR["gadget_config_file_script_directory<br/>Automatically execute scripts<br/>from /data/local/tmp/android-unpinner/"]
        LISTEN_CONF["gadget_config_file_listen<br/>Expose TCP server<br/>Allow external Frida client"]
    end
    
    subgraph "Runtime Behavior"
        AUTO["Auto-execute:<br/>httptoolkit-unpinner.js<br/>hide-debugger.js"]
        MANUAL["Wait for connection:<br/>User controls script execution<br/>via frida CLI"]
    end
    
    DEFAULT --> SCRIPT_DIR
    LISTEN --> LISTEN_CONF
    
    SCRIPT_DIR --> AUTO
    LISTEN_CONF --> MANUAL
```

**Sources:** [android_unpinner/__main__.py:297-310](), [android_unpinner/__main__.py:27]()

| Mode | Configuration File | Use Case |
|------|-------------------|----------|
| Script Directory (default) | `gadget_config_file_script_directory` | Automatic unpinning with bundled scripts |
| Listen | `gadget_config_file_listen` | Manual scripting and interactive debugging |

The configuration mode is set globally via the `--listen` option callback, which modifies the `gadget_config_file` global variable before any operations execute.

## Error Handling and Validation

The system includes several validation points to ensure correct operation:

### Validation Flow

```mermaid
graph TB
    subgraph "Pre-flight Checks"
        FILE_EXISTS["Path.exists()<br/>Validate input files"]
        DEVICE_CHECK["ensure_device_connected()<br/>adb get-state"]
    end
    
    subgraph "APK Validation"
        PKG_CHECK["build_tools.package_name()<br/>Extract package name"]
        MULTI_PKG{"Multiple package names?"}
        PKG_ERROR["RuntimeError:<br/>Different package names"]
    end
    
    subgraph "Installation Validation"
        INSTALLED{"Package in get_packages()?"}
        CONFIRM["click.confirm()<br/>User approval for uninstall"]
    end
    
    subgraph "Runtime Validation"
        PID_RETRY["Retry loop (5 iterations)<br/>Wait for pidof to return"]
        PID_FAIL["CalledProcessError:<br/>Process not started"]
    end
    
    FILE_EXISTS --> DEVICE_CHECK
    DEVICE_CHECK --> PKG_CHECK
    PKG_CHECK --> MULTI_PKG
    MULTI_PKG -->|Yes| PKG_ERROR
    MULTI_PKG -->|No| INSTALLED
    INSTALLED -->|Yes| CONFIRM
    INSTALLED -->|No| PID_RETRY
    CONFIRM --> PID_RETRY
    PID_RETRY -->|Success| Continue
    PID_RETRY -->|5 failures| PID_FAIL
```

**Sources:** [android_unpinner/__main__.py:75-79](), [android_unpinner/__main__.py:344-350](), [android_unpinner/__main__.py:203-213]()

The retry mechanism for obtaining the process ID is critical because there's a race condition between when `am start` returns and when the process actually appears in the process table.

## Key Design Decisions

The architecture reflects several important design decisions:

1. **Self-Contained Distribution**: All dependencies (ADB, build tools, Frida gadgets) are bundled to eliminate external installation requirements.

2. **Two-Phase Approach**: Offline APK modification followed by runtime injection separates concerns and allows partial workflows (e.g., patch-only or inject-only).

3. **Minimal APK Changes**: Only `AndroidManifest.xml` is modified; `classes.dex` remains untouched, reducing detection surface.

4. **JDWP Over Root**: Uses debugging protocol instead of requiring root access, enabling operation on locked-down devices.

5. **Global State via Callbacks**: Click option callbacks modify global variables (`force`, `gadget_config_file`) before command execution, providing a simple configuration mechanism.

6. **Architecture Auto-Detection**: Runtime detection of device CPU architecture ensures correct gadget deployment without user intervention.

**Sources:** [README.md:1-94](), [android_unpinner/__main__.py:282-324]()

---

