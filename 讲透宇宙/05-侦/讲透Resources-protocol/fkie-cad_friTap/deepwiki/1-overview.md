<!-- source: DeepWiki mcp.deepwiki.com · repo fkie-cad/friTap · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/_config.yml](docs/_config.yml)
- [docs/examples/index.md](docs/examples/index.md)
- [docs/index.md](docs/index.md)
- [docs/platforms/android.md](docs/platforms/android.md)
- [friTap/_ssl_log.js](friTap/_ssl_log.js)
- [friTap/about.py](friTap/about.py)
- [friTap/friTap.py](friTap/friTap.py)
- [friTap/ssl_logger.py](friTap/ssl_logger.py)
- [package.json](package.json)

</details>



This document provides a high-level introduction to friTap's architecture, core components, and operational model. For platform-specific details, see sections [4](#4), [4.1](#4.1), [4.2](#4.2), [4.3](#4.3), and [4.4](#4.4). For SSL/TLS library implementation details, see section [5](#5). For advanced features like pattern-based hooking and multi-process support, see sections [6](#6) and [6.1](#6.1).

## Purpose and Scope

friTap is a dynamic instrumentation tool for intercepting and decrypting SSL/TLS traffic in real-time. It operates by injecting a Frida agent into target processes to hook SSL/TLS library functions, extract encryption keys, and capture plaintext data before encryption or after decryption. The system supports automated library detection, multiple hooking strategies, and cross-platform operation.

Key capabilities:
- **Real-time key extraction** via `SSL_CTX_set_keylog_callback` injection and similar mechanisms
- **Traffic decryption** by hooking `SSL_read`/`SSL_write` functions and their equivalents
- **Cross-platform operation** with platform-specific agents for Linux, Windows, Android, iOS, and macOS
- **Multi-library support** covering OpenSSL, BoringSSL, NSS, GnuTLS, Schannel, Conscrypt, and others
- **Flexible hooking** using symbol-based, pattern-based, or offset-based address resolution

Sources: [README.md:11-18](), [README.md:20-30]()

## System Architecture Overview

### Two-Process Model

friTap operates using a two-process architecture where the Python host process manages the session and output, while the Frida JavaScript agent executes inside the target process to perform actual interception.

**Architecture Diagram: Two-Process Model**

```mermaid
graph TB
    subgraph HostProcess["Host Process (Python)"]
        CLI["`friTap.py
        CLI Entry Point`"]
        SSLLogger["`SSL_Logger
        Session Manager`"]
        FridaDevice["`frida.Device
        Connection`"]
        PCAPWriter["`PCAP
        pcap.py`"]
        KeylogWriter["`Keylog Writer
        NSS Key Log Format`"]
        JSONWriter["`JSON Writer
        Session Metadata`"]
    end
    
    subgraph TargetProcess["Target Process (Instrumented)"]
        FridaAgent["`_ssl_log.js
        Compiled Agent`"]
        PlatformLoader["`load_os_specific_agent
        Platform Detection`"]
        LibraryHooks["`Library Hooks
        OpenSSL/BoringSSL/NSS/etc.`"]
        SSLFunctions["`SSL_read/SSL_write
        Target Functions`"]
    end
    
    subgraph TargetApp["Target Application"]
        AppCode["Application Code"]
        SSLLib["SSL/TLS Library"]
    end
    
    CLI --> SSLLogger
    SSLLogger --> FridaDevice
    FridaDevice -->|"inject"| FridaAgent
    
    FridaAgent --> PlatformLoader
    PlatformLoader --> LibraryHooks
    LibraryHooks -->|"Interceptor.attach"| SSLFunctions
    
    SSLFunctions --> SSLLib
    SSLLib --> AppCode
    
    FridaAgent -->|"send() messages"| SSLLogger
    SSLLogger -->|"datalog"| PCAPWriter
    SSLLogger -->|"keylog"| KeylogWriter
    SSLLogger -->|"metadata"| JSONWriter
```

Sources: [friTap/friTap.py:1-467](), [friTap/ssl_logger.py:46-155]()

