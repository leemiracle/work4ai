<!-- source: DeepWiki mcp.deepwiki.com · repo fkie-cad/friTap · page 3 System Architecture · fetched 2026-11-16 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [agent/ssl_log.ts](agent/ssl_log.ts)
- [agent/util/process_infos.ts](agent/util/process_infos.ts)
- [agent/wine/wine_agent.ts](agent/wine/wine_agent.ts)
- [friTap/_ssl_log.js](friTap/_ssl_log.js)
- [friTap/about.py](friTap/about.py)
- [friTap/friTap.py](friTap/friTap.py)
- [friTap/ssl_logger.py](friTap/ssl_logger.py)
- [package-lock.json](package-lock.json)
- [package.json](package.json)

</details>



## Purpose and Scope

This page provides a high-level architectural overview of friTap, explaining how its components work together to intercept and log SSL/TLS traffic. The architecture follows a **two-process design**: a Python host process that manages the session and outputs, and a Frida JavaScript agent that runs inside the target process to perform the actual interception.

For detailed implementation of specific components, see:
- [Python Host Architecture](#3.1) - Details on `SSL_Logger`, output processors, and session management
- [Frida Agent Architecture](#3.2) - Platform detection, module loading, and agent structure
- [Data Flow and Communication](#3.3) - Message passing and data routing
- [Hooking Strategies](#3.4) - Symbol-based, pattern-based, and offset-based hooking

## Two-Process Architecture

friTap operates across two distinct processes that communicate via Frida's message passing mechanism:

```mermaid
graph TB
    subgraph "Host System (Python Process)"
        CLI["CLI Entry Point<br/>friTap.py::cli()"]
        SSLLogger["SSL_Logger<br/>friTap/ssl_logger.py"]
        FridaConn["Frida Device Connection<br/>frida.get_usb_device() / get_remote_device()"]
        
        subgraph "Output Processors"
            PCAP["PCAP Writer<br/>friTap/pcap.py::PCAP"]
            KeyLog["Keylog File Writer<br/>keylog_file"]
            JSON["JSON Session Data<br/>session_data"]
        end
        
        CLI --> SSLLogger
        SSLLogger --> FridaConn
        SSLLogger --> PCAP
        SSLLogger --> KeyLog
        SSLLogger --> JSON
    end
    
    subgraph "Target Process (Frida Agent)"
        AgentEntry["Agent Entry Point<br/>agent/ssl_log.ts"]
        PlatformDetect["Platform Detection<br/>getDetailedPlatformInfo()"]
        AgentLoader["Agent Loader<br/>load_os_specific_agent()"]
        
        subgraph "Platform Agents"
            LinuxAgent["load_linux_hooking_agent()"]
            WindowsAgent["load_windows_hooking_agent()"]
            AndroidAgent["load_android_hooking_agent()"]
            iOSAgent["load_ios_hooking_agent()"]
            MacOSAgent["load_macos_hooking_agent()"]
            WineAgent["load_wine_hooking_agent()"]
        end
        
        subgraph "SSL/TLS Library Hooks"
            OpenSSLHooks["OpenSSL/BoringSSL Hooks"]
            NSSHooks["NSS Hooks"]
            GnuTLSHooks["GnuTLS Hooks"]
            OtherHooks["WolfSSL, mbedTLS, etc."]
        end
        
        AgentEntry --> PlatformDetect
        PlatformDetect --> AgentLoader
        AgentLoader --> LinuxAgent
        AgentLoader --> WindowsAgent
        AgentLoader --> AndroidAgent
        AgentLoader --> iOSAgent
        AgentLoader --> MacOSAgent
        AgentLoader --> WineAgent
        
        LinuxAgent --> OpenSSLHooks
        LinuxAgent --> NSSHooks
        LinuxAgent --> GnuTLSHooks
        WindowsAgent --> OpenSSLHooks
        AndroidAgent --> OpenSSLHooks
    end
    
    FridaConn -->|"inject script<br/>create_script()"| AgentEntry
    AgentEntry -->|"send() messages"| SSLLogger
    SSLLogger -->|"on_fritap_message()"| AgentEntry
```

**Sources:** [friTap/friTap.py:212-457](), [friTap/ssl_logger.py:46-154](), [agent/ssl_log.ts:1-286]()

The Python host process:
1. **Spawns or attaches** to the target process via Frida
2. **Injects the compiled JavaScript agent** into the target process
3. **Receives messages** from the agent containing intercepted data
4. **Writes output** to PCAP files, keylog files, and JSON files

The Frida agent:
1. **Detects the platform** it's running on
2. **Loads platform-specific hooking code**
3. **Intercepts SSL/TLS library calls** in the target process
4. **Sends intercepted data** back to the Python host

## Platform Detection and Agent Loading

The agent uses a sophisticated platform detection system to determine which hooks to apply:

```mermaid
graph TB
    Start["Agent Entry<br/>agent/ssl_log.ts::load_os_specific_agent()"]
    DetectPlatform["getDetailedPlatformInfo()<br/>agent/util/process_infos.ts"]
    
    CheckWindows{"isWindows()?<br/>Process.platform == 'windows'"}
    CheckAndroid{"isAndroid()?<br/>Java.available && Process.platform == 'linux'"}
    CheckWine{"isWine()?<br/>ntdll.dll.so present"}
    CheckLinux{"isLinux()?<br/>Process.platform == 'linux'"}
    CheckiOS{"isiOS()?<br/>UIKit framework present"}
    CheckMacOS{"isMacOS()?<br/>AppKit framework present"}
    
    LoadWindows["load_windows_hooking_agent()"]
    LoadAndroid["load_android_hooking_agent()"]
    LoadWine["load_wine_hooking_agent()"]
    LoadLinux["load_linux_hooking_agent()"]
    LoadiOS["load_ios_hooking_agent()"]
    LoadMacOS["load_macos_hooking_agent()"]
    
    LoadLSASS["load_windows_lsass_agent()<br/>if install_lsass_hook == true"]
    
    UnknownPlatform["log('Error: not supported platform!')"]
    
    Start --> DetectPlatform
    DetectPlatform --> CheckWindows
    
    CheckWindows -->|"Yes"| LoadLSASS
    LoadLSASS --> LoadWindows
    CheckWindows -->|"No"| CheckAndroid
    
    CheckAndroid -->|"Yes"| LoadAndroid
    CheckAndroid -->|"No"| CheckWine
    
    CheckWine -->|"Yes (experimental)"| LoadWine
    CheckWine -->|"No"| CheckLinux
    
    CheckLinux -->|"Yes"| LoadLinux
    CheckLinux -->|"No"| CheckiOS
    
    CheckiOS -->|"Yes"| LoadiOS
    CheckiOS -->|"No"| CheckMacOS
    
    CheckMacOS -->|"Yes"| LoadMacOS
    CheckMacOS -->|"No"| UnknownPlatform
```

**Sources:** [agent/ssl_log.ts:206-274](), [agent/util/process_infos.ts:10-327]()

### Platform Detection Logic

The detection functions check multiple indicators to identify the platform:

| Platform | Primary Check | Secondary Checks | Key Functions |
|----------|--------------|------------------|---------------|
| **Windows** | `Process.platform == "windows"` | None required | `isWindows()` |
| **Android** | `Java.available && Process.platform == "linux"` | `Java.androidVersion` test | `isAndroid()` |
| **Linux** | `Process.platform == "linux"` | `!Java.available` | `isLinux()` |
| **iOS** | `Process.platform == "darwin"` | `ObjC.classes.UIApplication` present | `isiOS()` |
| **macOS** | `Process.platform == "darwin"` | `ObjC.classes.NSApplication` present | `isMacOS()` |
| **Wine** | `Process.platform == "linux"` | `ntdll.dll.so` module loaded | `isWine()` |

**Sources:** [agent/util/process_infos.ts:10-260]()

## Component Overview

### Python Host Components

The Python host is centered around the `SSL_Logger` class, which orchestrates all operations:

```mermaid
graph LR
    subgraph "SSL_Logger Class (ssl_logger.py)"
        Init["__init__()<br/>Initialize configuration"]
        StartSession["start_fritap_session()<br/>Attach or spawn process"]
        OnMessage["on_fritap_message()<br/>Handle incoming data"]
        Instrument["instrument()<br/>Inject agent script"]
        
        Init --> StartSession
        StartSession --> Instrument
        Instrument --> OnMessage
    end
    
    subgraph "Output Handlers"
        PCAPObj["PCAP object<br/>self.pcap_obj"]
        KeylogFile["Keylog file<br/>self.keylog_file"]
        JSONData["Session data<br/>self.session_data"]
    end
    
    subgraph "Configuration"
        Offsets["Custom offsets<br/>self.offsets_data"]
        Patterns["Byte patterns<br/>self.pattern_data"]
        CustomScript["Custom hook script<br/>self.custom_hook_script"]
    end
    
    OnMessage --> PCAPObj
    OnMessage --> KeylogFile
    OnMessage --> JSONData
    
    Init --> Offsets
    Init --> Patterns
    Init --> CustomScript
```

**Sources:** [friTap/ssl_logger.py:46-226]()

Key responsibilities of `SSL_Logger`:

1. **Session Management**: Connects to the target via Frida, spawns or attaches to processes
2. **Script Injection**: Loads and injects the compiled JavaScript agent
3. **Message Routing**: Receives messages from the agent and routes them to appropriate handlers
4. **Output Generation**: Writes PCAP, keylog, and JSON files
5. **Lifecycle Management**: Handles cleanup on exit or detach

### Frida Agent Components

The agent follows a modular architecture organized by platform:

```mermaid
graph TB
    subgraph "Agent Core (agent/ssl_log.ts)"
        GlobalConfig["Global Configuration<br/>offsets, patterns, flags"]
        LoaderFunc["load_os_specific_agent()"]
    end
    
    subgraph "Platform-Specific Agents"
        LinuxMod["linux/linux_agent.ts<br/>load_linux_hooking_agent()"]
        WindowsMod["windows/windows_agent.ts<br/>load_windows_hooking_agent()"]
        AndroidMod["android/android_agent.ts<br/>load_android_hooking_agent()"]
        iOSMod["ios/ios_agent.ts<br/>load_ios_hooking_agent()"]
        MacOSMod["macos/macos_agent.ts<br/>load_macos_hooking_agent()"]
        WineMod["wine/wine_agent.ts<br/>load_wine_hooking_agent()"]
    end
    
    subgraph "SSL/TLS Library Implementations"
        OpenSSLLib["ssl_lib/openssl_boringssl.ts"]
        NSSLib["ssl_lib/nss.ts"]
        GnuTLSLib["ssl_lib/gnutls.ts"]
        WolfSSLLib["ssl_lib/wolfssl.ts"]
        RustlsLib["ssl_lib/rustls.ts"]
        OtherLibs["ssl_lib/mbedTLS.ts, s2n.ts, etc."]
    end
    
    subgraph "Shared Utilities"
        ModuleMapping["shared/shared_structures.ts<br/>module_library_mapping"]
        SharedFuncs["shared/shared_functions.ts<br/>ssl_library_loader()"]
        ProcessInfo["util/process_infos.ts<br/>isWindows(), isAndroid(), etc."]
    end
    
    GlobalConfig --> LoaderFunc
    LoaderFunc --> ProcessInfo
    ProcessInfo --> LinuxMod
    ProcessInfo --> WindowsMod
    ProcessInfo --> AndroidMod
    
    LinuxMod --> SharedFuncs
    WindowsMod --> SharedFuncs
    SharedFuncs --> ModuleMapping
    
    ModuleMapping --> OpenSSLLib
    ModuleMapping --> NSSLib
    ModuleMapping --> GnuTLSLib
```

**Sources:** [agent/ssl_log.ts:1-286](), [agent/linux/linux_agent.ts](), [agent/windows/windows_agent.ts]()

## Module Library Mapping System

Each platform agent defines a set of regular expressions that map loaded modules to hooking functions:

```mermaid
graph LR
    subgraph "Module Detection"
        EnumerateModules["Process.enumerateModules()<br/>Get all loaded modules"]
        ModuleList["Module List<br/>Array of module names"]
    end
    
    subgraph "Pattern Matching"
        Mapping["module_library_mapping<br/>platform → regex patterns"]
        RegexTest["Test each module name<br/>against regex patterns"]
    end
    
    subgraph "Hook Execution"
        InvokeHook["invokeHookingFunction()<br/>Call matched hook"]
        LibraryHook["Library-specific hook<br/>e.g., boring_execute()"]
    end
    
    subgraph "Dynamic Loader Hooks"
        DlopenHook["Hook dlopen() on Linux"]
        LoadLibHook["Hook LoadLibraryExW() on Windows"]
        AndroidDlopen["Hook android_dlopen_ext() on Android"]
    end
    
    EnumerateModules --> ModuleList
    ModuleList --> RegexTest
    Mapping --> RegexTest
    RegexTest -->|"Match found"| InvokeHook
    InvokeHook --> LibraryHook
    
    DlopenHook -->|"New module loaded"| RegexTest
    LoadLibHook -->|"New DLL loaded"| RegexTest
    AndroidDlopen -->|"New .so loaded"| RegexTest
```

**Sources:** [agent/shared/shared_structures.ts](), [agent/shared/shared_functions.ts]()

Example pattern mappings from the Linux agent:

```typescript
// From linux_agent.ts
const linux_mapping: Array<[RegExp, ModuleHookingType, string?]> = [
    [/.*libssl\.so.*/, invokeHookingFunction(boring_execute)],
    [/.*libgnutls\.so.*/, invokeHookingFunction(gnutls_execute)],
    [/.*libnspr[0-9]?\.so/, invokeHookingFunction(nss_execute)],
    [/.*wolfssl\.so.*/, invokeHookingFunction(wolfssl_execute)],
    // ... more patterns
];
```

This dual-phase detection strategy (static + dynamic) ensures that friTap can hook libraries loaded at any time during the application's lifecycle.

**Sources:** [agent/linux/linux_agent.ts](), [agent/shared/shared_structures.ts]()

## Configuration Flow

Configuration data flows from the command-line arguments through the Python host into the Frida agent:

```mermaid
sequenceDiagram
    participant CLI as "CLI Arguments<br/>friTap.py"
    participant Logger as "SSL_Logger<br/>__init__()"
    participant Script as "Frida Script<br/>instrument()"
    participant Agent as "Agent Code<br/>ssl_log.ts"
    
    CLI->>Logger: Initialize with parameters<br/>(offsets, patterns, flags)
    Logger->>Logger: Load offset/pattern files<br/>init_fritap()
    Logger->>Script: Inject agent script<br/>process.create_script()
    Script->>Agent: Load agent code
    
    Agent->>Logger: send("offset_hooking")
    Logger->>Agent: recv() with offsets_data
    
    Agent->>Logger: send("pattern_hooking")
    Logger->>Agent: recv() with pattern_data
    
    Agent->>Logger: send("experimental")
    Logger->>Agent: recv() with experimental flag
    
    Agent->>Logger: send("defaultFD")
    Logger->>Agent: recv() with enable_default_fd
    
    Agent->>Logger: send("socket_tracing")
    Logger->>Agent: recv() with socket_trace
    
    Agent->>Logger: send("anti")
    Logger->>Agent: recv() with anti_root
    
    Note over Agent: Configuration complete,<br/>begin hooking
```

**Sources:** [friTap/ssl_logger.py:175-215](), [agent/ssl_log.ts:134-178]()

The configuration exchange uses Frida's `send()` and `recv()` mechanism to pass data from Python to JavaScript. The agent sends placeholder messages, and the Python host responds with the actual configuration values.

## Process Attachment Strategies

friTap supports multiple attachment strategies depending on the use case:

| Strategy | CLI Flag | Use Case | Implementation |
|----------|----------|----------|----------------|
| **Attach to PID** | `fritap <pid>` | Attach to running process | `device.attach(pid)` |
| **Attach by name** | `fritap <process_name>` | Find and attach by name | `device.attach(process_name)` |
| **Spawn process** | `fritap -s <executable>` | Start process under instrumentation | `device.spawn() → device.attach()` |
| **Spawn gating** | `--enable_spawn_gating` | Catch child processes | `device.enable_spawn_gating()` |
| **Child gating** | `--enable_child_gating` | Intercept forked children | `process.on('child-added')` |

**Sources:** [friTap/ssl_logger.py:679-854](), [friTap/friTap.py:368-372]()

### Multi-Process Support

For applications that spawn multiple processes (e.g., Chrome with renderer processes, Android apps with services):

```mermaid
graph TB
    MainProcess["Main Target Process<br/>Attached via device.attach()"]
    SpawnGating["Spawn Gating Enabled<br/>device.enable_spawn_gating()"]
    ChildGating["Child Gating Enabled<br/>process.on('child-added')"]
    
    SpawnCallback["on_spawn_added()<br/>Filter by spawn.identifier"]
    ChildCallback["on_child_added()<br/>Attach to child.pid"]
    
    FilterMatch{"Matches target app?<br/>_should_instrument_spawn()"}
    InstrumentChild["instrument()<br/>Inject agent into child"]
    ResumeChild["device.resume(pid)"]
    
    MainProcess --> SpawnGating
    MainProcess --> ChildGating
    
    SpawnGating --> SpawnCallback
    ChildGating --> ChildCallback
    
    SpawnCallback --> FilterMatch
    FilterMatch -->|"Yes"| InstrumentChild
    FilterMatch -->|"No"| ResumeChild
    
    ChildCallback --> InstrumentChild
    InstrumentChild --> ResumeChild
```

**Sources:** [friTap/ssl_logger.py:582-620]()

The `_should_instrument_spawn()` function filters spawned processes to avoid instrumenting unrelated system processes, which was a key improvement to prevent the system from hanging when using spawn gating.

## Windows LSASS Hooking

Windows requires special handling for Schannel/SSPI due to key isolation in the LSASS (Local Security Authority Subsystem Service) process:

```mermaid
graph TB
    MainSession["Main friTap Session<br/>friTap.py::cli()"]
    CheckWindows{"Running on Windows?<br/>are_we_running_on_windows()"}
    CheckMobile{"Mobile flag (-m)?"}
    CheckNoLSASS{"--no-lsass flag?"}
    
    HookLSASS["hook_lsass()<br/>Start LSASS hook"]
    LsassManager["LsassHookManager<br/>Background thread"]
    LsassLogger["SSL_Logger for LSASS<br/>Separate instance"]
    LsassAgent["Agent in LSASS process<br/>Windows SSPI hooks"]
    
    SkipLSASS["install_lsass_hook = False"]
    
    MainTargetLogger["SSL_Logger for main target<br/>install_lsass_hook parameter"]
    
    MainSession --> CheckWindows
    CheckWindows -->|"Yes"| CheckMobile
    CheckWindows -->|"No"| SkipLSASS
    
    CheckMobile -->|"No (Desktop)"| CheckNoLSASS
    CheckMobile -->|"Yes"| SkipLSASS
    
    CheckNoLSASS -->|"Not set"| HookLSASS
    CheckNoLSASS -->|"Set"| SkipLSASS
    
    HookLSASS --> LsassManager
    LsassManager --> LsassLogger
    LsassLogger --> LsassAgent
    
    SkipLSASS --> MainTargetLogger
    HookLSASS --> MainTargetLogger
```

**Sources:** [friTap/friTap.py:31-188](), [friTap/friTap.py:313-327]()

The LSASS hook runs in a separate background thread (`LsassHookManager`) with its own `SSL_Logger` instance. This dual-hooking strategy is necessary because Windows stores TLS keys in LSASS, separate from the application process.

## Compilation and Deployment

The TypeScript agent is compiled to JavaScript before deployment:

```mermaid
graph LR
    subgraph "Build Time"
        TSSource["TypeScript Source<br/>agent/ssl_log.ts"]
        FridaCompile["frida-compile<br/>npm run build"]
        JSBundle["Compiled JavaScript<br/>friTap/_ssl_log.js"]
    end
    
    subgraph "Runtime"
        PythonHost["Python Host<br/>SSL_Logger"]
        LoadScript["Load compiled JS<br/>get_fritap_frida_script()"]
        InjectTarget["Inject into target<br/>process.create_script()"]
    end
    
    TSSource --> FridaCompile
    FridaCompile --> JSBundle
    JSBundle --> LoadScript
    PythonHost --> LoadScript
    LoadScript --> InjectTarget
```

**Sources:** [package.json:8-10](), [friTap/ssl_logger.py:236-241]()

The build process uses `frida-compile` to bundle all TypeScript modules into a single JavaScript file (`_ssl_log.js`) that is then read by the Python host and injected into the target process. For Frida versions < 17, a legacy bundle (`_ssl_log_legacy.js`) is used instead.

---

