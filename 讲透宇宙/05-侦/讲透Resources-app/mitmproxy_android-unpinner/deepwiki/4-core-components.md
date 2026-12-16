<!-- source: DeepWiki mcp.deepwiki.com · repo mitmproxy/android-unpinner · page 4 Core Components · fetched 2026-11-16 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [android_unpinner/__main__.py](android_unpinner/__main__.py)

</details>



This page provides an overview of the major technical components that implement the certificate unpinning functionality in android-unpinner. These components work together to enable runtime instrumentation on non-rooted Android devices through a combination of APK modification, device communication protocols, and dynamic code injection.

For detailed implementation information about individual components, see the following sub-pages:
- JDWP injection protocol implementation: [JDWP Injection System](#4.1)
- ADB wrapper and device communication: [ADB Integration](#4.2)
- Frida gadget architecture and deployment: [Frida Gadget Deployment](#4.3)
- JavaScript unpinning script mechanics: [Certificate Unpinning Scripts](#4.4)

For information about the overall architecture and how these components fit into the workflow, see [Architecture](#3).

## Component Overview

The android-unpinner system consists of four primary technical components that operate in sequence to achieve certificate unpinning:

| Component | Purpose | Key Technology | Location |
|-----------|---------|----------------|----------|
| JDWP Injection System | Inject Frida gadget into running process | Java Debug Wire Protocol | `jdwplib` module |
| ADB Integration | Communicate with Android devices | Android Debug Bridge | `vendor.platform_tools` |
| Frida Gadget Deployment | Load native instrumentation library | Frida dynamic instrumentation | `vendor.gadget_files` |
| Certificate Unpinning Scripts | Hook SSL validation at runtime | JavaScript/Frida API | `scripts/` directory |

```mermaid
graph TB
    subgraph "Component Layer"
        JDWP["JDWP Injection System<br/>jdwplib module"]
        ADB["ADB Integration<br/>platform_tools.adb()"]
        GADGET["Frida Gadget Deployment<br/>gadget_files dict"]
        SCRIPTS["Certificate Unpinning Scripts<br/>scripts/ directory"]
    end
    
    subgraph "Main Orchestration"
        MAIN["__main__.py<br/>CLI Commands"]
    end
    
    subgraph "Supporting Components"
        BUILD["Build Tools<br/>build_tools module"]
        FRIDA_TOOLS["Frida Tools<br/>frida_tools.apk"]
        CONFIG["Gadget Configuration<br/>gadget_config_file_*"]
    end
    
    MAIN --> ADB
    MAIN --> JDWP
    MAIN --> GADGET
    MAIN --> SCRIPTS
    MAIN --> BUILD
    MAIN --> FRIDA_TOOLS
    
    JDWP --> ADB
    GADGET --> CONFIG
    GADGET --> SCRIPTS
    
    BUILD --> ADB
```

**Diagram: Core Component Dependencies**

Sources: [android_unpinner/__main__.py:1-25]()

## System Architecture

The components interact through a well-defined execution pipeline. The main orchestration logic in `__main__.py` coordinates the components in the following sequence:

```mermaid
sequenceDiagram
    participant CLI as "CLI (all_cmd)"
    participant APK as "frida_tools.apk"
    participant BUILD as "build_tools"
    participant ADB as "adb()"
    participant DEVICE as "Android Device"
    participant JDWP as "JDWPClient"
    participant GADGET as "Frida Gadget"
    participant SCRIPTS as "JS Scripts"
    
    CLI->>APK: make_debuggable()
    APK-->>CLI: Modified APK
    CLI->>BUILD: zipalign(), sign()
    BUILD-->>CLI: Signed APK
    CLI->>ADB: install APK
    ADB->>DEVICE: adb install
    CLI->>ADB: push gadget files
    ADB->>DEVICE: /data/local/tmp/
    CLI->>ADB: start app (suspended)
    ADB->>DEVICE: am set-debug-app -w
    CLI->>ADB: forward jdwp port
    ADB-->>CLI: local_port
    CLI->>JDWP: connect(local_port)
    JDWP->>DEVICE: JDWP protocol
    JDWP->>DEVICE: advance_to_breakpoint()
    JDWP->>DEVICE: exec(cp gadget)
    JDWP->>DEVICE: load(libgadget.so)
    DEVICE->>GADGET: System.load()
    GADGET->>SCRIPTS: Load JS from config
    SCRIPTS->>DEVICE: Hook SSL methods
    JDWP->>DEVICE: RESUME_VM
```

**Diagram: Component Interaction Sequence**

Sources: [android_unpinner/__main__.py:338-356]()

## Component Initialization

The main module initializes each component through imports and module-level variables:

```mermaid
graph LR
    subgraph "Import Phase"
        IMP_JDWP["from . import jdwplib"]
        IMP_BUILD["from .vendor import build_tools"]
        IMP_FRIDA["from .vendor import frida_tools"]
        IMP_ADB["from .vendor.platform_tools import adb"]
        IMP_GADGET["from .vendor import gadget_files"]
        IMP_CONFIG["from .vendor import<br/>gadget_config_file_*"]
    end
    
    subgraph "Module Constants"
        LIBGADGET["LIBGADGET = 'libgadget.so'"]
        LIBGADGET_CONF["LIBGADGET_CONF = 'libgadget.config.so'"]
        HERE["here = Path(__file__).parent"]
    end
    
    subgraph "Runtime Variables"
        FORCE["force: bool"]
        GADGET_CFG["gadget_config_file: Path"]
    end
    
    IMP_JDWP --> LIBGADGET
    IMP_ADB --> FORCE
    IMP_CONFIG --> GADGET_CFG
    IMP_GADGET --> LIBGADGET
```

**Diagram: Component Initialization in __main__.py**

Sources: [android_unpinner/__main__.py:15-28]()

## JDWP Injection System

The JDWP (Java Debug Wire Protocol) Injection System is the cornerstone innovation of android-unpinner. It enables non-rooted device operation by leveraging the debugging protocol to inject native code into a running application process.

### Key Responsibilities

- Establish JDWP connection over ADB port forwarding
- Set breakpoints in Android framework code
- Execute shell commands in the app's security context
- Load native libraries (`System.load()`) via remote invocation
- Resume application execution after injection

### Code Interface

The JDWP client is used asynchronously in the `inject_frida()` coroutine:

```mermaid
graph TB
    START_APP["start_app_on_device()"]
    
    subgraph "JDWP Injection Flow"
        FORWARD["adb forward tcp:0 jdwp:{pid}"]
        CLIENT["async with JDWPClient(host, port)"]
        BREAKPOINT["await client.advance_to_breakpoint()"]
        EXEC_CP1["await client.exec(cp libgadget.so)"]
        EXEC_CP2["await client.exec(cp libgadget.config.so)"]
        LOAD["await client.load(libgadget.so)"]
        RESUME["await client.send_command(RESUME_VM)"]
    end
    
    START_APP --> FORWARD
    FORWARD --> CLIENT
    CLIENT --> BREAKPOINT
    BREAKPOINT --> EXEC_CP1
    EXEC_CP1 --> EXEC_CP2
    EXEC_CP2 --> LOAD
    LOAD --> RESUME
```

**Diagram: JDWP Injection Workflow in Code**

The implementation uses `JDWPClient` as an async context manager with the following key methods:

- `advance_to_breakpoint(class_signature, method_name)` - Waits for specific method execution
- `exec(thread_id, shell_command)` - Executes commands via `Runtime.exec()`
- `load(thread_id, library_path)` - Loads native library via `System.load()`
- `send_command(command)` - Sends raw JDWP protocol commands

Sources: [android_unpinner/__main__.py:218-239]()

For complete JDWP protocol implementation details, see [JDWP Injection System](#4.1).

## ADB Integration

The ADB (Android Debug Bridge) Integration component wraps platform-specific ADB binaries to provide a unified interface for device communication.

### Key Responsibilities

- Execute ADB commands with device targeting
- Handle subprocess management and output capture
- Support cross-platform operation (Windows/Linux/macOS)
- Provide high-level operations: install, push, shell commands

### Code Interface

The `adb()` function is the primary interface used throughout the codebase:

```mermaid
graph LR
    subgraph "ADB Operations"
        ADB_GET_STATE["adb('get-state')"]
        ADB_INSTALL["adb('install --no-incremental')"]
        ADB_PUSH["adb('push src dst')"]
        ADB_SHELL["adb('shell cmd')"]
        ADB_FORWARD["adb('forward tcp:0 jdwp:pid')"]
        ADB_GETPROP["adb('shell getprop')"]
    end
    
    subgraph "Usage Contexts"
        ENSURE["ensure_device_connected()"]
        INSTALL["install_apk()"]
        COPY["copy_files()"]
        START["start_app_on_device()"]
    end
    
    ENSURE --> ADB_GET_STATE
    INSTALL --> ADB_INSTALL
    COPY --> ADB_PUSH
    COPY --> ADB_GETPROP
    START --> ADB_SHELL
    START --> ADB_FORWARD
```

**Diagram: ADB Function Usage Patterns**

The `set_device(serial)` function configures device targeting for multi-device scenarios, automatically appending `-s {serial}` to all ADB commands.

Key operations implemented:
- `adb("get-state")` - Verify device connectivity ([android_unpinner/__main__.py:76-79]())
- `adb("install {apk}")` - Install applications ([android_unpinner/__main__.py:100-104]())
- `adb("push {src} {dst}")` - Transfer files ([android_unpinner/__main__.py:182-186]())
- `adb("shell {cmd}")` - Execute shell commands ([android_unpinner/__main__.py:196-200]())
- `adb("forward tcp:0 jdwp:{pid}")` - Port forwarding ([android_unpinner/__main__.py:215]())

Sources: [android_unpinner/__main__.py:20](), [android_unpinner/__main__.py:75-105](), [android_unpinner/__main__.py:170-191](), [android_unpinner/__main__.py:193-216]()

For platform-specific binary handling, see [ADB Integration](#4.2).

## Frida Gadget Deployment

The Frida Gadget Deployment component manages architecture-specific native libraries and their runtime configuration. The gadget is a self-contained Frida runtime that loads into the target application process.

### Key Responsibilities

- Select correct architecture-specific gadget binary
- Configure gadget operation mode (listen vs. script-directory)
- Deploy gadget and configuration to device
- Enable automatic script loading on gadget initialization

### Architecture Detection and Selection

The system detects the device CPU architecture and selects the appropriate gadget binary:

```mermaid
graph TB
    GETPROP["adb('shell getprop ro.product.cpu.abi')"]
    
    GETPROP --> ABI_CHECK{ABI Value?}
    
    ABI_CHECK -->|"armeabi-v7a"| MAP_ARM["abi = 'arm'"]
    ABI_CHECK -->|"arm64-v8a"| USE_ARM64["abi = 'arm64'"]
    ABI_CHECK -->|"x86"| USE_X86["abi = 'x86'"]
    ABI_CHECK -->|"x86_64"| USE_X86_64["abi = 'x86_64'"]
    
    MAP_ARM --> SELECT["gadget_files.get(abi)"]
    USE_ARM64 --> SELECT
    USE_X86 --> SELECT
    USE_X86_64 --> SELECT
    
    SELECT --> DEFAULT["Default: gadget_files['arm64']"]
    
    DEFAULT --> PUSH["adb push {gadget_file}<br/>/data/local/tmp/libgadget.so"]
```

**Diagram: Architecture Detection and Gadget Selection**

The `gadget_files` dictionary maps architecture identifiers to their respective native library paths:

| Architecture | ABI String | Gadget Binary |
|--------------|------------|---------------|
| ARM 32-bit | `armeabi-v7a` → `arm` | `frida-gadget-arm.so` |
| ARM 64-bit | `arm64-v8a` | `frida-gadget-arm64.so` |
| x86 32-bit | `x86` | `frida-gadget-x86.so` |
| x86 64-bit | `x86_64` | `frida-gadget-x86_64.so` |

Sources: [android_unpinner/__main__.py:175-183]()

### Configuration Modes

The gadget supports two configuration modes, selected via the `--listen` flag:

```mermaid
graph LR
    subgraph "Configuration Selection"
        DEFAULT_MODE["gadget_config_file =<br/>gadget_config_file_script_directory"]
        LISTEN_FLAG["--listen flag?"]
        LISTEN_MODE["gadget_config_file =<br/>gadget_config_file_listen"]
    end
    
    subgraph "Script Directory Mode"
        SD_CONFIG["interaction: 'script-directory'"]
        SD_PATH["path: '/data/local/tmp/android-unpinner'"]
        SD_AUTO["Auto-load all .js files"]
    end
    
    subgraph "Listen Mode"
        L_CONFIG["interaction: 'listen'"]
        L_PORT["address: '0.0.0.0:27042'"]
        L_MANUAL["Manual script injection via frida CLI"]
    end
    
    DEFAULT_MODE --> LISTEN_FLAG
    LISTEN_FLAG -->|No| SD_CONFIG
    LISTEN_FLAG -->|Yes| LISTEN_MODE
    LISTEN_MODE --> L_CONFIG
    
    SD_CONFIG --> SD_PATH
    SD_PATH --> SD_AUTO
    
    L_CONFIG --> L_PORT
    L_PORT --> L_MANUAL
```

**Diagram: Gadget Configuration Mode Selection**

The gadget configuration is deployed as `libgadget.config.so` alongside the gadget binary. In script-directory mode (default), the gadget automatically loads all JavaScript files from `/data/local/tmp/android-unpinner/` upon initialization.

Sources: [android_unpinner/__main__.py:17-18](), [android_unpinner/__main__.py:27](), [android_unpinner/__main__.py:297-310]()

For detailed gadget configuration and deployment workflow, see [Frida Gadget Deployment](#4.3).

## Certificate Unpinning Scripts

The Certificate Unpinning Scripts component contains JavaScript code executed by the Frida gadget within the target application's process. These scripts hook SSL/TLS certificate validation methods to bypass pinning.

### Key Responsibilities

- Hook certificate validation APIs across multiple frameworks
- Override trust manager implementations
- Patch native SSL library functions
- Disable certificate pinning checks

### Script Deployment

Scripts are deployed to the device and automatically loaded by the gadget:

```mermaid
graph TB
    SCRIPTS_DIR["scripts/ directory<br/>(source code)"]
    
    subgraph "Script Files"
        UNPINNER["httptoolkit-unpinner.js<br/>(primary unpinning logic)"]
        HIDE["hide-debugger.js<br/>(anti-debug bypass)"]
    end
    
    SCRIPTS_DIR --> PUSH_CMD["adb push scripts/.<br/>/data/local/tmp/android-unpinner/"]
    
    PUSH_CMD --> DEVICE_DIR["/data/local/tmp/android-unpinner/"]
    
    DEVICE_DIR --> UNPINNER
    DEVICE_DIR --> HIDE
    
    UNPINNER --> GADGET_LOAD["Frida Gadget loads on init"]
    HIDE --> GADGET_LOAD
    
    GADGET_LOAD --> HOOKS["Certificate validation hooks active"]
```

**Diagram: Script Deployment and Loading**

The `copy_files()` function deploys scripts to the device:

```python
# Line 185-190 pseudocode
adb("push {here / 'scripts'}/. /data/local/tmp/android-unpinner/")
active_scripts = adb("shell ls /data/local/tmp/android-unpinner").stdout
# Logs: Active frida scripts: [list of .js files]
```

### Script Execution Context

When the gadget loads, it executes scripts in the context of the target application:

| Context Element | Value |
|-----------------|-------|
| Process | Target application process |
| User | Application UID |
| Working Directory | `/data/data/{package_name}/` |
| Script Directory | `/data/local/tmp/android-unpinner/` |
| JavaScript Engine | V8 or QuickJS (embedded in gadget) |
| Frida API | Full access to Java/Native hooking |

The primary script, `httptoolkit-unpinner.js`, hooks various SSL validation implementations:
- Android framework trust managers
- OkHttp certificate pinners
- Apache HTTP client validators
- Native OpenSSL functions
- Third-party security libraries

Sources: [android_unpinner/__main__.py:185-190](), [README.md:82-83]()

For detailed analysis of hooking strategies and targeted APIs, see [Certificate Unpinning Scripts](#4.4).

## Component Integration

The components are integrated through the main CLI commands, with each command orchestrating a subset of components:

```mermaid
graph TB
    subgraph "CLI Commands"
        ALL["all_cmd()"]
        INSTALL["install_cmd()"]
        PATCH["patch_apks()"]
        PUSH["push_resources()"]
        START["start_app()"]
    end
    
    subgraph "Component Functions"
        PATCH_APK["patch_apk_files()"]
        INSTALL_APK["install_apk()"]
        COPY["copy_files()"]
        START_ON_DEV["start_app_on_device()"]
    end
    
    subgraph "Components Used"
        FRIDA_T["frida_tools.apk"]
        BUILD_T["build_tools"]
        ADB_C["adb()"]
        JDWP_C["JDWPClient"]
    end
    
    ALL --> PATCH_APK
    ALL --> INSTALL_APK
    ALL --> COPY
    ALL --> START_ON_DEV
    
    INSTALL --> INSTALL_APK
    PATCH --> PATCH_APK
    PUSH --> COPY
    START --> START_ON_DEV
    
    PATCH_APK --> FRIDA_T
    PATCH_APK --> BUILD_T
    INSTALL_APK --> ADB_C
    COPY --> ADB_C
    START_ON_DEV --> ADB_C
    START_ON_DEV --> JDWP_C
```

**Diagram: CLI Command to Component Mapping**

The `all` command provides the complete workflow by invoking all components in sequence:

1. **APK Modification**: `patch_apk_files()` → `frida_tools.apk.make_debuggable()` + `build_tools.zipalign()` + `build_tools.sign()`
2. **Device Installation**: `install_apk()` → `adb("install")`
3. **Resource Deployment**: `copy_files()` → `adb("push")` for gadget and scripts
4. **Runtime Injection**: `start_app_on_device()` → `adb("forward")` + `JDWPClient` connection + gadget loading

Sources: [android_unpinner/__main__.py:338-356](), [android_unpinner/__main__.py:359-377](), [android_unpinner/__main__.py:380-393](), [android_unpinner/__main__.py:396-404](), [android_unpinner/__main__.py:407-415]()

## Error Handling and Validation

Each component implements validation and error handling:

```mermaid
graph TB
    subgraph "Device Validation"
        ENSURE["ensure_device_connected()"]
        ADB_STATE["adb('get-state')"]
        CHECK_ERR{CalledProcessError?}
        RAISE_ERR["raise RuntimeError<br/>('No device connected')"]
    end
    
    subgraph "Package Validation"
        PKG_NAME["build_tools.package_name(apk)"]
        GET_PKGS["get_packages()"]
        PKG_EXISTS{"package in packages?"}
        PKG_ERR["raise RuntimeError<br/>('Could not find package')"]
    end
    
    subgraph "JDWP Validation"
        PID_RETRY["for i in range(5)"]
        GET_PID["adb('shell pidof {package}')"]
        PID_ERR{CalledProcessError?}
        SLEEP["sleep(1)"]
        FINAL_ERR["raise (final attempt)"]
    end
    
    ENSURE --> ADB_STATE
    ADB_STATE --> CHECK_ERR
    CHECK_ERR -->|Yes| RAISE_ERR
    
    PKG_NAME --> GET_PKGS
    GET_PKGS --> PKG_EXISTS
    PKG_EXISTS -->|No| PKG_ERR
    
    PID_RETRY --> GET_PID
    GET_PID --> PID_ERR
    PID_ERR -->|Yes, retry < 5| SLEEP
    SLEEP --> GET_PID
    PID_ERR -->|Yes, retry = 5| FINAL_ERR
```

**Diagram: Component-Level Error Handling**

Sources: [android_unpinner/__main__.py:75-79](), [android_unpinner/__main__.py:442-452](), [android_unpinner/__main__.py:202-213]()

## Summary

The four core components work together to enable certificate unpinning on non-rooted devices:

- **JDWP Injection System**: Provides the critical capability to inject native code without root access
- **ADB Integration**: Enables all device communication and file transfer operations
- **Frida Gadget Deployment**: Delivers the runtime instrumentation framework into the app
- **Certificate Unpinning Scripts**: Implements the actual SSL/TLS validation bypasses

This modular architecture allows each component to be developed and tested independently while maintaining clear interfaces between components. The main orchestration in `__main__.py` coordinates these components through well-defined function calls and async workflows.

For implementation details on each component, refer to the respective sub-pages under this section.

Sources: [android_unpinner/__main__.py:1-470](), [README.md:1-94]()

---