### Component Relationships

The system consists of three primary subsystems that communicate via Frida's message passing infrastructure:

**Component Interaction Diagram**

```mermaid
graph LR
    subgraph UserInterface["User Interface"]
        CLICommand["fritap command"]
        PythonAPI["`SSL_Logger API
        friTap.ssl_logger`"]
    end
    
    subgraph HostSubsystem["Host Subsystem"]
        SessionMgmt["`start_fritap_session()
        SSL_Logger.start_fritap_session`"]
        MessageRouter["`on_fritap_message()
        Message Handler`"]
        OutputMgmt["`Output Managers
        PCAP/Keylog/JSON`"]
    end
    
    subgraph AgentSubsystem["Agent Subsystem"]
        AgentCore["`ssl_log.ts
        Agent Entry Point`"]
        ModuleMapper["`module_library_mapping
        Regex-based Routing`"]
        HookExec["`Library-specific Hooks
        Hook Execution`"]
    end
    
    subgraph TargetSubsystem["Target Application"]
        SSLCalls["`SSL API Calls
        read/write/handshake`"]
    end
    
    CLICommand --> SessionMgmt
    PythonAPI --> SessionMgmt
    SessionMgmt --> AgentCore
    
    AgentCore --> ModuleMapper
    ModuleMapper --> HookExec
    HookExec --> SSLCalls
    
    HookExec -->|"message payload"| MessageRouter
    MessageRouter --> OutputMgmt
```

Sources: [friTap/friTap.py:212-456](), [friTap/ssl_logger.py:381-561]()

## Key Components

### Host Components (Python)

The Python host process manages the friTap session lifecycle and output processing.

| Component | File Location | Primary Responsibilities |
|-----------|---------------|--------------------------|
| **CLI Entry Point** | `friTap/friTap.py` | Argument parsing, command-line interface, signal handling |
| **SSL_Logger** | `friTap/ssl_logger.py:46-1049` | Session management, Frida connection, agent injection |
| **PCAP Writer** | `friTap/pcap.py` | TCP/IP packet reconstruction, PCAP file generation |
| **Message Handler** | `friTap/ssl_logger.py:381-561` | Routes messages from agent to appropriate output writers |
| **Android Manager** | `friTap/android.py` | ADB integration, frida-server management, tcpdump deployment |
| **LSASS Hook Manager** | `friTap/friTap.py:31-157` | Windows LSASS process hooking in background thread |

**SSL_Logger Class Structure**

The `SSL_Logger` class in `friTap/ssl_logger.py` serves as the main orchestrator:

```mermaid
graph TB
    subgraph SSL_Logger["SSL_Logger Class"]
        Init["`__init__()
        Configuration & Setup`"]
        StartSession["`start_fritap_session()
        Frida Injection`"]
        OnMessage["`on_fritap_message()
        Message Routing`"]
        Instrument["`instrument()
        Agent Load & Setup`"]
        Cleanup["`cleanup()
        Resource Cleanup`"]
    end
    
    subgraph Dependencies["Dependencies"]
        FridaDevice["`frida.Device
        Connection Handle`"]
        PCAPObj["`PCAP Instance
        Traffic Writer`"]
        KeylogFile["`Keylog File
        Key Material`"]
        JSONFile["`JSON File
        Session Metadata`"]
    end
    
    Init --> StartSession
    StartSession --> Instrument
    Instrument --> OnMessage
    OnMessage --> PCAPObj
    OnMessage --> KeylogFile
    OnMessage --> JSONFile
    
    StartSession --> FridaDevice
```

Sources: [friTap/ssl_logger.py:46-155](), [friTap/ssl_logger.py:571-702]()

### Agent Components (JavaScript/TypeScript)

The Frida agent executes inside the target process and performs actual SSL/TLS interception.

| Component | Source File | Compiled Output | Purpose |
|-----------|------------|-----------------|---------|
| **Agent Entry** | `agent/ssl_log.ts` | `friTap/_ssl_log.js` | Main entry point, platform detection |
| **Platform Loaders** | `agent/ssl_log.ts` | `friTap/_ssl_log.js` | Functions like `load_linux_hooking_agent()`, `load_windows_hooking_agent()` |
| **Library Handlers** | `agent/shared/` | `friTap/_ssl_log.js` | OpenSSL, BoringSSL, NSS, GnuTLS, etc. implementations |
| **Pattern Matcher** | `agent/shared/pattern_based_hooking.ts` | `friTap/_ssl_log.js` | Memory scanning for stripped libraries |
| **Module Detector** | `agent/ssl_log.ts` | `friTap/_ssl_log.js` | `ssl_library_loader()`, static and dynamic module detection |

**Agent Initialization Flow**

```mermaid
graph TB
    AgentEntry["`rpc.exports
        Entry Point`"]
    PlatformDetect["`getDetailedPlatformInfo()
        Detect OS & Framework`"]
    LoadAgent{"`Platform Type?`"}
    
    LinuxAgent["`load_linux_hooking_agent()`"]
    WindowsAgent["`load_windows_hooking_agent()`"]
    AndroidAgent["`load_android_hooking_agent()`"]
    iOSAgent["`load_ios_hooking_agent()`"]
    MacOSAgent["`load_macos_hooking_agent()`"]
    
    ModuleMapping["`module_library_mapping
        Regex → Hook Function Map`"]
    SSLLoader["`ssl_library_loader()
        Enumerate & Match Modules`"]
    ExecuteHooks["`Execute Library Hooks
        Symbol/Pattern/Offset Based`"]
    
    AgentEntry --> PlatformDetect
    PlatformDetect --> LoadAgent
    
    LoadAgent -->|"Linux"| LinuxAgent
    LoadAgent -->|"Windows"| WindowsAgent
    LoadAgent -->|"Android"| AndroidAgent
    LoadAgent -->|"iOS"| iOSAgent
    LoadAgent -->|"macOS"| MacOSAgent
    
    LinuxAgent --> ModuleMapping
    WindowsAgent --> ModuleMapping
    AndroidAgent --> ModuleMapping
    iOSAgent --> ModuleMapping
    MacOSAgent --> ModuleMapping
    
    ModuleMapping --> SSLLoader
    SSLLoader --> ExecuteHooks
```

Sources: [friTap/_ssl_log.js:1-10](), [package.json:1-36]()

## Data Flow

friTap captures data at three interception points and routes it through a message-based pipeline.

**Data Flow Pipeline**

```mermaid
graph LR
    subgraph Interception["Interception Points"]
        ReadHook["`SSL_read Hook
            Interceptor.attach`"]
        WriteHook["`SSL_write Hook
            Interceptor.attach`"]
        KeyHook["`Key Callback
            SSL_CTX_set_keylog_callback`"]
    end
    
    subgraph Capture["Data Capture"]
        PlaintextRX["Plaintext RX Data"]
        PlaintextTX["Plaintext TX Data"]
        KeyMaterial["`Key Material
            CLIENT_RANDOM/secrets`"]
        SocketInfo["`Socket Metadata
            getpeername/getsockname`"]
    end
    
    subgraph Messaging["Message Formation"]
        DatalogMsg["`datalog Message
            contentType: datalog`"]
        KeylogMsg["`keylog Message
            contentType: keylog`"]
    end
    
    subgraph HostProcessing["Host Processing"]
        MessageHandler["`on_fritap_message()
            Message Router`"]
        PCAPOut["PCAP Writer"]
        KeylogOut["Keylog Writer"]
        JSONOut["JSON Writer"]
    end
    
    ReadHook --> PlaintextRX
    WriteHook --> PlaintextTX
    KeyHook --> KeyMaterial
    
    ReadHook --> SocketInfo
    WriteHook --> SocketInfo
    
    PlaintextRX --> DatalogMsg
    PlaintextTX --> DatalogMsg
    KeyMaterial --> KeylogMsg
    SocketInfo --> DatalogMsg
    
    DatalogMsg -->|"send()"| MessageHandler
    KeylogMsg -->|"send()"| MessageHandler
    
    MessageHandler -->|"contentType: datalog"| PCAPOut
    MessageHandler -->|"contentType: keylog"| KeylogOut
    MessageHandler --> JSONOut
```

**Message Payload Structure**

Messages sent from the agent to the host follow this structure:

| Field | Type | Source | Purpose |
|-------|------|--------|---------|
| `contentType` | string | Agent | Message type: `"datalog"`, `"keylog"`, `"console"`, `"console_dev"` |
| `function` | string | Agent | Intercepted function name (e.g., `"SSL_read"`) |
| `ssl_session_id` | string | Agent | SSL session identifier |
| `src_addr` | bytes | `getpeername()` | Source IP address |
| `src_port` | int | Socket info | Source port |
| `dst_addr` | bytes | `getsockname()` | Destination IP address |
| `dst_port` | int | Socket info | Destination port |
| `ss_family` | int | Socket info | Address family (AF_INET/AF_INET6) |
| `keylog` | string | Key callback | NSS Key Log formatted string |

Sources: [friTap/ssl_logger.py:381-561](), [friTap/ssl_logger.py:419-535]()

## Supported Platforms and Libraries

### Platform Support Matrix

```mermaid
graph TB
    subgraph Platforms["Supported Platforms"]
        Linux["Linux Platform"]
        Windows["Windows Platform"]
        Android["Android Platform"]
        iOS["iOS Platform"]
        MacOS["macOS Platform"]
    end
    
    subgraph AgentLoaders["Agent Loaders"]
        LoadLinux["`load_linux_hooking_agent()`"]
        LoadWindows["`load_windows_hooking_agent()
        + load_windows_lsass_agent()`"]
        LoadAndroid["`load_android_hooking_agent()`"]
        LoadiOS["`load_ios_hooking_agent()`"]
        LoadMacOS["`load_macos_hooking_agent()`"]
    end
    
    subgraph DynamicLoaders["Dynamic Library Interceptors"]
        DlopenHook["`dlopen Hook
        Linux/iOS/macOS`"]
        LoadLibHook["`LoadLibraryExW Hook
        Windows`"]
        AndroidDlopenHook["`android_dlopen_ext Hook
        Android`"]
    end
    
    Linux --> LoadLinux
    Windows --> LoadWindows
    Android --> LoadAndroid
    iOS --> LoadiOS
    MacOS --> LoadMacOS
    
    LoadLinux --> DlopenHook
    LoadWindows --> LoadLibHook
    LoadAndroid --> AndroidDlopenHook
    LoadiOS --> DlopenHook
    LoadMacOS --> DlopenHook
```

### Library Support Overview

friTap supports multiple SSL/TLS libraries through a unified hooking interface. Each library has platform-specific implementations.

**Cross-Platform Libraries:**
- **OpenSSL/BoringSSL**: Symbol-based and callback injection (`SSL_CTX_set_keylog_callback`)
- **NSS**: Symbol-based hooking of `PR_Write`, `PR_Read`, and key logging functions
- **GnuTLS**: Symbol-based hooking of `gnutls_record_send`, `gnutls_record_recv`
- **WolfSSL**: Symbol-based hooking of `wolfSSL_read`, `wolfSSL_write`
- **mbedTLS**: Symbol-based hooking of `mbedtls_ssl_read`, `mbedtls_ssl_write`

**Platform-Specific Libraries:**
- **Schannel** (Windows): LSASS hooking via `LsassHookManager` for key isolation
- **Conscrypt** (Android): Java and native layer hooks
- **SecureTransport** (iOS/macOS): Not currently supported

**Modern/Specialized Libraries:**
- **Rustls**: Pattern-based hooking and callback injection
- **S2N-TLS**: Symbol-based hooking
- **Go TLS**: Key extraction only
- **Cronet/Flutter**: Pattern-based hooking for statically-linked BoringSSL

Sources: [README.md:155-176]()

## How It Works

### Execution Flow

**Complete Execution Flow Diagram**

```mermaid
graph TB
    Start["User executes fritap command"]
    ParseArgs["`ArgParser.parse_args()
        CLI Argument Parsing`"]
    CreateLogger["`SSL_Logger.__init__()
        Initialize Configuration`"]
    
    DetectPlatform{"`Platform Type?`"}
    
    SetupLSASS["`hook_lsass()
        Windows LSASS Hook`"]
    
    StartSession["`start_fritap_session()
        Begin Frida Session`"]
    
    AttachOrSpawn{"`spawn flag?`"}
    
    AttachProcess["`device.attach(pid)
        Attach to Process`"]
    SpawnProcess["`device.spawn(app)
        Spawn New Process`"]
    
    InjectAgent["`instrument()
        Load _ssl_log.js`"]
    
    PlatformDetectAgent["`getDetailedPlatformInfo()
        Detect Platform in Agent`"]
    
    LoadPlatformAgent["`load_*_hooking_agent()
        Load Platform Agent`"]
    
    EnumerateModules["`Process.enumerateModules()
        Static Module Scan`"]
    
    HookDynamic["`Hook dlopen/LoadLibrary
        Dynamic Module Detection`"]
    
    MatchLibraries["`ssl_library_loader()
        Match via Regex Patterns`"]
    
    ExecuteHooks["`Execute Library Hooks
        Symbol/Pattern/Offset`"]
    
    InterceptTraffic["Intercept SSL_read/SSL_write"]
    
    SendMessage["`send() message
        Agent to Host`"]
    
    RouteMessage["`on_fritap_message()
        Route to Outputs`"]
    
    WriteOutput["Write PCAP/Keylog/JSON"]
    
    Start --> ParseArgs
    ParseArgs --> CreateLogger
    CreateLogger --> DetectPlatform
    
    DetectPlatform -->|"Windows & Desktop"| SetupLSASS
    DetectPlatform -->|"Other"| StartSession
    SetupLSASS --> StartSession
    
    StartSession --> AttachOrSpawn
    
    AttachOrSpawn -->|"spawn=True"| SpawnProcess
    AttachOrSpawn -->|"spawn=False"| AttachProcess
    
    SpawnProcess --> InjectAgent
    AttachProcess --> InjectAgent
    
    InjectAgent --> PlatformDetectAgent
    PlatformDetectAgent --> LoadPlatformAgent
    LoadPlatformAgent --> EnumerateModules
    LoadPlatformAgent --> HookDynamic
    
    EnumerateModules --> MatchLibraries
    HookDynamic --> MatchLibraries
    
    MatchLibraries --> ExecuteHooks
    ExecuteHooks --> InterceptTraffic
    
    InterceptTraffic --> SendMessage
    SendMessage --> RouteMessage
    RouteMessage --> WriteOutput
```

Sources: [friTap/friTap.py:212-456](), [friTap/ssl_logger.py:571-702]()

### Hooking Strategy Selection

friTap employs three hooking strategies with automatic fallback:

**Hooking Strategy Decision Tree**

```mermaid
graph TB
    Start["Library Detected"]
    CheckSymbols{"`Module.getExportByName()
        Symbols Available?`"}
    
    SymbolHook["`Symbol-Based Hooking
        Fastest & Most Reliable`"]
    
    CheckPatterns{"`Patterns Configured?
        --patterns flag`"}
    
    PatternHook["`Pattern-Based Hooking
        Memory.scan() with Patterns`"]
    
    CheckOffsets{"`Offsets Configured?
        --offsets flag`"}
    
    OffsetHook["`Offset-Based Hooking
        Base Address + Offset`"]
    
    Fail["Hooking Failed"]
    
    Success["Hook Installed"]
    
    Start --> CheckSymbols
    
    CheckSymbols -->|"Yes"| SymbolHook
    CheckSymbols -->|"No"| CheckPatterns
    
    SymbolHook --> Success
    
    CheckPatterns -->|"Yes"| PatternHook
    CheckPatterns -->|"No"| CheckOffsets
    
    PatternHook --> Success
    
    CheckOffsets -->|"Yes"| OffsetHook
    CheckOffsets -->|"No"| Fail
    
    OffsetHook --> Success
```

**Strategy Characteristics:**

| Strategy | Method | Use Case | Performance | Reliability |
|----------|--------|----------|-------------|-------------|
| **Symbol-Based** | `Module.getExportByName(name)` | Libraries with exported symbols | Fast | High |
| **Pattern-Based** | `Memory.scan(pattern)` | Stripped/statically-linked libraries | Slow | Medium |
| **Offset-Based** | `base.add(offset)` | Known library versions | Fast | High (if correct offset) |

Sources: [friTap/ssl_logger.py:175-215](), [friTap/ssl_logger.py:196-198]()

## Output Formats

friTap generates multiple output formats depending on command-line flags:

### NSS Key Log Format

When `-k` or `--keylog` flag is specified, keys are written in NSS Key Log format compatible with Wireshark:

```
CLIENT_RANDOM <client_random_hex> <master_secret_hex>
```

This format is written to the keylog file on each key extraction and can be loaded into Wireshark for offline decryption.

### PCAP Format

When `-p` or `--pcap` flag is specified, the `PCAP` class in `friTap/pcap.py` reconstructs TCP/IP packets containing the plaintext data. The PCAP file includes:
- Ethernet layer (dummy MAC addresses)
- IP layer (actual source/destination from socket info)
- TCP layer (actual ports from socket info)
- Payload (decrypted plaintext)

### JSON Format

When `-j` or `--json` flag is specified, session metadata is written including:
- Session start/end times
- Target application details
- Connection records (source/destination, timestamps)
- Key extraction events
- Error logs
- Statistics (total sessions, bytes captured, libraries detected)

### Live Mode

When `-l` or `--live` flag is specified, a named pipe `/tmp/sharkfin` is created. Wireshark can read from this pipe for real-time traffic analysis. The pipe uses the same PCAP format as file output.

Sources: [friTap/ssl_logger.py:199-214](), [friTap/pcap.py](), [friTap/ssl_logger.py:119-141]()

## Session Lifecycle

The complete session lifecycle from initialization to cleanup:

**Session Lifecycle Diagram**

```mermaid
graph TB
    Init["`SSL_Logger.__init__()
        Load Configuration`"]
    
    InitFriTap["`init_fritap()
        Setup PCAP/Keylog/JSON`"]
    
    StartSession["`start_fritap_session()
        Connect to Frida`"]
    
    InstallSignal["`install_signal_handler()
        Handle Ctrl+C`"]
    
    Instrument["`instrument()
        Load & Execute Agent`"]
    
    MainLoop["Main Loop: Wait for Messages"]
    
    OnMessage["`on_fritap_message()
        Process Messages`"]
    
    OnDetach["`on_detach()
        Handle Process Exit`"]
    
    FinishFriTap["`finish_fritap()
        Flush Outputs`"]
    
    Cleanup["`cleanup()
        Remove Temp Files`"]
    
    PCAPCleanup["`pcap_cleanup()
        Close PCAP Writers`"]
    
    End["Session Complete"]
    
    Init --> InitFriTap
    InitFriTap --> StartSession
    StartSession --> InstallSignal
    InstallSignal --> Instrument
    Instrument --> MainLoop
    
    MainLoop --> OnMessage
    OnMessage --> MainLoop
    
    MainLoop --> OnDetach
    OnDetach --> FinishFriTap
    FinishFriTap --> PCAPCleanup
    PCAPCleanup --> Cleanup
    Cleanup --> End
```

Sources: [friTap/ssl_logger.py:46-215](), [friTap/ssl_logger.py:571-702](), [friTap/ssl_logger.py:1001-1049]()

## Related Documentation

- For installation and setup, see [Getting Started](#2)
- For Python API usage, see [Python API Reference](#7)
- For command-line usage, see [CLI Reference](#8)
- For platform-specific details, see [Platform Support](#4)
- For SSL/TLS library details, see [SSL/TLS Library Support](#5)
- For advanced features, see [Advanced Features](#6)
- For troubleshooting, see [Troubleshooting](#11)

---

