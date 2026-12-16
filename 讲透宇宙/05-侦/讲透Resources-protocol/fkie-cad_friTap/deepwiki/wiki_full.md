# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/advanced/patterns.md](docs/advanced/patterns.md)
- [docs/api/cli.md](docs/api/cli.md)
- [docs/api/python.md](docs/api/python.md)
- [docs/examples/android.md](docs/examples/android.md)
- [docs/examples/desktop.md](docs/examples/desktop.md)
- [docs/examples/malware.md](docs/examples/malware.md)
- [docs/getting-started/concepts.md](docs/getting-started/concepts.md)
- [docs/getting-started/installation.md](docs/getting-started/installation.md)
- [docs/getting-started/quick-start.md](docs/getting-started/quick-start.md)
- [docs/libraries/others.md](docs/libraries/others.md)
- [docs/platforms/linux.md](docs/platforms/linux.md)
- [docs/troubleshooting/common-issues.md](docs/troubleshooting/common-issues.md)
- [mkdocs.yml](mkdocs.yml)

</details>



This page provides an introduction to friTap and guides you through initial setup and first use. For detailed installation procedures, see [Installation](#2.1). For hands-on examples, see [Quick Start Guide](#2.2). For deeper understanding of how friTap works, see [Core Concepts](#2.3).

## What is friTap?

friTap is a dynamic instrumentation tool for SSL/TLS traffic analysis that extracts encryption keys and decrypts network traffic from running applications without requiring source code or application modification. It uses [Frida](https://frida.re/) to inject JavaScript agents into target processes, hooks SSL/TLS library functions, and captures plaintext data and cryptographic material.

**Primary Use Cases:**

- Security analysis of mobile and desktop applications
- API reverse engineering and debugging
- Malware C&C communication analysis
- Certificate pinning bypass research
- Network protocol analysis

**Key Capabilities:**

| Feature | Description |
|---------|-------------|
| **Key Extraction** | Captures TLS master secrets in NSS Key Log format |
| **Traffic Decryption** | Generates PCAP files with decrypted plaintext |
| **Multi-Platform** | Supports Linux, Windows, macOS, Android, iOS |
| **Multi-Library** | Hooks OpenSSL, BoringSSL, NSS, GnuTLS, Schannel, and more |
| **Process Tracking** | Monitors parent and child processes via spawn/child gating |
| **Pattern-Based Hooking** | Analyzes stripped binaries without symbols |

Sources: [docs/getting-started/concepts.md:1-61](), [mkdocs.yml:1-8]()

## System Architecture Overview

friTap operates as a two-process system: a Python host process manages sessions and outputs, while a Frida agent runs inside the target process to intercept SSL/TLS functions.

### Component Interaction

```mermaid
graph TB
    subgraph "User Interface"
        CLI["CLI Entry<br/>friTap.py:main()"]
        API["Python API<br/>SSL_Logger class"]
    end
    
    subgraph "Python Host Process"
        SessionMgr["Session Manager<br/>start_fritap_session()"]
        FridaConn["Frida Connection<br/>frida.attach() or frida.spawn()"]
        MsgHandler["Message Handler<br/>on_fritap_message()"]
        
        subgraph "Output Writers"
            PCAPWriter["PCAP Writer<br/>pcap.py:write_pcap()"]
            KeylogWriter["Keylog Writer<br/>writes NSS format"]
            JSONWriter["JSON Writer<br/>session metadata"]
        end
    end
    
    subgraph "Target Process - Frida Agent"
        AgentEntry["Agent Entry<br/>agent/ssl_log.ts"]
        PlatformDetect["Platform Detection<br/>getDetailedPlatformInfo()"]
        
        subgraph "Platform Loaders"
            LoadLinux["load_linux_hooking_agent()"]
            LoadWindows["load_windows_hooking_agent()"]
            LoadAndroid["load_android_hooking_agent()"]
            LoadiOS["load_ios_hooking_agent()"]
        end
        
        subgraph "Hooking Layer"
            SSLRead["SSL_read hooks<br/>Interceptor.attach()"]
            SSLWrite["SSL_write hooks<br/>Interceptor.attach()"]
            KeyCallback["Key callbacks<br/>SSL_CTX_set_keylog_callback"]
        end
    end
    
    subgraph "Target Application"
        AppCode["Application Code"]
        SSLLib["SSL/TLS Library<br/>libssl.so, Schannel, etc."]
    end
    
    CLI --> SessionMgr
    API --> SessionMgr
    SessionMgr --> FridaConn
    FridaConn -->|injects| AgentEntry
    
    AgentEntry --> PlatformDetect
    PlatformDetect --> LoadLinux
    PlatformDetect --> LoadWindows
    PlatformDetect --> LoadAndroid
    PlatformDetect --> LoadiOS
    
    LoadLinux --> SSLRead
    LoadLinux --> SSLWrite
    LoadLinux --> KeyCallback
    
    SSLRead -->|hooks| SSLLib
    SSLWrite -->|hooks| SSLLib
    KeyCallback -->|hooks| SSLLib
    
    SSLLib --> AppCode
    
    SSLRead -->|"send('datalog')"| MsgHandler
    SSLWrite -->|"send('datalog')"| MsgHandler
    KeyCallback -->|"send('keylog')"| MsgHandler
    
    MsgHandler --> PCAPWriter
    MsgHandler --> KeylogWriter
    MsgHandler --> JSONWriter
```

Sources: [docs/getting-started/concepts.md:34-50](), High-Level Diagram 1, High-Level Diagram 3

### Data Flow Architecture

This diagram shows how intercepted data flows from the target application through friTap's processing pipeline:

```mermaid
graph LR
    subgraph "Target Application"
        App["Application<br/>makes HTTPS call"]
        SSLReadFunc["SSL_read()"]
        SSLWriteFunc["SSL_write()"]
        KeyGenFunc["ssl_log_secret()"]
    end
    
    subgraph "Frida Hooks"
        ReadHook["Read Hook<br/>onEnter/onLeave"]
        WriteHook["Write Hook<br/>onEnter/onLeave"]
        KeyHook["Key Hook<br/>callback injection"]
    end
    
    subgraph "Data Capture"
        PlaintextRX["Plaintext RX Data<br/>+ socket info"]
        PlaintextTX["Plaintext TX Data<br/>+ socket info"]
        KeyMaterial["Master Secrets<br/>CLIENT_RANDOM"]
    end
    
    subgraph "Message Formation"
        DatalogMsg["Message<br/>type: 'datalog'<br/>contentType: 'datalog'"]
        KeylogMsg["Message<br/>type: 'keylog'<br/>contentType: 'keylog'"]
    end
    
    subgraph "Python Handler"
        Handler["on_fritap_message()<br/>routes by contentType"]
    end
    
    subgraph "Output Files"
        PCAP["PCAP File<br/>reconstructed TCP/IP"]
        Keylog["Keylog File<br/>NSS Key Log format"]
        JSON["JSON File<br/>session metadata"]
    end
    
    App --> SSLReadFunc
    App --> SSLWriteFunc
    App --> KeyGenFunc
    
    SSLReadFunc --> ReadHook
    SSLWriteFunc --> WriteHook
    KeyGenFunc --> KeyHook
    
    ReadHook --> PlaintextRX
    WriteHook --> PlaintextTX
    KeyHook --> KeyMaterial
    
    PlaintextRX --> DatalogMsg
    PlaintextTX --> DatalogMsg
    KeyMaterial --> KeylogMsg
    
    DatalogMsg -->|script.send()| Handler
    KeylogMsg -->|script.send()| Handler
    
    Handler -->|if datalog| PCAP
    Handler -->|if keylog| Keylog
    Handler --> JSON
```

Sources: High-Level Diagram 3, [docs/getting-started/concepts.md:159-176]()

## Installation Overview

friTap requires Python 3.7+ and Frida 16.0+. Installation is straightforward via pip:

```bash
# Install friTap
pip install fritap

# Verify installation
fritap --version
```

**Platform-Specific Requirements:**

| Platform | Additional Requirements |
|----------|------------------------|
| **Linux** | Root access, `sudo` for most operations |
| **Windows** | Administrator privileges, may need to disable LSASS protection |
| **macOS** | May require disabling System Integrity Protection (SIP) |
| **Android** | Rooted device, frida-server installed and running |
| **iOS** | Jailbroken device, frida-server from Cydia |

For complete installation instructions including platform-specific setup, see [Installation](#2.1).

Sources: [docs/getting-started/installation.md:1-169]()

## First Steps

Once installed, you can start analyzing applications immediately. Here are the most common usage patterns:

### Desktop Analysis

```bash
# Extract TLS keys from Firefox
sudo fritap -k firefox_keys.log firefox

# Capture keys and decrypted traffic
sudo fritap -k keys.log --pcap traffic.pcap curl https://httpbin.org/get

# Live analysis with Wireshark
sudo fritap -l firefox
```

### Mobile Analysis

```bash
# Android app analysis (requires adb and frida-server)
fritap -m -k instagram_keys.log com.instagram.android

# iOS app analysis (requires jailbreak and frida-server)
fritap -m -k app_keys.log com.example.app

# Spawn app from beginning
fritap -m -s -k keys.log com.example.app
```

### Understanding the Output

**Key Log File (NSS Key Log Format):**
```
CLIENT_RANDOM 52345678... ABCDEF123456...
CLIENT_RANDOM 87654321... FEDCBA654321...
```

This file can be loaded into Wireshark (Edit → Preferences → Protocols → TLS → Pre-Master-Secret log filename) to decrypt captured network traffic.

**PCAP File:**
Contains decrypted network traffic ready for analysis with Wireshark, tcpdump, or other packet analysis tools.

For more detailed examples and usage patterns, see [Quick Start Guide](#2.2).

Sources: [docs/getting-started/quick-start.md:1-125](), [docs/api/cli.md:1-55]()

## Core Concepts Overview

Understanding these fundamental concepts will help you use friTap effectively:

### Dynamic Instrumentation with Frida

friTap uses Frida to inject JavaScript code into running processes. The injected agent (`agent/ssl_log.ts`) hooks SSL/TLS library functions to intercept data before encryption and after decryption.

```mermaid
graph TD
    Frida["Frida Framework<br/>frida.attach(target)"]
    Agent["JavaScript Agent<br/>agent/ssl_log.ts"]
    Target["Target Process<br/>running application"]
    Library["SSL Library<br/>libssl.so, Schannel, etc."]
    
    Frida -->|injects| Agent
    Agent -->|runs inside| Target
    Agent -->|"Interceptor.attach()| Library
    Library -->|"hooked functions call back"| Agent
```

### Process Attachment vs Spawning

friTap can either attach to an already-running process or spawn a new process under its control:

| Mode | CLI Flag | Python API | When to Use |
|------|----------|-----------|-------------|
| **Attach** | (default) | `spawn=False` | Analyze running applications |
| **Spawn** | `-s` | `spawn=True` | Capture initialization traffic |

```bash
# Attach to running Firefox
fritap -k keys.log firefox

# Spawn new Firefox instance
fritap -s -k keys.log firefox
```

### Key Extraction vs Traffic Decryption

friTap supports two main modes of operation:

**Key Extraction (`-k` flag):**
- Captures TLS master secrets as they're generated
- Produces small key log files
- Requires separate network capture (tcpdump, Wireshark, or `--full_capture`)
- Compatible with standard analysis tools

**Traffic Decryption (`--pcap` flag):**
- Captures plaintext traffic directly from SSL_read/SSL_write calls
- Produces ready-to-analyze PCAP files
- Larger file sizes
- Self-contained analysis

```bash
# Key extraction only
fritap -k keys.log target

# Traffic decryption
fritap --pcap traffic.pcap target

# Both (recommended)
fritap -k keys.log --pcap traffic.pcap target
```

### Multi-Platform Support

The Frida agent automatically detects the platform and loads the appropriate hooking implementation:

```mermaid
graph TD
    Entry["agent/ssl_log.ts<br/>Entry Point"]
    Detect["getDetailedPlatformInfo()<br/>Platform Detection"]
    
    LoadLinux["load_linux_hooking_agent()<br/>Linux-specific hooks"]
    LoadWindows["load_windows_hooking_agent()<br/>+ LSASS hooks"]
    LoadAndroid["load_android_hooking_agent()<br/>Java + Native"]
    LoadiOS["load_ios_hooking_agent()<br/>iOS frameworks"]
    LoadMacOS["load_macos_hooking_agent()<br/>macOS frameworks"]
    
    Entry --> Detect
    Detect -->|"Process.platform === 'linux'"| LoadLinux
    Detect -->|"isWindows()"| LoadWindows
    Detect -->|"isAndroid()"| LoadAndroid
    Detect -->|"isiOS()"| LoadiOS
    Detect -->|"isMacOS()"| LoadMacOS
    
    LoadLinux --> OpenSSL["OpenSSL<br/>NSS<br/>GnuTLS"]
    LoadWindows --> Schannel["Schannel/SSPI<br/>OpenSSL"]
    LoadAndroid --> Conscrypt["Conscrypt<br/>BoringSSL"]
    LoadiOS --> BoringSSL["BoringSSL"]
    LoadMacOS --> MacSSL["BoringSSL<br/>OpenSSL"]
```

For deeper understanding of these concepts, see [Core Concepts](#2.3).

Sources: [docs/getting-started/concepts.md:5-122](), High-Level Diagram 2, High-Level Diagram 4

## Common Workflows

### Security Research Workflow

```bash
# 1. Start with key extraction
fritap -k keys.log target_app

# 2. Add traffic capture for detailed analysis
fritap -k keys.log --pcap traffic.pcap target_app

# 3. Enable debug output if issues occur
fritap -v -do -k keys.log target_app

# 4. Use pattern-based hooking for stripped binaries
fritap --patterns patterns.json -k keys.log target_app
```

### Mobile App Analysis Workflow

```bash
# 1. Check device connection
frida-ls-devices

# 2. List running apps
frida-ps -Uai

# 3. Analyze app with full logging
fritap -m -k keys.log --pcap traffic.pcap --json metadata.json com.example.app

# 4. Spawn app from start to capture initialization
fritap -m -s -k keys.log com.example.app

# 5. Enable anti-root bypass if needed
fritap -m --anti_root -k keys.log com.example.app
```

### Troubleshooting Workflow

```bash
# 1. Verify friTap works with known app
fritap -k test.log curl https://httpbin.org/get

# 2. Check library detection
fritap --list-libraries target_app

# 3. Enable verbose debugging
fritap -v -do target_app 2>&1 | tee debug.log

# 4. Examine debug output
grep -i "error\|library\|hook" debug.log
```

Sources: [docs/getting-started/quick-start.md:299-336](), [docs/troubleshooting/common-issues.md:363-391]()

## Python API Usage

For programmatic control and integration into analysis pipelines, use the `SSL_Logger` class:

```python
from friTap import SSL_Logger
import time

# Create logger instance
logger = SSL_Logger(
    app="firefox",              # Target: process name, PID, or package
    pcap_name="traffic.pcap",   # PCAP output file
    keylog="keys.log",          # Key log output file
    verbose=True,               # Enable verbose output
    mobile=False,               # Mobile mode for Android/iOS
    spawn=False                 # Attach vs spawn
)

# Install signal handler for cleanup
logger.install_signal_handler()

# Start analysis session
logger.start_fritap_session()

# Keep running
while logger.running:
    time.sleep(1)
```

The `SSL_Logger` class wraps the core friTap functionality and provides the same capabilities as the CLI interface. For complete API reference, see [Python API](#7).

Sources: [docs/api/python.md:1-68](), [friTap/ssl_logger.py:1-50]() (referenced)

## Platform-Specific Considerations

Different platforms have unique requirements and behaviors:

| Platform | Requires Root/Admin | Key Consideration |
|----------|-------------------|-------------------|
| **Linux** | Yes (`sudo`) | SELinux may block Frida; use `setenforce 0` if needed |
| **Windows** | Yes (Administrator) | May need to disable LSASS protection for Schannel analysis |
| **macOS** | Yes (`sudo`) | System Integrity Protection (SIP) may need to be disabled |
| **Android** | Yes (rooted device) | Requires frida-server running; Knox/MIUI may interfere |
| **iOS** | Yes (jailbroken) | Requires frida-server from Cydia; limited library support |

For detailed platform-specific instructions, see:
- [Linux Platform](#4.1)
- [Windows Platform](#4.2)
- [Android Platform](#4.3)
- [iOS and macOS Platforms](#4.4)

Sources: [docs/getting-started/concepts.md:177-235](), [docs/platforms/linux.md:1-50]()

## Supported SSL/TLS Libraries

friTap automatically detects and hooks various SSL/TLS libraries:

**Full Support (Keys + Traffic):**
- OpenSSL / BoringSSL
- NSS (Network Security Services)
- GnuTLS
- WolfSSL
- mbedTLS
- S2N-TLS

**Platform-Specific:**
- Schannel (Windows) - via LSASS hooking
- Conscrypt (Android) - Java + Native layers

**Pattern-Based Support:**
- Rustls
- Cronet / Flutter (statically-linked BoringSSL)

For library-specific details and usage patterns, see [SSL/TLS Library Support](#5).

Sources: High-Level Diagram 5, [docs/libraries/others.md:1-115]()

## Next Steps

Now that you understand the basics:

1. **[Installation](#2.1)** - Complete installation guide for your platform
2. **[Quick Start Guide](#2.2)** - Hands-on examples and common scenarios  
3. **[Core Concepts](#2.3)** - Deep dive into how friTap works
4. **[Platform Guides](#4)** - Platform-specific setup and considerations
5. **[Advanced Features](#6)** - Pattern-based hooking, multi-process analysis, custom scripts
6. **[Troubleshooting](#11)** - Common issues and solutions

**Quick Reference:**

```bash
# Most common commands
fritap -k keys.log target                      # Extract keys
fritap --pcap traffic.pcap target              # Decrypt traffic
fritap -k keys.log --pcap traffic.pcap target  # Both
fritap -m -k keys.log com.example.app          # Mobile analysis
fritap -v -do target 2>&1 | tee debug.log      # Debug issues
```

Sources: [mkdocs.yml:77-118](), [docs/getting-started/concepts.md:395-402]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/advanced/patterns.md](docs/advanced/patterns.md)
- [docs/api/cli.md](docs/api/cli.md)
- [docs/api/python.md](docs/api/python.md)
- [docs/getting-started/concepts.md](docs/getting-started/concepts.md)
- [docs/troubleshooting/common-issues.md](docs/troubleshooting/common-issues.md)
- [friTap/assets/tcpdump_binaries/tcpdump_arm32_android](friTap/assets/tcpdump_binaries/tcpdump_arm32_android)
- [friTap/assets/tcpdump_binaries/tcpdump_arm64_android](friTap/assets/tcpdump_binaries/tcpdump_arm64_android)
- [friTap/assets/tcpdump_binaries/tcpdump_x86_64_android](friTap/assets/tcpdump_binaries/tcpdump_x86_64_android)
- [friTap/assets/tcpdump_binaries/tcpdump_x86_android](friTap/assets/tcpdump_binaries/tcpdump_x86_android)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This page covers installing friTap on your host system and preparing target platforms for SSL/TLS traffic analysis. For initial usage after installation, see [Quick Start Guide](#2.2). For understanding core concepts, see [Core Concepts](#2.3).

---

## Overview

friTap installation consists of two main components:

1. **Host Installation**: Python package on your analysis machine
2. **Target Setup**: Platform-specific preparation (frida-server, permissions, etc.)

The installation process differs significantly by target platform due to varying security models and instrumentation requirements.

---

## System Requirements

### Host System

| Requirement | Specification |
|-------------|---------------|
| **Python** | >= 3.8 |
| **Privileges** | Root/Administrator (for process attachment) |
| **Disk Space** | ~50MB for package + dependencies |
| **Memory** | 512MB+ available RAM |

### Target Platform Requirements

| Platform | Requirements |
|----------|-------------|
| **Linux** | Root access, SELinux permissive mode (optional) |
| **Windows** | Administrator privileges, LSA protection disabled (for Schannel) |
| **macOS** | SIP disabled (often required), root access |
| **Android** | Root access, frida-server running, USB debugging enabled |
| **iOS** | Jailbroken device, frida-server installed, SSH access |

Sources: [setup.py:50](), [docs/getting-started/concepts.md:179-234]()

---

## Installation Methods

### Method 1: PyPI Installation (Recommended)

```bash
# Install friTap from PyPI
pip install fritap

# Verify installation
fritap --version
```

This installs:
- friTap Python package
- All Python dependencies (frida, scapy, etc.)
- Bundled Frida agent scripts (`_ssl_log.js`, `_ssl_log_legacy.js`)
- Platform-specific tcpdump binaries for Android

**Installation Flow:**

```mermaid
graph TD
    Start["pip install fritap"]
    DownloadPkg["Download friTap package"]
    InstallDeps["Install dependencies:<br/>- frida >= 16.0.0<br/>- frida-tools >= 11.0.0<br/>- AndroidFridaManager<br/>- scapy<br/>- click<br/>- psutil<br/>- rich >= 13.0.0"]
    InstallPkg["Install friTap package"]
    CopyAssets["Copy package_data:<br/>- _ssl_log.js<br/>- _ssl_log_legacy.js<br/>- tcpdump_binaries/*"]
    RegisterEntry["Register console_scripts:<br/>fritap=friTap.friTap:main"]
    Complete["Installation complete"]

    Start --> DownloadPkg
    DownloadPkg --> InstallDeps
    InstallDeps --> InstallPkg
    InstallPkg --> CopyAssets
    CopyAssets --> RegisterEntry
    RegisterEntry --> Complete
```

Sources: [setup.py:21-32](), [setup.py:54-61](), [setup.py:74-77]()

### Method 2: From Source

```bash
# Clone repository
git clone https://github.com/fkie-cad/friTap.git
cd friTap

# Install in development mode
pip install -e .

# Or install normally
pip install .
```

This method is useful for:
- Contributing to friTap development
- Testing unreleased features
- Modifying agent scripts

Sources: [setup.py:34-84]()

---

## Dependency Architecture

```mermaid
graph TB
    FriTap["friTap Package"]
    
    subgraph "Core Dependencies"
        Frida["frida >= 16.0.0<br/>(Dynamic instrumentation)"]
        FridaTools["frida-tools >= 11.0.0<br/>(CLI utilities)"]
    end
    
    subgraph "Mobile Support"
        AFM["AndroidFridaManager<br/>(Android device management)"]
    end
    
    subgraph "Network Analysis"
        Scapy["scapy<br/>(Packet manipulation)"]
        Hexdump["hexdump<br/>(Binary data display)"]
    end
    
    subgraph "CLI & UI"
        Click["click<br/>(Command-line interface)"]
        Rich["rich >= 13.0.0<br/>(Terminal formatting)"]
    end
    
    subgraph "System Utilities"
        Psutil["psutil<br/>(Process management)"]
        Watchdog["watchdog<br/>(File system monitoring)"]
        ImportLib["importlib-resources<br/>(Python < 3.9)"]
    end
    
    subgraph "Bundled Assets"
        AgentJS["_ssl_log.js<br/>(Main Frida agent)"]
        LegacyJS["_ssl_log_legacy.js<br/>(Legacy agent)"]
        TcpdumpBin["tcpdump_binaries/<br/>(Android tcpdump)"]
    end
    
    FriTap --> Frida
    FriTap --> FridaTools
    FriTap --> AFM
    FriTap --> Scapy
    FriTap --> Hexdump
    FriTap --> Click
    FriTap --> Rich
    FriTap --> Psutil
    FriTap --> Watchdog
    FriTap --> ImportLib
    FriTap --> AgentJS
    FriTap --> LegacyJS
    FriTap --> TcpdumpBin
```

Sources: [setup.py:21-32](), [setup.py:54-61](), [requirements.txt:1-10]()

---

## Platform-Specific Setup

### Linux Setup

#### 1. Basic Installation

```bash
# Install friTap
sudo pip install fritap

# Verify Frida can attach to processes
sudo fritap --version
```

#### 2. SELinux Configuration (If Enforcing)

SELinux may block Frida's instrumentation. Check status:

```bash
getenforce
```

If output is `Enforcing`, set to permissive mode:

```bash
sudo setenforce 0
```

To make permanent, edit `/etc/selinux/config`:
```bash
SELINUX=permissive
```

#### 3. Verify Setup

```bash
# Test with curl
sudo fritap -k keys.log curl https://httpbin.org/get
```

**Linux Platform Architecture:**

```mermaid
graph TB
    UserSpace["User Space"]
    
    subgraph "friTap Process"
        FriTapCLI["friTap.py<br/>(CLI entry point)"]
        SSLLogger["SSL_Logger class<br/>(Session manager)"]
        FridaConn["Frida connection"]
    end
    
    subgraph "Target Process"
        TargetApp["Target application"]
        LibSSL["libssl.so / libgnutls.so"]
        Agent["Injected agent<br/>(_ssl_log.js)"]
    end
    
    subgraph "System Requirements"
        RootPriv["Root privileges<br/>(sudo required)"]
        SELinux["SELinux permissive<br/>(optional)"]
    end
    
    UserSpace --> FriTapCLI
    FriTapCLI --> SSLLogger
    SSLLogger --> FridaConn
    FridaConn -->|"Requires"| RootPriv
    FridaConn -->|"May require"| SELinux
    FridaConn -->|"Inject"| Agent
    Agent -->|"Hook"| LibSSL
    LibSSL --> TargetApp
```

Sources: [docs/getting-started/concepts.md:181-188](), [docs/troubleshooting/common-issues.md:63-75]()

---

### Windows Setup

#### 1. Basic Installation

```powershell
# Run PowerShell as Administrator
pip install fritap

# Verify installation
fritap --version
```

#### 2. LSASS Protection Configuration

Windows Schannel stores keys in `lsass.exe`. By default, friTap hooks LSASS for system-wide key extraction.

**Windows 11 Hardware Stack Protection Issue:**

On Windows 11, hardware-enforced stack protection causes crashes when hooking LSASS:

1. Open: **Settings → Privacy & security → Windows Security → App & browser control → Exploit protection settings**
2. Under **Program settings**, add `lsass.exe`
3. Override **Hardware-enforced stack protection** → Set to **Off**

**Disable LSA Protection (if enabled):**

Check registry key:
```powershell
Get-ItemProperty -Path "HKLM:\SYSTEM\CurrentControlSet\Control\Lsa" -Name "RunAsPPL"
```

If set to `1`, disable LSA protection:
```powershell
Set-ItemProperty -Path "HKLM:\SYSTEM\CurrentControlSet\Control\Lsa" -Name "RunAsPPL" -Value 0
```

Reboot required.

#### 3. Antivirus Considerations

Many antivirus solutions flag LSASS hooks. Temporarily disable AV or add friTap to exclusions.

#### 4. Verify Setup

```powershell
# Test with built-in curl (skip LSASS if desired)
fritap --no-lsass -k keys.log curl.exe https://httpbin.org/get
```

**Windows LSASS Architecture:**

```mermaid
graph TB
    subgraph "Target Application"
        App["Application<br/>(e.g., Edge, PowerShell)"]
        SSPI["SSPI/Schannel<br/>(Windows TLS)"]
    end
    
    subgraph "LSASS Process"
        LSASS["lsass.exe<br/>(Key isolation)"]
        NCrypt["ncrypt.dll<br/>(Key storage)"]
        Agent2["Frida agent<br/>(Key extraction)"]
    end
    
    subgraph "friTap Process"
        FriTapWin["friTap"]
        LoadWindows["load_windows_hooking_agent"]
        LoadLSASS["load_windows_lsass_agent"]
    end
    
    subgraph "Requirements"
        AdminPriv["Administrator privileges"]
        LSAProt["LSA protection disabled"]
        HWStack["HW stack protection off"]
    end
    
    App --> SSPI
    SSPI -->|"Store keys in"| LSASS
    LSASS --> NCrypt
    
    FriTapWin --> LoadWindows
    FriTapWin --> LoadLSASS
    LoadWindows -->|"Hook app"| App
    LoadLSASS -->|"Hook LSASS"| Agent2
    Agent2 -->|"Extract from"| NCrypt
    
    LoadLSASS -->|"Requires"| AdminPriv
    LoadLSASS -->|"Requires"| LSAProt
    LoadLSASS -->|"Requires (Win11)"| HWStack
```

Sources: [docs/getting-started/concepts.md:190-197](), [docs/api/cli.md:431-456]()

---

### macOS Setup

#### 1. Basic Installation

```bash
# Install friTap
sudo pip install fritap
```

#### 2. System Integrity Protection (SIP)

SIP often needs to be disabled for Frida to work:

**Disable SIP (Intel & Apple Silicon):**

1. Reboot into Recovery Mode:
   - **Intel**: Hold `⌘ R` during boot
   - **Apple Silicon**: Hold Power button until "Loading startup options"
2. Launch **Utilities → Terminal**
3. Run:
   ```bash
   csrutil disable
   ```
4. Reboot normally

**Verify SIP status:**
```bash
csrutil status
```

#### 3. Grant Terminal Full Disk Access

1. Open **System Preferences → Security & Privacy → Privacy**
2. Select **Full Disk Access**
3. Add your terminal application (Terminal.app, iTerm2, etc.)

#### 4. Verify Setup

```bash
# Test with curl
sudo fritap -k keys.log curl https://httpbin.org/get
```

Sources: [docs/getting-started/concepts.md:199-213](), [docs/troubleshooting/common-issues.md:76-87]()

---

### Android Setup

Android setup requires both host-side friTap installation and device-side frida-server deployment.

#### 1. Prerequisites

- Rooted Android device or emulator
- USB debugging enabled
- ADB installed on host

**Enable USB Debugging:**
1. **Settings → About phone → Tap Build number 7 times** (enables Developer options)
2. **Settings → Developer options → Enable USB debugging**

#### 2. Install friTap on Host

```bash
pip install fritap
```

#### 3. Deploy frida-server on Device

**Determine device architecture:**
```bash
adb shell getprop ro.product.cpu.abi
# Common outputs: arm64-v8a, armeabi-v7a, x86_64, x86
```

**Download matching frida-server:**
```bash
# Visit https://github.com/frida/frida/releases
# Download frida-server-VERSION-android-ARCH

# Example for arm64:
wget https://github.com/frida/frida/releases/download/16.0.0/frida-server-16.0.0-android-arm64.xz
unxz frida-server-16.0.0-android-arm64.xz
mv frida-server-16.0.0-android-arm64 frida-server
```

**Install on device:**
```bash
# Push to device
adb push frida-server /data/local/tmp/frida-server

# Make executable
adb shell chmod 755 /data/local/tmp/frida-server

# Start frida-server
adb shell su -c "/data/local/tmp/frida-server &"
```

#### 4. Samsung Device Configuration (KNOX)

Samsung KNOX may interfere with Frida. Disable it:

```bash
adb shell pm disable-user --user 0 com.samsung.android.knox.attestation
adb reboot
```

#### 5. Verify Setup

```bash
# Check device connection
adb devices

# Check frida-server
adb shell ps | grep frida-server

# Test friTap
fritap -m -k keys.log com.android.chrome
```

**Android Architecture:**

```mermaid
graph TB
    subgraph "Host Machine"
        FriTapHost["friTap CLI"]
        ADB["ADB connection"]
        AFM["AndroidFridaManager"]
    end
    
    subgraph "Android Device"
        subgraph "System Layer"
            FridaServer["frida-server<br/>(/data/local/tmp/)"]
            RootAccess["Root access<br/>(su required)"]
        end
        
        subgraph "Target App Process"
            AppProcess["App process"]
            JavaLayer["Java TLS<br/>(javax.net.ssl)"]
            NativeLayer["Native libs<br/>(libssl.so, libflutter.so)"]
            InjectedAgent["Frida agent"]
        end
        
        subgraph "Bundled Tools"
            TcpdumpArm64["tcpdump_arm64_android"]
            TcpdumpX86["tcpdump_x86_64_android"]
        end
    end
    
    FriTapHost --> ADB
    FriTapHost --> AFM
    AFM -->|"Deploy & manage"| FridaServer
    FridaServer -->|"Requires"| RootAccess
    FridaServer -->|"Inject"| InjectedAgent
    InjectedAgent -->|"Hook"| JavaLayer
    InjectedAgent -->|"Hook"| NativeLayer
    JavaLayer --> AppProcess
    NativeLayer --> AppProcess
    
    FriTapHost -->|"Deploy if needed"| TcpdumpArm64
    FriTapHost -->|"Deploy if needed"| TcpdumpX86
```

Sources: [docs/getting-started/concepts.md:214-221](), [docs/troubleshooting/common-issues.md:99-135](), [setup.py:58]()

---

### iOS Setup

iOS requires a jailbroken device with SSH access.

#### 1. Prerequisites

- Jailbroken iOS device (Checkra1n, unc0ver, etc.)
- OpenSSH installed on device
- Device connected to same network as host

#### 2. Install friTap on Host

```bash
pip install fritap
```

#### 3. Install frida-server on iOS Device

**Add Frida repository to package manager:**

1. Open Cydia/Zebra/Sileo
2. Add source: `https://build.frida.re`
3. Search for "Frida" and install

**Manual installation via SSH:**

```bash
# SSH into device (default password: alpine)
ssh root@<device-ip>

# Download frida-server for iOS
wget https://github.com/frida/frida/releases/download/16.0.0/frida-server-16.0.0-ios-arm64
mv frida-server-16.0.0-ios-arm64 /usr/sbin/frida-server
chmod +x /usr/sbin/frida-server

# Start frida-server
frida-server &
```

#### 4. Verify Setup

```bash
# Check connection
ssh root@<device-ip> "frida-ps"

# Test friTap (from host)
fritap -m -k keys.log com.apple.mobilesafari
```

**iOS Jailbreak Detection:**

Unlike Android's `--anti_root` flag, iOS apps require custom jailbreak bypass scripts. Use the `-c` flag to inject custom hooks:

```bash
fritap -m -c jailbreak_bypass.js -k keys.log com.example.app
```

Example bypass script references:
- https://codeshare.frida.re/@incogbyte/ios-jailbreak-bypass/
- https://github.com/Incognito-Lab/Frida-iOS-Jailbreak-detection-bypass

Sources: [docs/getting-started/concepts.md:223-234](), [docs/troubleshooting/common-issues.md:256-307]()

---

## Post-Installation Verification

### Test Basic Functionality

```bash
# Check fritap installation
fritap --version

# Check Frida installation
frida --version

# List available devices
frida-ls-devices
```

Expected output:
```
Id              Type    Name             OS
--------------  ------  ---------------  ------------
local           local   Local System     macOS 15.3.1
31041FDH2006EY  usb     Pixel 7          Android 13
socket          remote  Local Socket
```

### Test SSL/TLS Interception

**Desktop Test:**
```bash
# Simple curl test
sudo fritap -k test_keys.log curl https://httpbin.org/get

# Verify key extraction
cat test_keys.log
# Should contain CLIENT_RANDOM entries
```

**Mobile Test (Android):**
```bash
# Test with Chrome
fritap -m -k chrome_keys.log com.android.chrome

# Generate traffic by browsing HTTPS sites
# Check key log
cat chrome_keys.log
```

### Verify Agent Loading

Enable debug output to verify agent injection:

```bash
fritap -do -v curl https://example.com 2>&1 | grep -i "agent\|hook\|found"
```

Expected patterns:
- "Loading agent..."
- "OpenSSL detected"
- "Hooks installed"

Sources: [docs/troubleshooting/common-issues.md:366-390]()

---

## Troubleshooting Installation

### Common Installation Issues

| Issue | Solution |
|-------|----------|
| **pip install fails** | Update pip: `python -m pip install --upgrade pip setuptools` |
| **Frida version mismatch** | Reinstall matching versions: `pip install frida==16.0.0 frida-tools==11.0.0` |
| **Permission denied** | Use `sudo` (Linux/macOS) or Administrator shell (Windows) |
| **Module not found** | Verify Python path: `python -c "import friTap; print(friTap.__file__)"` |

### Platform-Specific Issues

**Linux:**
```bash
# SELinux blocking Frida
sudo setenforce 0

# Missing development tools
sudo apt install python3-dev build-essential
```

**Windows:**
```powershell
# Missing Visual Studio Build Tools
# Download from: https://visualstudio.microsoft.com/downloads/

# Frida access denied to LSASS
# Disable LSA protection (see Windows Setup section)
```

**macOS:**
```bash
# SIP blocking Frida
csrutil disable  # In Recovery Mode

# Missing Xcode tools
xcode-select --install
```

**Android:**
```bash
# frida-server not running
adb shell su -c "killall frida-server; /data/local/tmp/frida-server &"

# Device not detected
adb devices
adb kill-server
adb start-server
```

### Diagnostic Commands

```bash
# Generate diagnostic report
fritap --version
python --version
frida --version
frida-ls-devices
pip list | grep -E "(fritap|frida)"

# Test with maximum verbosity
sudo fritap -do -v --list-libraries curl 2>&1 | tee diagnostic.log
```

Sources: [docs/troubleshooting/common-issues.md:6-53](), [docs/troubleshooting/common-issues.md:456-486]()

---

## Installation Summary

```mermaid
graph TB
    Start["Installation Start"]
    
    subgraph "Host Installation"
        InstallPip["pip install fritap"]
        VerifyHost["Verify: fritap --version"]
    end
    
    subgraph "Platform Setup"
        DetectPlatform{"Target Platform?"}
        
        subgraph "Linux"
            LinuxRoot["Ensure root access"]
            LinuxSELinux["Configure SELinux<br/>(if needed)"]
        end
        
        subgraph "Windows"
            WinAdmin["Ensure Administrator"]
            WinLSA["Configure LSA protection"]
            WinHWStack["Disable HW stack protection<br/>(Win11)"]
        end
        
        subgraph "macOS"
            MacRoot["Ensure root access"]
            MacSIP["Disable SIP<br/>(often required)"]
        end
        
        subgraph "Android"
            AndroidRoot["Verify root access"]
            AndroidFrida["Deploy frida-server"]
            AndroidKNOX["Disable KNOX<br/>(Samsung)"]
        end
        
        subgraph "iOS"
            iOSJailbreak["Verify jailbreak"]
            iOSFrida["Install frida-server"]
            iOSSSH["Configure SSH"]
        end
    end
    
    subgraph "Verification"
        TestBasic["Test basic functionality"]
        TestSSL["Test SSL interception"]
        CheckAgent["Verify agent loading"]
    end
    
    Complete["Installation Complete"]
    
    Start --> InstallPip
    InstallPip --> VerifyHost
    VerifyHost --> DetectPlatform
    
    DetectPlatform -->|"Linux"| LinuxRoot
    LinuxRoot --> LinuxSELinux
    
    DetectPlatform -->|"Windows"| WinAdmin
    WinAdmin --> WinLSA
    WinLSA --> WinHWStack
    
    DetectPlatform -->|"macOS"| MacRoot
    MacRoot --> MacSIP
    
    DetectPlatform -->|"Android"| AndroidRoot
    AndroidRoot --> AndroidFrida
    AndroidFrida --> AndroidKNOX
    
    DetectPlatform -->|"iOS"| iOSJailbreak
    iOSJailbreak --> iOSFrida
    iOSFrida --> iOSSSH
    
    LinuxSELinux --> TestBasic
    WinHWStack --> TestBasic
    MacSIP --> TestBasic
    AndroidKNOX --> TestBasic
    iOSSSH --> TestBasic
    
    TestBasic --> TestSSL
    TestSSL --> CheckAgent
    CheckAgent --> Complete
```

Sources: [setup.py:1-84](), [docs/getting-started/concepts.md:179-234](), [docs/troubleshooting/common-issues.md:6-135]()

---

## Next Steps

After successful installation:

1. **Quick Start**: See [Quick Start Guide](#2.2) for first usage examples
2. **Core Concepts**: Understand [Core Concepts](#2.3) for effective usage
3. **Platform Guides**: Review platform-specific guides in [Platform Support](#4)
4. **Troubleshooting**: Consult [Common Issues](#11) if problems arise

For programmatic usage, see [Python API Reference](#7) to use friTap as a library.

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [USAGE.md](USAGE.md)
- [docs/examples/android.md](docs/examples/android.md)
- [docs/examples/desktop.md](docs/examples/desktop.md)
- [docs/examples/malware.md](docs/examples/malware.md)
- [docs/getting-started/installation.md](docs/getting-started/installation.md)
- [docs/getting-started/quick-start.md](docs/getting-started/quick-start.md)
- [docs/libraries/others.md](docs/libraries/others.md)
- [docs/platforms/linux.md](docs/platforms/linux.md)
- [friTap/_ssl_log.js](friTap/_ssl_log.js)
- [friTap/about.py](friTap/about.py)
- [friTap/friTap.py](friTap/friTap.py)
- [friTap/ssl_logger.py](friTap/ssl_logger.py)
- [images/live_view.png](images/live_view.png)
- [mkdocs.yml](mkdocs.yml)
- [offsets_example.json](offsets_example.json)
- [package.json](package.json)

</details>



## Purpose and Scope

This guide provides practical, step-by-step examples to get you started with friTap quickly. It covers basic command-line patterns for analyzing desktop and mobile applications, capturing SSL/TLS traffic, and working with output files.

**For detailed platform-specific setup**, see [Installation](#2.1). **For conceptual understanding of dynamic instrumentation and SSL/TLS analysis**, see [Core Concepts](#2.3). **For advanced features like pattern-based hooking**, see [Pattern-Based Hooking](#6.1).

---

## Basic Command Patterns

friTap operates through the `fritap` CLI command, which internally uses the `SSL_Logger` class to manage Frida sessions and output processing.

### Desktop Application Analysis

```bash
# Extract TLS keys from Firefox
sudo fritap -k firefox_keys.log firefox

# Capture decrypted traffic as PCAP
sudo fritap --pcap decrypted.pcap firefox

# Comprehensive analysis with all output formats
sudo fritap -k keys.log --pcap traffic.pcap --json metadata.json firefox
```

**Key Components:**
- `-k, --keylog`: Enables key extraction and writes to NSS Key Log format
- `--pcap`: Captures decrypted plaintext traffic
- `--json`: Saves session metadata and statistics

### Mobile Application Analysis

```bash
# Android: Extract keys from app
fritap -m -k keys.log com.example.app

# Android: Capture traffic with metadata
fritap -m --pcap traffic.pcap --json metadata.json com.example.app

# Android: Spawn app from start
fritap -m -s -k keys.log com.example.app

# iOS: Extract keys (requires jailbreak)
fritap -m -k keys.log com.example.ios.app
```

**Mobile-Specific Flags:**
- `-m, --mobile`: Enables mobile device targeting (Android/iOS)
- `-s, --spawn`: Spawns the app instead of attaching to running process

Sources: [README.md:37-71](), [friTap/friTap.py:212-289](), [docs/getting-started/quick-start.md:1-381]()

---

## System Workflow

### High-Level Execution Flow

```mermaid
graph TB
    subgraph "CLI Entry Point"
        CLI["fritap command<br/>friTap.py:cli()"]
    end
    
    subgraph "Python Host Process"
        ArgParse["ArgumentParser<br/>friTap.py:ArgParser"]
        SSLLogger["SSL_Logger instance<br/>ssl_logger.py:SSL_Logger.__init__()"]
        Session["start_fritap_session()<br/>ssl_logger.py:841-1044"]
        MessageHandler["on_fritap_message()<br/>ssl_logger.py:381-560"]
    end
    
    subgraph "Frida Agent (Target Process)"
        AgentScript["_ssl_log.js<br/>Compiled TypeScript agent"]
        Hooks["SSL function hooks<br/>(SSL_read, SSL_write, etc)"]
    end
    
    subgraph "Output Processors"
        PCAP["PCAP writer<br/>pcap.py:PCAP"]
        Keylog["keylog_file<br/>ssl_logger.py:200"]
        JSON["json_file<br/>ssl_logger.py:203"]
    end
    
    CLI --> ArgParse
    ArgParse --> SSLLogger
    SSLLogger --> Session
    Session -->|"Injects agent"| AgentScript
    AgentScript --> Hooks
    Hooks -->|"send() messages"| MessageHandler
    MessageHandler -->|"datalog"| PCAP
    MessageHandler -->|"keylog"| Keylog
    MessageHandler -->|"metadata"| JSON
    
    style CLI fill:#e1f5ff,stroke:#333,stroke-width:2px
    style SSLLogger fill:#ffe1f5,stroke:#333,stroke-width:2px
    style MessageHandler fill:#e1ffe1,stroke:#333,stroke-width:2px
```

**Key Code Entities:**
- **CLI Entry**: `cli()` function processes arguments and creates `SSL_Logger` instance
- **SSL_Logger**: Main orchestrator class managing Frida sessions and output
- **start_fritap_session()**: Attaches/spawns target process and injects agent
- **on_fritap_message()**: Callback handler routing intercepted data to output processors
- **PCAP writer**: Reconstructs TCP/IP packets from plaintext payloads

Sources: [friTap/friTap.py:212-467](), [friTap/ssl_logger.py:46-155](), [friTap/ssl_logger.py:841-1044](), [friTap/ssl_logger.py:381-560]()

---

## Common Use Cases

### Use Case 1: Extract TLS Keys from Web Browser

**Scenario:** Capture TLS keys from Firefox for later decryption with Wireshark.

```bash
# Start friTap with key extraction
sudo fritap -k firefox_keys.log firefox

# Output:
# [*] NSS found & will be hooked
# [*] Logging TLS keys to firefox_keys.log
# [*] Press Ctrl+C to stop
```

**Browse websites**, then stop capture with Ctrl+C. The keylog file uses NSS Key Log format:

```
CLIENT_RANDOM 52345678abcdef... MASTER_SECRET 123456789...
CLIENT_RANDOM 87654321fedcba... MASTER_SECRET 987654321...
```

**Decrypt with Wireshark:**
1. Open Wireshark
2. Edit → Preferences → Protocols → TLS
3. Set "Pre-Master-Secret log filename" to `firefox_keys.log`
4. Load your network capture

**Code Flow:**
- `SSL_Logger.__init__()` opens keylog file [ssl_logger.py:199-200]()
- Agent hooks key generation functions (e.g., `SSL_CTX_set_keylog_callback`)
- Intercepted keys sent via `send()` with `contentType: "keylog"`
- `on_fritap_message()` writes to keylog file [ssl_logger.py:530-534]()

Sources: [friTap/ssl_logger.py:199-200](), [friTap/ssl_logger.py:530-534](), [docs/getting-started/quick-start.md:18-36]()

### Use Case 2: Capture Decrypted Android App Traffic

**Scenario:** Analyze Instagram's SSL/TLS communications with full metadata tracking.

```bash
# Ensure frida-server is running on device
adb shell su -c "/data/local/tmp/frida-server &"

# Start comprehensive analysis
fritap -m -k instagram_keys.log --pcap instagram_traffic.pcap --json instagram_metadata.json com.instagram.android

# Expected output:
# [*] Android agent loaded
# [*] BoringSSL found & will be hooked
# [*] Java SSL libraries detected
# [*] Logging TLS keys to instagram_keys.log
```

**Use the app normally**. Traffic is captured in real-time as plaintext PCAP.

**Analyze results:**
```bash
# View traffic with tcpdump
tcpdump -r instagram_traffic.pcap -A | head -50

# Extract API endpoints from JSON metadata
cat instagram_metadata.json | jq '.connections[] | .dst_addr' | sort | uniq

# Check session statistics
cat instagram_metadata.json | jq '.statistics'
```

**Code Flow:**
- `-m` flag triggers Android platform detection [ssl_logger.py:841-860]()
- `load_android_hooking_agent()` in Frida agent loads Android-specific hooks
- `on_fritap_message()` processes both "datalog" and "keylog" messages [ssl_logger.py:381-560]()
- PCAP writer reconstructs packets from decrypted payloads [pcap.py]()
- JSON writer tracks connection metadata [ssl_logger.py:503-518]()

Sources: [friTap/ssl_logger.py:841-860](), [friTap/ssl_logger.py:381-560](), [docs/examples/android.md:42-70]()

### Use Case 3: Live Analysis with Wireshark

**Scenario:** Real-time traffic analysis using named pipes.

```bash
# Start live capture
fritap -l firefox

# Output:
# [*] Created named pipe for Wireshark live view to /tmp/tmp9is_q9_k/fritap_sharkfin
# [*] Now open this named pipe with Wireshark in another terminal: 
#     sudo wireshark -k -i /tmp/tmp9is_q9_k/fritap_sharkfin
# [*] friTap will continue after the named pipe is ready...
```

**In another terminal:**
```bash
sudo wireshark -k -i /tmp/tmp9is_q9_k/fritap_sharkfin
```

**Traffic appears in Wireshark in real-time** as you use the application.

**Code Flow:**
- `temp_fifo()` creates named pipe using `os.mkfifo()` [ssl_logger.py:371-378]()
- PCAP writer writes directly to FIFO instead of regular file [ssl_logger.py:214]()
- Wireshark reads from pipe as data is written
- On BrokenPipeError, session detaches gracefully [ssl_logger.py:526-528]()

Sources: [friTap/ssl_logger.py:206-214](), [friTap/ssl_logger.py:371-378](), [friTap/ssl_logger.py:526-528](), [USAGE.md:46-68]()

---

## Output Format Details

### Message Flow and Output Processing

```mermaid
graph LR
    subgraph "Frida Agent in Target"
        SSLRead["SSL_read() hook"]
        SSLWrite["SSL_write() hook"]
        KeyGen["Key generation hook"]
        SocketInfo["getpeername/getsockname<br/>Extract socket metadata"]
    end
    
    subgraph "Message Construction"
        DataMsg["Datalog message<br/>{contentType: 'datalog',<br/>function: 'SSL_read',<br/>src_addr, dst_addr,<br/>src_port, dst_port,<br/>ss_family, ssl_session_id}"]
        KeyMsg["Keylog message<br/>{contentType: 'keylog',<br/>keylog: 'CLIENT_RANDOM...'}"]
    end
    
    subgraph "on_fritap_message() Handler"
        Router["Message router<br/>ssl_logger.py:381-560"]
    end
    
    subgraph "Output Writers"
        PCAPWriter["PCAP.log_plaintext_payload()<br/>pcap.py"]
        KeylogFile["keylog_file.write()<br/>ssl_logger.py:532"]
        JSONSession["session_data dict<br/>ssl_logger.py:119-141"]
    end
    
    SSLRead --> SocketInfo
    SSLWrite --> SocketInfo
    SocketInfo --> DataMsg
    KeyGen --> KeyMsg
    
    DataMsg -->|"send(payload, data)"| Router
    KeyMsg -->|"send(payload)"| Router
    
    Router -->|"contentType: datalog"| PCAPWriter
    Router -->|"contentType: keylog"| KeylogFile
    Router -->|"All connections"| JSONSession
    
    style Router fill:#e1ffe1,stroke:#333,stroke-width:2px
```

**Message Types:**
- **datalog**: Contains decrypted traffic with socket metadata
- **keylog**: Contains TLS key material (CLIENT_RANDOM, MASTER_SECRET)
- **console**: Informational messages from agent

Sources: [friTap/ssl_logger.py:381-560](), [friTap/ssl_logger.py:119-141](), [friTap/pcap.py]()

### NSS Key Log Format

friTap writes keys in the standard NSS Key Log format, compatible with Wireshark and other TLS analysis tools.

**File Format:**
```
# Generated by friTap
CLIENT_RANDOM <client_random_hex> <master_secret_hex>
CLIENT_RANDOM <client_random_hex> <master_secret_hex>
...
```

**Example:**
```
CLIENT_RANDOM 5234567890abcdef1234567890abcdef1234567890abcdef1234567890abcdef 0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef
```

**Code Implementation:**
- Keylog file opened in `init_fritap()` [ssl_logger.py:199-200]()
- Deduplication using `keydump_Set` [ssl_logger.py:115]()
- Write to file in `on_fritap_message()` [ssl_logger.py:530-534]()
- Also tracked in JSON metadata [ssl_logger.py:452-458]()

| Component | Code Location | Purpose |
|-----------|--------------|---------|
| File creation | `ssl_logger.py:199-200` | Opens keylog file in write mode |
| Deduplication | `ssl_logger.py:115` | Prevents duplicate key entries |
| Write handler | `ssl_logger.py:530-534` | Writes keys to file and flushes |
| JSON tracking | `ssl_logger.py:452-458` | Also saves keys in session metadata |

Sources: [friTap/ssl_logger.py:199-200](), [friTap/ssl_logger.py:115](), [friTap/ssl_logger.py:530-534](), [friTap/ssl_logger.py:452-458]()

### PCAP File Structure

friTap reconstructs TCP/IP packets from decrypted SSL/TLS payloads using the `PCAP` class.

**Packet Construction:**
```python
# Pseudo-code from PCAP class
def log_plaintext_payload(ss_family, function, src_addr, src_port, dst_addr, dst_port, data):
    # Determine direction based on function name (SSL_read vs SSL_write)
    if function in SSL_READ:
        # Incoming traffic: swap src/dst
    else:
        # Outgoing traffic: use as-is
    
    # Build packet: Ethernet + IP + TCP + Data
    # Write to PCAP file
```

**Important Notes:**
- IP/TCP headers use default values (not from original encrypted packets)
- Socket metadata (src/dst IP:port) extracted from file descriptors
- For accurate packet timing/headers, use `--full_capture` with separate tcpdump
- Packets marked with TCP PSH flag for easy filtering

**Code Implementation:**
- PCAP initialization in `SSL_Logger.init_fritap()` [ssl_logger.py:182]()
- Packet logging in `on_fritap_message()` [ssl_logger.py:519-521]()
- TCP/IP reconstruction in `PCAP.log_plaintext_payload()` [pcap.py]()

Sources: [friTap/ssl_logger.py:182](), [friTap/ssl_logger.py:519-521](), [friTap/pcap.py](), [README.md:34]()

### JSON Metadata Format

friTap provides comprehensive session metadata in JSON format when using the `--json` flag.

**JSON Structure:**
```json
{
  "friTap_version": "1.4.1.5",
  "session_info": {
    "start_time": "2024-01-15T10:30:00+00:00",
    "target_app": "firefox",
    "mobile": false,
    "spawn": false
  },
  "connections": [
    {
      "timestamp": "2024-01-15T10:30:05+00:00",
      "function": "SSL_read",
      "ssl_session_id": "1234567890abcdef",
      "src_addr": "192.168.1.100",
      "src_port": 54321,
      "dst_addr": "93.184.216.34",
      "dst_port": 443,
      "ss_family": 2,
      "data_length": 1024
    }
  ],
  "key_extractions": [
    {
      "timestamp": "2024-01-15T10:30:05+00:00",
      "type": "key_extraction",
      "key_data": "CLIENT_RANDOM ..."
    }
  ],
  "statistics": {
    "total_connections": 42,
    "total_bytes_captured": 524288,
    "libraries_detected": ["NSS", "libssl.so.1.1"]
  },
  "errors": []
}
```

**Code Implementation:**
- Session data structure initialization [ssl_logger.py:119-141]()
- Connection tracking [ssl_logger.py:503-518]()
- Key extraction tracking [ssl_logger.py:452-458]()
- Error tracking [ssl_logger.py:336-346]()

**Usage:**
```bash
# Extract specific data with jq
cat metadata.json | jq '.statistics'
cat metadata.json | jq '.connections[] | select(.dst_port == 443) | .dst_addr' | sort | uniq
cat metadata.json | jq '.errors[] | select(.type == "frida_script_error")'
```

Sources: [friTap/ssl_logger.py:119-141](), [friTap/ssl_logger.py:503-518](), [friTap/ssl_logger.py:452-458]()

---

## Command-Line Reference

### Essential Flags

| Flag | Long Form | Description | Example |
|------|-----------|-------------|---------|
| `-k` | `--keylog <path>` | Save TLS keys to file | `-k keys.log` |
| `-p` | `--pcap <path>` | Save decrypted traffic as PCAP | `-p traffic.pcap` |
| `-j` | `--json <path>` | Save session metadata as JSON | `-j metadata.json` |
| `-m` | `--mobile` | Mobile app analysis (Android/iOS) | `-m com.example.app` |
| `-s` | `--spawn` | Spawn app instead of attach | `-s` |
| `-v` | `--verbose` | Show verbose output | `-v` |
| `-l` | `--live` | Live analysis with named pipe | `-l` |

### Advanced Flags

| Flag | Long Form | Description |
|------|-----------|-------------|
| `-do` | `--debugoutput` | Enable debug output only |
| `-d` | `--debug` | Debug mode with Chrome Inspector |
| `--enable_spawn_gating` | | Catch newly spawned processes |
| `--enable_default_fd` | | Use fallback socket info (127.0.0.1:1234↔2345) |
| `--full_capture` | | Full packet capture mode |
| `--patterns <json>` | | Pattern-based hooking |
| `--offsets <json>` | | Manual offset configuration |
| `-c` | `--custom_script <path>` | Execute custom Frida script |

Sources: [friTap/friTap.py:235-287](), [docs/getting-started/quick-start.md:370-381]()

---

## Troubleshooting Quick Fixes

### No Traffic Captured

**Problem:** PCAP file is empty or incomplete.

**Solutions:**
```bash
# Use default socket information
fritap --enable_default_fd --pcap traffic.pcap target

# Enable spawn gating for subprocess traffic
fritap --enable_spawn_gating --pcap traffic.pcap target

# Full capture mode with separate key extraction
fritap --full_capture -k keys.log target
```

**Code Context:** Default socket handling in `on_fritap_message()` [ssl_logger.py:462-521]()

### Permission Denied

**Problem:** Cannot attach to process.

**Solutions:**
```bash
# Linux/macOS: Use sudo
sudo fritap -k keys.log target

# Windows: Run as Administrator
# Or disable Windows Defender real-time protection temporarily

# Check ptrace_scope on Linux
cat /proc/sys/kernel/yama/ptrace_scope
# If non-zero, temporarily allow:
echo 0 | sudo tee /proc/sys/kernel/yama/ptrace_scope
```

### Mobile Device Not Found

**Problem:** `frida.InvalidArgumentError: device not found`

**Solutions:**
```bash
# List available devices
frida-ls-devices

# Specify device ID explicitly
fritap -m <device-id> com.example.app

# Android: Restart frida-server
adb shell su -c "killall frida-server"
adb shell su -c "/data/local/tmp/frida-server &"

# Check device connection
adb devices
```

Sources: [friTap/friTap.py:399-404](), [docs/getting-started/quick-start.md:258-297]()

---

## Next Steps

Now that you've completed the Quick Start Guide:

1. **Understand Core Concepts** - Read [Core Concepts](#2.3) for deeper understanding of dynamic instrumentation and SSL/TLS analysis
2. **Platform-Specific Guides** - See [Android Platform](#4.3), [Windows Platform](#4.2), or [Linux Platform](#4.1) for detailed platform setup
3. **Advanced Features** - Explore [Pattern-Based Hooking](#6.1) for stripped binaries and [Multi-Process Support](#6.2) for complex applications
4. **Troubleshooting** - Check [Troubleshooting](#11) for comprehensive problem resolution

Sources: [docs/getting-started/quick-start.md:336-345]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/advanced/patterns.md](docs/advanced/patterns.md)
- [docs/api/cli.md](docs/api/cli.md)
- [docs/api/python.md](docs/api/python.md)
- [docs/getting-started/concepts.md](docs/getting-started/concepts.md)
- [docs/troubleshooting/common-issues.md](docs/troubleshooting/common-issues.md)
- [friTap/_ssl_log.js](friTap/_ssl_log.js)
- [friTap/about.py](friTap/about.py)
- [friTap/friTap.py](friTap/friTap.py)
- [friTap/ssl_logger.py](friTap/ssl_logger.py)
- [package.json](package.json)

</details>



This page explains the fundamental architectural concepts underlying friTap's operation. Understanding these concepts will help you effectively use friTap and troubleshoot issues when they arise.

For installation and setup procedures, see [Installation](#2.1). For step-by-step usage examples, see [Quick Start Guide](#2.2). For detailed system architecture, see [System Architecture](#3).

## Two-Process Architecture

friTap operates as a two-process system: a **Python host process** that manages the session and processes output, and a **Frida agent** (JavaScript) that runs inside the target application's process space.

### Architecture Overview

```mermaid
graph TB
    subgraph "Host Process (Python)"
        CLI["CLI Entry Point<br/>friTap.py::cli()"]
        SSLLogger["SSL_Logger<br/>ssl_logger.py::SSL_Logger"]
        PCAPWriter["PCAP Writer<br/>pcap.py::PCAP"]
        KeylogFile["Key Log File<br/>ssl_logger.py::keylog_file"]
        JSONFile["JSON Output<br/>ssl_logger.py::json_file"]
        MessageHandler["Message Handler<br/>ssl_logger.py::on_fritap_message()"]
    end
    
    subgraph "Target Process (Frida Agent)"
        AgentEntry["Agent Entry<br/>agent/ssl_log.ts"]
        PlatformDetection["Platform Detection<br/>getDetailedPlatformInfo()"]
        HookInstaller["Hook Installer<br/>ssl_library_loader()"]
        SSLReadHook["SSL Read Hooks<br/>SSL_read, wolfSSL_read, etc."]
        SSLWriteHook["SSL Write Hooks<br/>SSL_write, wolfSSL_write, etc."]
        KeyLogHook["Key Log Hooks<br/>SSL_CTX_set_keylog_callback"]
    end
    
    subgraph "Target Application"
        AppCode["Application Code"]
        SSLLib["SSL/TLS Library<br/>libssl.so, libcrypto.so"]
    end
    
    CLI --> SSLLogger
    SSLLogger -->|"frida.attach() or<br/>frida.spawn()"| AgentEntry
    SSLLogger -->|"script.on('message')"| MessageHandler
    
    AgentEntry --> PlatformDetection
    PlatformDetection --> HookInstaller
    HookInstaller --> SSLReadHook
    HookInstaller --> SSLWriteHook
    HookInstaller --> KeyLogHook
    
    SSLReadHook -->|"Interceptor.attach()"| SSLLib
    SSLWriteHook -->|"Interceptor.attach()"| SSLLib
    KeyLogHook -->|"Interceptor.replace()"| SSLLib
    
    SSLLib --> AppCode
    
    SSLReadHook -->|"send({type:'datalog'})"| MessageHandler
    SSLWriteHook -->|"send({type:'datalog'})"| MessageHandler
    KeyLogHook -->|"send({type:'keylog'})"| MessageHandler
    
    MessageHandler -->|"contentType=='datalog'"| PCAPWriter
    MessageHandler -->|"contentType=='keylog'"| KeylogFile
    MessageHandler -->|"session_data"| JSONFile
```

**Sources:** [README.md:1-299](), [friTap/ssl_logger.py:46-154](), [friTap/_ssl_log.js:1-100](), High-level diagrams provided

### Python Host Process

The Python host process is responsible for:

| Component | Purpose | Key Class/Function |
|-----------|---------|-------------------|
| **Session Management** | Initialize and control analysis session | `SSL_Logger.__init__()` [friTap/ssl_logger.py:48-154]() |
| **Frida Connection** | Connect to target via USB/local/remote | `start_fritap_session()` [friTap/ssl_logger.py:584-730]() |
| **Message Processing** | Handle messages from agent | `on_fritap_message()` [friTap/ssl_logger.py:381-560]() |
| **Output Generation** | Write PCAP, keylog, JSON files | `PCAP` class [friTap/pcap.py](), `keylog_file` [friTap/ssl_logger.py:200-201]() |

**Sources:** [friTap/ssl_logger.py:46-154](), [friTap/friTap.py:212-457]()

### Frida Agent (Target Process)

The Frida agent is injected JavaScript code that runs inside the target application:

| Component | Location | Purpose |
|-----------|----------|---------|
| **Agent Core** | `agent/ssl_log.ts` (compiled to `friTap/_ssl_log.js`) | Entry point, platform detection, orchestration |
| **Platform Loaders** | `load_linux_hooking_agent()`, `load_android_hooking_agent()`, etc. | Platform-specific initialization |
| **Library Handlers** | OpenSSL, BoringSSL, NSS, GnuTLS classes | SSL/TLS library-specific hooks |
| **Module Mapping** | `module_library_mapping` | Regex patterns to identify SSL libraries |

**Sources:** [friTap/_ssl_log.js:1-10](), High-level diagram "Diagram 2: Frida Agent Architecture"

## Dynamic Instrumentation with Frida

friTap uses [Frida](https://frida.re/), a dynamic instrumentation framework, to inject code into running processes without modifying the application binary.

### Frida Injection Process

```mermaid
graph LR
    subgraph "Step 1: Connection"
        FridaDevice["frida.get_device()<br/>ssl_logger.py:668-715"]
        DeviceType{Device Type?}
        LocalDevice["Local System"]
        USBDevice["USB Device (mobile)"]
        RemoteDevice["Remote Host"]
    end
    
    subgraph "Step 2: Process Targeting"
        AttachMode["frida.attach(PID)<br/>ssl_logger.py:726"]
        SpawnMode["frida.spawn(app)<br/>ssl_logger.py:671-707"]
        ProcessObj["frida.core.Process"]
    end
    
    subgraph "Step 3: Script Injection"
        LoadScript["session.create_script()<br/>ssl_logger.py:853-863"]
        AgentCode["_ssl_log.js contents<br/>loaded from file"]
        ScriptLoad["script.load()"]
    end
    
    subgraph "Step 4: Hook Installation"
        AgentInit["rpc.exports.init()"]
        InstallHooks["Install Interceptor.attach()"]
    end
    
    FridaDevice --> DeviceType
    DeviceType -->|local| LocalDevice
    DeviceType -->|USB| USBDevice
    DeviceType -->|remote| RemoteDevice
    
    LocalDevice --> AttachMode
    LocalDevice --> SpawnMode
    USBDevice --> AttachMode
    USBDevice --> SpawnMode
    RemoteDevice --> AttachMode
    
    AttachMode --> ProcessObj
    SpawnMode --> ProcessObj
    
    ProcessObj --> LoadScript
    AgentCode --> LoadScript
    LoadScript --> ScriptLoad
    ScriptLoad --> AgentInit
    AgentInit --> InstallHooks
```

**Sources:** [friTap/ssl_logger.py:584-730](), [friTap/ssl_logger.py:853-863]()

### Memory Access and Function Hooking

Frida provides direct access to process memory and the ability to intercept function calls:

```mermaid
graph TB
    subgraph "Memory Space"
        LibSSL["libssl.so loaded at<br/>base address (e.g., 0x7ffff7800000)"]
        SSLReadAddr["SSL_read function at<br/>offset from base"]
        SSLWriteAddr["SSL_write function at<br/>offset from base"]
    end
    
    subgraph "Frida APIs"
        ModuleGetExport["Module.getExportByName()<br/>(symbol-based)"]
        MemoryScan["Memory.scan()<br/>(pattern-based)"]
        InterceptorAttach["Interceptor.attach(address, hooks)"]
    end
    
    subgraph "Hook Callbacks"
        OnEnter["onEnter(args)<br/>- Capture function arguments<br/>- Read SSL context"]
        OnLeave["onLeave(retval)<br/>- Capture return value<br/>- Read plaintext buffer<br/>- Get socket info"]
    end
    
    LibSSL --> ModuleGetExport
    LibSSL --> MemoryScan
    
    ModuleGetExport -->|"resolve address"| SSLReadAddr
    MemoryScan -->|"find pattern"| SSLReadAddr
    
    SSLReadAddr --> InterceptorAttach
    SSLWriteAddr --> InterceptorAttach
    
    InterceptorAttach --> OnEnter
    InterceptorAttach --> OnLeave
    
    OnEnter -->|"extract data"| SendMessage["send() to Python host"]
    OnLeave -->|"extract data"| SendMessage
```

**Sources:** High-level diagram "Diagram 2: Frida Agent Architecture", [docs/advanced/patterns.md:532-595]()

## Hooking Strategies

friTap supports three different strategies to locate and hook SSL/TLS functions, falling back automatically when one strategy fails.

### Strategy Comparison

| Strategy | When Used | Mechanism | Configuration |
|----------|-----------|-----------|---------------|
| **Symbol-Based** | Libraries with exported symbols | `Module.getExportByName("libssl.so", "SSL_read")` | Default (no config needed) |
| **Pattern-Based** | Stripped libraries, static linking | `Memory.scan(base, size, pattern)` | `--patterns patterns.json` |
| **Offset-Based** | Known memory layouts | `base_address.add(offset)` | `--offsets offsets.json` |

**Sources:** [docs/getting-started/concepts.md:123-158](), [docs/advanced/patterns.md:1-605](), [README.md:73-114]()

### Symbol-Based Hooking (Default)

The default strategy uses exported symbol names to locate functions:

```mermaid
graph LR
    subgraph "Target Library"
        LibModule["Process.getModuleByName('libssl.so')"]
        SymbolTable["Export Symbol Table"]
        SSLReadSym["'SSL_read' -> 0x12345678"]
    end
    
    subgraph "Hooking Process"
        GetExport["Module.getExportByName('libssl.so', 'SSL_read')"]
        ResolvedAddr["NativePointer: 0x12345678"]
        AttachHook["Interceptor.attach(address, callbacks)"]
    end
    
    LibModule --> SymbolTable
    SymbolTable --> SSLReadSym
    SSLReadSym --> GetExport
    GetExport --> ResolvedAddr
    ResolvedAddr --> AttachHook
```

**Example function names hooked:**
- OpenSSL: `SSL_read`, `SSL_write`, `SSL_CTX_set_keylog_callback`
- NSS: `PR_Read`, `PR_Write`, `PK11_ExtractKeyValue`
- GnuTLS: `gnutls_record_recv`, `gnutls_record_send`

**Sources:** [friTap/ssl_logger.py:42-44](), [docs/getting-started/concepts.md:126-139]()

### Pattern-Based Hooking

When symbols are stripped or libraries are statically linked (common in Flutter, Cronet), friTap uses byte pattern matching:

```mermaid
graph TB
    subgraph "Pattern Definition"
        PatternJSON["patterns.json<br/>--patterns parameter"]
        PatternStructure["modules -> platform -> arch -> action<br/>e.g., 'libflutter.so' -> 'android' -> 'arm64' -> 'Dump-Keys'"]
        PrimaryPattern["primary: '3F 23 03 D5 FF C3 01 D1...'"]
        FallbackPattern["fallback: 'FF 43 02 D1 FD 7B 05 A9...'"]
    end
    
    subgraph "Pattern Matching"
        MemoryScan["Memory.scan(module.base, module.size, pattern)"]
        ScanCallback["onMatch(address, size)"]
        FoundAddress["Matched address"]
    end
    
    subgraph "Pattern Categories"
        DumpKeys["Dump-Keys<br/>(ssl_log_secret)"]
        InstallCallback["Install-Key-Log-Callback"]
        SSLRead["SSL_Read"]
        SSLWrite["SSL_Write"]
    end
    
    PatternJSON --> PatternStructure
    PatternStructure --> PrimaryPattern
    PatternStructure --> FallbackPattern
    
    PrimaryPattern --> MemoryScan
    FallbackPattern -->|"if primary fails"| MemoryScan
    
    MemoryScan --> ScanCallback
    ScanCallback --> FoundAddress
    
    FoundAddress --> DumpKeys
    FoundAddress --> InstallCallback
    FoundAddress --> SSLRead
    FoundAddress --> SSLWrite
```

**Sources:** [README.md:73-106](), [docs/advanced/patterns.md:20-95](), [friTap/ssl_logger.py:196-197]()

### Offset-Based Hooking

For manually analyzed binaries with known function offsets:

```mermaid
graph LR
    subgraph "Offset Configuration"
        OffsetJSON["offsets.json<br/>--offsets parameter"]
        BaseAddr["base_address: 0x7000000000"]
        FuncOffset["functions.SSL_read.offset: 0x1234"]
    end
    
    subgraph "Address Calculation"
        CalcAddr["calculated_address =<br/>base_address + offset"]
        FinalAddr["0x7000001234"]
    end
    
    subgraph "Hook Installation"
        AttachToAddr["Interceptor.attach(address, hooks)"]
    end
    
    OffsetJSON --> BaseAddr
    OffsetJSON --> FuncOffset
    
    BaseAddr --> CalcAddr
    FuncOffset --> CalcAddr
    CalcAddr --> FinalAddr
    FinalAddr --> AttachToAddr
```

**Sources:** [README.md:108-113](), [docs/api/cli.md:138-165](), [friTap/ssl_logger.py:184-195]()

## Data Capture Modes

friTap supports two distinct data capture modes, each serving different analysis needs.

### Key Extraction vs Traffic Decryption

```mermaid
graph TB
    subgraph "Key Extraction Mode (-k keys.log)"
        KeyHooks["Hook key generation functions:<br/>- SSL_CTX_set_keylog_callback<br/>- ssl_log_secret<br/>- master secret generation"]
        KeyCapture["Capture:<br/>- CLIENT_RANDOM<br/>- Master secrets<br/>- TLS 1.3 secrets"]
        KeyFormat["Format as NSS Key Log:<br/>CLIENT_RANDOM <random> <secret>"]
        KeyFile["keys.log<br/>keylog_file.write()"]
    end
    
    subgraph "Traffic Decryption Mode (-p traffic.pcap)"
        TrafficHooks["Hook I/O functions:<br/>- SSL_read/SSL_write<br/>- PR_Read/PR_Write<br/>- gnutls_record_recv/send"]
        TrafficCapture["Capture:<br/>- Plaintext data<br/>- Socket info (src/dst)<br/>- Sequence numbers"]
        TrafficFormat["Reconstruct TCP/IP packets<br/>with plaintext payload"]
        PCAPFile["traffic.pcap<br/>PCAP.log_plaintext_payload()"]
    end
    
    subgraph "Combined Mode (-k keys.log -p traffic.pcap)"
        BothModes["Install both hook types"]
        KeyOutput["keys.log"]
        PCAPOutput["traffic.pcap"]
        UseCase["Use case: Decrypt non-friTap captures<br/>or future analysis"]
    end
    
    KeyHooks --> KeyCapture
    KeyCapture --> KeyFormat
    KeyFormat --> KeyFile
    
    TrafficHooks --> TrafficCapture
    TrafficCapture --> TrafficFormat
    TrafficFormat --> PCAPFile
    
    BothModes --> KeyOutput
    BothModes --> PCAPOutput
```

**Sources:** [README.md:24-25](), [friTap/ssl_logger.py:199-201](), [friTap/ssl_logger.py:519-528](), [docs/getting-started/concepts.md:88-102]()

### Capture Mode Details

| Mode | CLI Flag | Captures | Output Format | Use Case |
|------|----------|----------|---------------|----------|
| **Key Only** | `-k keys.log` | TLS session keys | NSS Key Log format | External packet capture (tcpdump, Wireshark) |
| **Traffic Only** | `-p traffic.pcap` | Decrypted plaintext | PCAP with fake TCP/IP | Self-contained analysis |
| **Combined** | `-k keys.log -p traffic.pcap` | Both keys and traffic | Both files | Maximum flexibility |
| **Full Capture** | `--full_capture -k keys.log` | All network traffic + keys | PCAP (encrypted) + keys | Complete packet capture with decryption capability |

**Sources:** [friTap/ssl_logger.py:48-154](), [docs/api/cli.md:19-103]()

## Process Targeting

friTap can target applications in two ways: attaching to an existing process or spawning a new one under instrumentation.

### Attach vs Spawn

```mermaid
graph TB
    subgraph "Attach Mode (default)"
        FindProcess["Find process by name/PID<br/>ssl_logger.py:716-730"]
        AttachToProcess["frida.attach(pid)<br/>ssl_logger.py:726"]
        ProcessRunning["Process already running<br/>(may miss initialization)"]
        HookAfterStart["Hooks installed after<br/>application startup"]
    end
    
    subgraph "Spawn Mode (-s flag)"
        SpawnProcess["frida.spawn(app)<br/>ssl_logger.py:671-707"]
        ProcessSuspended["Process starts suspended"]
        InstallHooksFirst["Install hooks while suspended"]
        ResumeProcess["frida.resume(pid)<br/>ssl_logger.py:707"]
        CaptureInit["Capture initialization traffic"]
    end
    
    subgraph "Common Path"
        CreateSession["session.create_script()<br/>ssl_logger.py:853"]
        LoadAgent["script.load()"]
        StartMonitoring["Begin monitoring"]
    end
    
    FindProcess --> AttachToProcess
    AttachToProcess --> ProcessRunning
    ProcessRunning --> HookAfterStart
    
    SpawnProcess --> ProcessSuspended
    ProcessSuspended --> InstallHooksFirst
    InstallHooksFirst --> ResumeProcess
    ResumeProcess --> CaptureInit
    
    HookAfterStart --> CreateSession
    CaptureInit --> CreateSession
    CreateSession --> LoadAgent
    LoadAgent --> StartMonitoring
```

**Sources:** [friTap/ssl_logger.py:584-730](), [docs/getting-started/concepts.md:63-75]()

### Spawn Gating (Multi-Process Support)

Modern applications often spawn child processes. friTap provides spawn gating to intercept these:

| Flag | Behavior | Use Case |
|------|----------|----------|
| `--enable_spawn_gating` | Intercept processes matching target name | Chrome renderer processes, Android services |
| `--spawn_gating_all` | Intercept ALL new processes (⚠️ use with caution) | System-wide analysis |
| `--enable_child_gating` | Intercept forked child processes | Applications using fork() |

**Sources:** [friTap/ssl_logger.py:87-88](), [docs/api/cli.md:179-217](), [friTap/ssl_logger.py:582-583]()

## Message-Based Communication

The Frida agent and Python host communicate via a message-passing protocol.

### Message Flow

```mermaid
graph LR
    subgraph "Frida Agent (JavaScript)"
        SSLHook["SSL function hook<br/>(onEnter/onLeave)"]
        CreateMessage["Create message object:<br/>{type:'send', payload:{...}}"]
        SendMessage["send(message, data)"]
    end
    
    subgraph "Message Types"
        DatalogMsg["contentType: 'datalog'<br/>- function name<br/>- src/dst addresses<br/>- port numbers<br/>- data buffer"]
        KeylogMsg["contentType: 'keylog'<br/>- key material string<br/>(NSS Key Log format)"]
        ConsoleMsg["contentType: 'console'<br/>- debug/info messages"]
    end
    
    subgraph "Python Host"
        MessageHandler["on_fritap_message()<br/>ssl_logger.py:381-560"]
        RouteMessage{Route by<br/>contentType}
        ProcessDatalog["PCAP.log_plaintext_payload()<br/>ssl_logger.py:519-528"]
        ProcessKeylog["keylog_file.write()<br/>ssl_logger.py:530-534"]
        ProcessConsole["logger.info()<br/>ssl_logger.py:434-437"]
    end
    
    SSLHook --> CreateMessage
    CreateMessage --> DatalogMsg
    CreateMessage --> KeylogMsg
    CreateMessage --> ConsoleMsg
    
    DatalogMsg --> SendMessage
    KeylogMsg --> SendMessage
    ConsoleMsg --> SendMessage
    
    SendMessage -->|"script.on('message')"| MessageHandler
    MessageHandler --> RouteMessage
    
    RouteMessage -->|"datalog"| ProcessDatalog
    RouteMessage -->|"keylog"| ProcessKeylog
    RouteMessage -->|"console"| ProcessConsole
```

**Sources:** [friTap/ssl_logger.py:381-560](), High-level diagram "Diagram 3: Data Flow and Output Pipeline"

### Message Structure

**Datalog Message** (decrypted traffic):
```javascript
{
    type: "send",
    payload: {
        contentType: "datalog",
        function: "SSL_read",           // or "SSL_write"
        ssl_session_id: "0x12345678",
        ss_family: 2,                   // AF_INET or AF_INET6
        src_addr: "192.168.1.100",
        src_port: 54321,
        dst_addr: "93.184.216.34",
        dst_port: 443
    },
    data: <Buffer...>  // Plaintext data
}
```

**Keylog Message** (TLS keys):
```javascript
{
    type: "send",
    payload: {
        contentType: "keylog",
        keylog: "CLIENT_RANDOM 5234567890abcdef... F2E8000B123456..."
    }
}
```

**Sources:** [friTap/ssl_logger.py:381-560](), [friTap/ssl_logger.py:462-528]()

## Output Formats

friTap produces three types of output files, each serving different analysis needs.

### Output Format Comparison

```mermaid
graph TB
    subgraph "NSS Key Log Format (.log)"
        KeyLogFormat["Plain text file with lines:<br/>CLIENT_RANDOM <32-byte-random> <48-byte-secret>"]
        KeyLogUse["Used by Wireshark/tshark:<br/>Edit -> Preferences -> Protocols -> TLS<br/>-> (Pre)-Master-Secret log filename"]
        KeyLogSize["Small file size (few KB)"]
    end
    
    subgraph "PCAP Format (.pcap)"
        PCAPFormat["Binary packet capture:<br/>- Ethernet header<br/>- IP header<br/>- TCP header<br/>- Plaintext payload"]
        PCAPUse["Open with:<br/>- Wireshark<br/>- tcpdump<br/>- scapy"]
        PCAPSize["Size proportional to traffic"]
    end
    
    subgraph "JSON Format (.json)"
        JSONFormat["Structured metadata:<br/>- Session info<br/>- Connection records<br/>- Statistics<br/>- Error log"]
        JSONUse["Machine-readable format for:<br/>- Automation<br/>- Analysis pipelines<br/>- Custom tooling"]
        JSONSize["Variable (metadata only)"]
    end
    
    subgraph "Output Generation"
        Agent["Frida Agent"]
        Handler["on_fritap_message()"]
    end
    
    Agent --> Handler
    Handler -->|"contentType=='keylog'"| KeyLogFormat
    Handler -->|"contentType=='datalog'"| PCAPFormat
    Handler -->|"session_data"| JSONFormat
```

**Sources:** [friTap/ssl_logger.py:199-204](), [docs/api/cli.md:19-65](), [friTap/ssl_logger.py:119-141]()

### NSS Key Log Format

The NSS Key Log format is the de facto standard for sharing TLS keys:

**File Structure:**
```
CLIENT_RANDOM 52345678901234567890123456789012 ABCDEF1234567890...
CLIENT_RANDOM 98765432109876543210987654321098 FEDCBA0987654321...
SERVER_HANDSHAKE_TRAFFIC_SECRET 52345678... 1234567890ABCDEF...
CLIENT_HANDSHAKE_TRAFFIC_SECRET 52345678... FEDCBA0987654321...
```

**Implementation:**
- Written by: `keylog_file.write()` [friTap/ssl_logger.py:532-534]()
- Deduplication: `keydump_Set` prevents duplicate entries [friTap/ssl_logger.py:115](), [friTap/ssl_logger.py:531-534]()
- Format: One key per line, space-separated fields

**Sources:** [friTap/ssl_logger.py:199-201](), [friTap/ssl_logger.py:530-534](), [docs/api/cli.md:32-36]()

### PCAP Format

friTap generates standard PCAP files containing reconstructed TCP/IP packets with plaintext payloads:

**Packet Structure:**
```
┌─────────────────────┐
│ Ethernet Header     │ (14 bytes)
├─────────────────────┤
│ IP Header           │ (20 bytes, IPv4 or 40 bytes, IPv6)
├─────────────────────┤
│ TCP Header          │ (20 bytes minimum)
├─────────────────────┤
│ Plaintext Payload   │ (captured from SSL_read/SSL_write)
└─────────────────────┘
```

**Implementation:**
- Class: `PCAP` [friTap/pcap.py]()
- Method: `log_plaintext_payload()` [friTap/ssl_logger.py:520-521]()
- Socket info: Retrieved via `getpeername()`/`getsockname()` or defaults [friTap/ssl_logger.py:462-502]()

**Sources:** [friTap/pcap.py](), [friTap/ssl_logger.py:182-183](), [friTap/ssl_logger.py:519-528]()

### JSON Output Format

JSON output provides structured metadata about the analysis session:

**Schema Structure:**
```javascript
{
    "friTap_version": "1.4.1.5",
    "session_info": {
        "start_time": "2024-01-15T10:30:00Z",
        "target_app": "com.example.app",
        "mobile": true,
        "spawn": false
    },
    "ssl_sessions": [...],
    "connections": [
        {
            "timestamp": "2024-01-15T10:30:15Z",
            "function": "SSL_read",
            "ssl_session_id": "0x12345678",
            "src_addr": "192.168.1.100",
            "src_port": 54321,
            "dst_addr": "93.184.216.34",
            "dst_port": 443,
            "data_length": 1024
        }
    ],
    "key_extractions": [...],
    "errors": [...],
    "statistics": {
        "total_sessions": 15,
        "total_connections": 234,
        "total_bytes_captured": 1048576,
        "libraries_detected": ["OpenSSL", "BoringSSL"]
    }
}
```

**Implementation:**
- Initialized: `session_data` dictionary [friTap/ssl_logger.py:119-141]()
- Updated: Throughout `on_fritap_message()` [friTap/ssl_logger.py:451-518]()
- Written: `json_file` [friTap/ssl_logger.py:202-204]()

**Sources:** [friTap/ssl_logger.py:119-141](), [friTap/ssl_logger.py:203-204](), [docs/api/cli.md:61-65]()

## Platform Differences

friTap adapts its behavior based on the target platform, loading platform-specific agents and hooking strategies.

### Platform Detection and Loading

```mermaid
graph TB
    subgraph "Agent Entry Point"
        Entry["agent/ssl_log.ts<br/>main entry point"]
        Detection["getDetailedPlatformInfo()<br/>Process.platform + checks"]
    end
    
    subgraph "Platform Checks"
        IsLinux{"Process.platform<br/>== 'linux'?"}
        IsWindows{"Process.platform<br/>== 'win32'?"}
        IsAndroid{"Java.available<br/>|| Process.findModuleByName<br/>('libc.so')?"}
        IsiOS{"ObjC.available?"}
    end
    
    subgraph "Platform Agents"
        LoadLinux["load_linux_hooking_agent()"]
        LoadWindows["load_windows_hooking_agent()<br/>+ load_windows_lsass_agent()"]
        LoadAndroid["load_android_hooking_agent()"]
        LoadiOS["load_ios_hooking_agent()"]
    end
    
    subgraph "Library Detection"
        ModuleMapping["module_library_mapping<br/>(regex patterns)"]
        SSLLibLoader["ssl_library_loader()"]
    end
    
    Entry --> Detection
    Detection --> IsLinux
    Detection --> IsWindows
    Detection --> IsAndroid
    Detection --> IsiOS
    
    IsLinux -->|Yes| LoadLinux
    IsWindows -->|Yes| LoadWindows
    IsAndroid -->|Yes| LoadAndroid
    IsiOS -->|Yes| LoadiOS
    
    LoadLinux --> ModuleMapping
    LoadWindows --> ModuleMapping
    LoadAndroid --> ModuleMapping
    LoadiOS --> ModuleMapping
    
    ModuleMapping --> SSLLibLoader
```

**Sources:** High-level diagram "Diagram 2: Frida Agent Architecture", [friTap/_ssl_log.js:1-100]()

### Platform-Specific Features

| Platform | Special Features | Key Differences |
|----------|-----------------|-----------------|
| **Linux** | Standard dlopen hooking | Wide SSL library support (OpenSSL, NSS, GnuTLS) |
| **Windows** | LSASS hooking for Schannel | Dual process hooking (app + lsass.exe) [friTap/friTap.py:315-325]() |
| **Android** | Java + Native dual hooks, anti-root bypass | Requires frida-server, supports Conscrypt [friTap/ssl_logger.py:69]() |
| **iOS** | Objective-C bridge | Limited library support, requires jailbreak |
| **macOS** | Similar to iOS | BoringSSL focus, SecureTransport not supported |

**Sources:** [friTap/friTap.py:315-327](), [friTap/ssl_logger.py:69](), High-level diagram "Diagram 4: Platform-Specific Architectures"

## Summary

Understanding these core concepts provides the foundation for effective use of friTap:

1. **Two-Process Architecture**: Python host (`SSL_Logger`) manages sessions; JavaScript agent hooks SSL functions in target process
2. **Hooking Strategies**: Symbol-based (default) → Pattern-based (stripped libs) → Offset-based (manual config)
3. **Data Capture Modes**: Key extraction (`-k`) for external captures; traffic decryption (`-p`) for self-contained analysis
4. **Process Targeting**: Attach to running processes (default) or spawn under instrumentation (`-s`)
5. **Message Communication**: Agent sends `datalog`/`keylog` messages via `send()`; host routes via `on_fritap_message()`
6. **Output Formats**: NSS Key Log for Wireshark, PCAP for packet analysis, JSON for automation

For detailed architectural documentation, see [System Architecture](#3). For platform-specific details, see [Platform Support](#4).

**Sources:** All sections above, [README.md:1-299](), [friTap/ssl_logger.py:1-1147](), [docs/getting-started/concepts.md:1-404]()

---

# Page: System Architecture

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

# Page: Python Host Architecture

# Python Host Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [agent/windows/sspi.ts](agent/windows/sspi.ts)
- [create_legacy_agent/package.json](create_legacy_agent/package.json)
- [create_standalone_release/__init__.py](create_standalone_release/__init__.py)
- [create_standalone_release/android.py](create_standalone_release/android.py)
- [create_standalone_release/createRelease.py](create_standalone_release/createRelease.py)
- [create_standalone_release/friTap_release_template.py](create_standalone_release/friTap_release_template.py)
- [create_standalone_release/pcap.py](create_standalone_release/pcap.py)
- [friTap.py](friTap.py)
- [friTap/__init__.py](friTap/__init__.py)
- [friTap/_ssl_log.js](friTap/_ssl_log.js)
- [friTap/_ssl_log_legacy.js](friTap/_ssl_log_legacy.js)
- [friTap/about.py](friTap/about.py)
- [friTap/friTap.py](friTap/friTap.py)
- [friTap/ssl_logger.py](friTap/ssl_logger.py)
- [package.json](package.json)

</details>



This document describes the Python host process architecture that runs on the analyst's machine. The host process manages Frida connections, handles messages from the injected agent, and writes captured data to various output formats. For information about the JavaScript agent that runs inside target processes, see [Frida Agent Architecture](#3.2). For details on output file formats, see [Output Formats](#9).

---

## Architecture Overview

The Python host is organized around the `SSL_Logger` class, which orchestrates all host-side operations. The architecture follows a message-driven design where the Frida agent sends messages to the host, which routes them to appropriate output processors.

```mermaid
graph TB
    subgraph "CLI Entry Point"
        MainCLI["friTap.py::cli()"]
        ArgParser["ArgParser<br/>(argument parsing)"]
    end
    
    subgraph "Core Session Manager"
        SSLLogger["ssl_logger.py::SSL_Logger"]
        InitFritap["init_fritap()<br/>(initialization)"]
        StartSession["start_fritap_session()<br/>(session startup)"]
        InstallSignals["install_signal_handler()<br/>(cleanup on exit)"]
    end
    
    subgraph "Frida Connection Layer"
        DeviceSelection["Device Selection<br/>get_local_device()<br/>get_usb_device()<br/>add_remote_device()"]
        ProcessAttach["Process Attach/Spawn<br/>device.attach()<br/>device.spawn()"]
        ScriptLoad["Script Loading<br/>process.create_script()<br/>script.load()"]
    end
    
    subgraph "Message Routing"
        OnMessage["on_fritap_message()<br/>(primary callback)"]
        OnCustom["on_custom_hook_message()<br/>(custom scripts)"]
        MessageRouter["Message Router<br/>by contentType"]
    end
    
    subgraph "Output Processors"
        PCAPWriter["PCAP Writer<br/>pcap.py::PCAP"]
        KeylogWriter["Keylog Writer<br/>(NSS Key Log format)"]
        JSONWriter["JSON Writer<br/>(session metadata)"]
        ConsoleOut["Console Output<br/>(verbose logging)"]
    end
    
    subgraph "Platform-Specific"
        LsassHook["LsassHookManager<br/>(Windows only)"]
        AndroidMgr["Android Manager<br/>AndroidFridaManager"]
    end
    
    MainCLI --> ArgParser
    ArgParser --> SSLLogger
    SSLLogger --> InitFritap
    InitFritap --> DeviceSelection
    InitFritap --> PCAPWriter
    InitFritap --> KeylogWriter
    InitFritap --> JSONWriter
    
    SSLLogger --> StartSession
    StartSession --> ProcessAttach
    ProcessAttach --> ScriptLoad
    
    ScriptLoad --> OnMessage
    ScriptLoad --> OnCustom
    OnMessage --> MessageRouter
    
    MessageRouter --> PCAPWriter
    MessageRouter --> KeylogWriter
    MessageRouter --> JSONWriter
    MessageRouter --> ConsoleOut
    
    SSLLogger --> InstallSignals
    SSLLogger --> LsassHook
    SSLLogger --> AndroidMgr
    
    style SSLLogger fill:#f9f9f9,stroke:#333,stroke-width:3px
    style OnMessage fill:#f9f9f9,stroke:#333,stroke-width:2px
    style MessageRouter fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [friTap/ssl_logger.py:46-154](), [friTap/friTap.py:212-289]()

---

## SSL_Logger Class

The `SSL_Logger` class is the central orchestrator of the Python host. It encapsulates all host-side functionality including Frida connection management, message handling, and output writing.

### Class Structure

```mermaid
classDiagram
    class SSL_Logger {
        +str target_app
        +bool mobile
        +bool spawn
        +bool verbose
        +bool debug
        +PCAP pcap_obj
        +file keylog_file
        +file json_file
        +Script script
        +Process process
        +Device device
        +dict session_data
        
        +__init__(app, pcap_name, verbose, spawn, ...)
        +init_fritap()
        +start_fritap_session()
        +on_fritap_message(message, data)
        +on_custom_hook_message(message, data)
        +on_detach(reason)
        +install_signal_handler()
        +cleanup(live, socket_trace, ...)
        +finish_fritap()
    }
    
    class PCAP {
        +str pcap_file_name
        +dict ssl_sessions
        +log_plaintext_payload(...)
        +create_application_traffic_pcap(...)
    }
    
    class LsassHookManager {
        +SSL_Logger lsass_logger
        +Thread lsass_thread
        +bool running
        +start_lsass_hook(...)
        +stop_lsass_hook()
    }
    
    SSL_Logger --> PCAP : uses
    SSL_Logger --> LsassHookManager : creates (Windows)
```

**Constructor Parameters**

The `SSL_Logger` constructor accepts extensive configuration:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `app` | str | Target application (PID, name, or package) |
| `pcap_name` | str/None | Output PCAP file path |
| `verbose` | bool | Enable verbose console output |
| `spawn` | bool | Spawn process vs attach to existing |
| `keylog` | bool/str | NSS Key Log file path |
| `mobile` | bool/str | Mobile device (Android/iOS) mode |
| `live` | bool | Live Wireshark pipe mode |
| `debug_mode` | bool | Enable Frida debugger |
| `full_capture` | bool | Full packet capture mode |
| `socket_trace` | bool/str | Socket tracing mode |
| `host` | str | Remote Frida host (ip:port) |
| `offsets` | str/None | Manual offset configuration |
| `patterns` | str/None | Pattern-based hooking config |
| `custom_hook_script` | str/None | Custom Frida script path |
| `json_output` | str/None | JSON metadata output path |
| `install_lsass_hook` | bool | Hook LSASS on Windows |
| `timeout` | int/None | Process resume timeout |

**Sources:** [friTap/ssl_logger.py:46-154]()

### Initialization Flow

The initialization process follows a specific sequence:

```mermaid
sequenceDiagram
    participant CLI as friTap.py::cli()
    participant Logger as SSL_Logger
    participant Init as init_fritap()
    participant PCAP as PCAP
    participant Files as File Handles
    
    CLI->>Logger: __init__(parameters)
    Logger->>Logger: Setup logging
    Logger->>Logger: Store configuration
    Logger->>Logger: Initialize session_data dict
    
    Logger->>Init: init_fritap()
    
    Init->>Init: Select Frida agent script<br/>(_ssl_log.js vs _ssl_log_legacy.js)
    
    alt PCAP output requested
        Init->>PCAP: Create PCAP(pcap_name, ...)
        PCAP-->>Init: pcap_obj
    end
    
    alt Keylog output requested
        Init->>Files: Open keylog file for writing
        Files-->>Init: keylog_file
    end
    
    alt JSON output requested
        Init->>Files: Open JSON file for writing
        Files-->>Init: json_file
    end
    
    alt Live mode
        Init->>Init: temp_fifo() - create named pipe
        Init->>PCAP: Create PCAP(fifo_path, ...)
    end
    
    Init->>Init: Load offsets/patterns if provided
    Init-->>Logger: Initialization complete
```

**Sources:** [friTap/ssl_logger.py:175-215]()

---

## CLI Entry Point

The `friTap.py` module provides the command-line interface. It uses `ArgParser` (a custom `argparse.ArgumentParser` subclass) to parse arguments and instantiate `SSL_Logger`.

### CLI Flow

```mermaid
graph TB
    Start["main() entry point"]
    CLI["cli() function"]
    ParseArgs["ArgParser.parse_args()"]
    LogSetup["Configure logging<br/>(log level, formatters)"]
    
    CheckListLibs{--list-libraries<br/>flag?}
    InspectLibs["temp_ssl_log.inspect_libraries()"]
    
    CheckWindows{Windows<br/>platform?}
    LsassCheck{--no-lsass<br/>flag?}
    StartLsass["hook_lsass()<br/>(background thread)"]
    
    CreateLogger["SSL_Logger(args)"]
    InstallSignal["ssl_log.install_signal_handler()"]
    StartSession["ssl_log.start_fritap_session()"]
    
    MainLoop["Main loop<br/>(wait for interrupts)"]
    Cleanup["Cleanup on exit"]
    
    Start --> CLI
    CLI --> ParseArgs
    ParseArgs --> LogSetup
    
    LogSetup --> CheckListLibs
    CheckListLibs -->|Yes| InspectLibs
    CheckListLibs -->|No| CheckWindows
    
    CheckWindows -->|Yes| LsassCheck
    CheckWindows -->|No| CreateLogger
    
    LsassCheck -->|Skip LSASS| CreateLogger
    LsassCheck -->|Hook LSASS| StartLsass
    StartLsass --> CreateLogger
    
    CreateLogger --> InstallSignal
    InstallSignal --> StartSession
    StartSession --> MainLoop
    MainLoop --> Cleanup
    
    InspectLibs --> Cleanup
```

**Key Functions:**

- **`cli()`** [friTap/friTap.py:212-456](): Main CLI entry point, parses arguments and orchestrates execution
- **`main()`** [friTap/friTap.py:458-463](): Wrapper that catches `FriTapExit` exceptions
- **`ArgParser`** [friTap/friTap.py:202-210](): Custom argument parser with formatted error messages

**Sources:** [friTap/friTap.py:212-456]()

---

## Session Management

Session management handles the lifecycle of a friTap session from startup to cleanup.

### Session Startup

```mermaid
sequenceDiagram
    participant Logger as SSL_Logger
    participant Device as Frida Device
    participant Process as Target Process
    participant Script as Frida Script
    participant Agent as Frida Agent
    
    Logger->>Device: Select device<br/>(local/USB/remote)
    
    alt Spawn mode
        Logger->>Device: device.spawn(app)
        Device-->>Logger: pid
        Logger->>Device: device.attach(pid)
    else Attach mode
        Logger->>Device: device.attach(app)
    end
    Device-->>Logger: process
    
    Logger->>Logger: Load agent script from file<br/>(_ssl_log.js)
    Logger->>Logger: Replace placeholders<br/>(offsets, patterns, flags)
    
    Logger->>Process: process.create_script(script_code)
    Process-->>Logger: script
    
    Logger->>Script: script.on("message", on_fritap_message)
    Logger->>Script: script.load()
    
    Script->>Agent: Inject and execute agent
    
    Agent->>Script: send("offset_hooking")
    Script->>Logger: Message received
    Logger->>Script: script.post({type, payload})
    
    Agent->>Script: send("pattern_hooking")
    Script->>Logger: Message received
    Logger->>Script: script.post({type, payload})
    
    Agent->>Script: send("experimental")
    Agent->>Script: send("defaultFD")
    Agent->>Script: send("socket_tracing")
    Agent->>Script: send("anti")
    Note over Agent: Agent initialization complete
    
    alt Spawn mode
        Logger->>Device: device.resume(pid)
    end
```

**Key Methods:**

- **`start_fritap_session()`** [friTap/ssl_logger.py:635+](): Main session startup logic
- **`instrument()`**: Loads and injects the Frida script
- **`on_detach()`** [friTap/ssl_logger.py:217-226](): Cleanup when process detaches

**Sources:** [friTap/ssl_logger.py:635-800](), [friTap/friTap.py:368-372]()

### Signal Handling and Cleanup

The host installs signal handlers for graceful shutdown:

```mermaid
graph LR
    Signal["SIGINT/SIGTERM<br/>(Ctrl+C)"]
    Handler["Signal Handler"]
    StopRunning["Set running=False"]
    Detach["Process.detach()"]
    CleanupPCAP["PCAP cleanup"]
    CleanupFiles["Close file handles"]
    CleanupLsass["Stop LSASS hook<br/>(Windows)"]
    Exit["Exit process"]
    
    Signal --> Handler
    Handler --> StopRunning
    StopRunning --> Detach
    Detach --> CleanupPCAP
    CleanupPCAP --> CleanupFiles
    CleanupFiles --> CleanupLsass
    CleanupLsass --> Exit
```

**Sources:** [friTap/ssl_logger.py:800-850](), [friTap/friTap.py:378-384]()

---

## Frida Connection Handling

The host supports multiple Frida device types and connection modes.

### Device Selection

```mermaid
graph TB
    Start["Device Selection"]
    
    CheckMobile{mobile<br/>parameter?}
    CheckHost{host<br/>parameter?}
    
    GetUSB["frida.get_usb_device()"]
    GetRemote["frida.get_device_manager()<br/>.add_remote_device(host)"]
    GetLocal["frida.get_local_device()"]
    
    Device["Device object"]
    
    Start --> CheckMobile
    CheckMobile -->|Yes| GetUSB
    CheckMobile -->|No| CheckHost
    
    CheckHost -->|Yes| GetRemote
    CheckHost -->|No| GetLocal
    
    GetUSB --> Device
    GetRemote --> Device
    GetLocal --> Device
```

### Attach vs Spawn

| Mode | Use Case | Method |
|------|----------|--------|
| **Attach** | Connect to running process | `device.attach(pid or name)` |
| **Spawn** | Launch new process under instrumentation | `device.spawn(app)` then `device.attach(pid)` |

**Spawn with Environment:** When spawning desktop applications, environment variables can be provided via JSON file [friTap/ssl_logger.py:835-850]().

**Sources:** [friTap/ssl_logger.py:700-750]()

### Script Loading and Injection

The Frida script loading process involves several steps:

1. **Script Selection:** Choose between `_ssl_log.js` (Frida 17+) or `_ssl_log_legacy.js` (Frida <17) [friTap/ssl_logger.py:176-179]()
2. **Read Script File:** Load the compiled JavaScript from package resources
3. **Placeholder Replacement:** Replace template strings with runtime values:
   - `"{OFFSETS}"` → JSON offsets data
   - `"{PATTERNS}"` → JSON pattern data
4. **Script Creation:** `process.create_script(script_string, runtime="qjs" or "v8")`
5. **Debug Port (optional):** Enable Chrome Inspector for debugging
6. **Message Handler:** `script.on("message", on_fritap_message)`
7. **Load Script:** `script.load()` - injects and executes

**Sources:** [friTap/ssl_logger.py:680-730]()

---

## Output Processors

The host implements three primary output formats: PCAP, Keylog, and JSON.

### PCAP Writer

The `PCAP` class handles writing decrypted TLS payloads as pseudo-TCP packets.

```mermaid
graph TB
    subgraph "PCAP Writer Architecture"
        PCAPClass["pcap.py::PCAP"]
        InitPCAP["__init__<br/>(open file, write header)"]
        LogPayload["log_plaintext_payload<br/>(write packets)"]
        Sessions["ssl_sessions dict<br/>(track SEQ/ACK)"]
        
        FullCapture["Full Capture Mode<br/>(tcpdump integration)"]
        FilterCapture["create_application_traffic_pcap<br/>(BPF filtering)"]
    end
    
    PCAPClass --> InitPCAP
    InitPCAP --> Sessions
    PCAPClass --> LogPayload
    LogPayload --> Sessions
    
    PCAPClass --> FullCapture
    FullCapture --> FilterCapture
```

**Key Features:**

- **Plaintext Mode:** Writes decrypted payloads as pseudo-TCP packets with synthetic IP headers [friTap/pcap.py:146-267]()
- **Session Tracking:** Maintains TCP sequence/acknowledgment numbers per connection [friTap/pcap.py:168-176]()
- **IPv4/IPv6 Support:** Handles both address families
- **Full Capture Mode:** Integrates with tcpdump on Android, then filters by traced sockets

**PCAP Header Format:**

| Field | Size | Value |
|-------|------|-------|
| Magic Number | 4 bytes | 0xa1b2c3d4 |
| Version Major | 2 bytes | 2 |
| Version Minor | 2 bytes | 4 |
| Timezone | 4 bytes | time.timezone |
| Timestamp Accuracy | 4 bytes | 0 |
| Snaplen | 4 bytes | 65535 |
| Link Type | 4 bytes | 101 (LINKTYPE_RAW) |

**Sources:** [friTap/pcap.py:1-313]()

### Keylog Writer

The keylog writer outputs TLS key material in NSS Key Log format, compatible with Wireshark.

**Format Examples:**
```
CLIENT_RANDOM <client_random_hex> <master_key_hex>
CLIENT_HANDSHAKE_TRAFFIC_SECRET <client_random_hex> <secret_hex>
SERVER_HANDSHAKE_TRAFFIC_SECRET <client_random_hex> <secret_hex>
```

**Implementation:**

- Opens file in append mode [friTap/ssl_logger.py:199-200]()
- Writes keys immediately upon receipt [friTap/ssl_logger.py:530-534]()
- Deduplicates keys using `keydump_Set` [friTap/ssl_logger.py:115]()
- Flushes after each write for real-time usage

**Sources:** [friTap/ssl_logger.py:199-200](), [friTap/ssl_logger.py:445-458](), [friTap/ssl_logger.py:530-534]()

### JSON Writer

The JSON writer captures session metadata and statistics.

**Session Data Structure:**

```python
{
    "friTap_version": "1.4.1.5",
    "session_info": {
        "start_time": "ISO-8601 timestamp",
        "target_app": "app identifier",
        "mobile": bool,
        "spawn": bool,
        "verbose": bool,
        "live": bool,
        "debug": bool
    },
    "ssl_sessions": [],
    "connections": [
        {
            "timestamp": "ISO-8601",
            "function": "SSL_read/SSL_write",
            "ssl_session_id": int,
            "src_addr": "IP",
            "src_port": int,
            "dst_addr": "IP",
            "dst_port": int,
            "ss_family": "AF_INET/AF_INET6",
            "data_length": int
        }
    ],
    "key_extractions": [
        {
            "timestamp": "ISO-8601",
            "type": "key_extraction",
            "key_data": "NSS Key Log line"
        }
    ],
    "errors": [],
    "statistics": {
        "total_sessions": int,
        "total_connections": int,
        "total_bytes_captured": int,
        "libraries_detected": []
    }
}
```

**Sources:** [friTap/ssl_logger.py:119-141](), [friTap/ssl_logger.py:451-458](), [friTap/ssl_logger.py:503-518]()

---

## Message Handling

The host receives messages from the Frida agent and routes them to appropriate handlers.

### Message Flow

```mermaid
sequenceDiagram
    participant Agent as Frida Agent
    participant Script as Frida Script
    participant Callback as on_fritap_message()
    participant Router as Message Router
    participant PCAP as PCAP Writer
    participant Keylog as Keylog Writer
    participant JSON as JSON Writer
    participant Console as Console Output
    
    Agent->>Script: send(message, data)
    Script->>Callback: on_fritap_message(message, data)
    
    Callback->>Callback: Extract payload
    Callback->>Router: Route by contentType
    
    alt contentType == "datalog"
        Router->>PCAP: log_plaintext_payload(...)
        Router->>JSON: Log connection entry
        Router->>Console: Print if verbose
    else contentType == "keylog"
        Router->>Keylog: Write key line
        Router->>JSON: Log key extraction
        Router->>Console: Print if verbose
    else contentType == "console"
        Router->>Console: Print info message
    else contentType == "console_dev"
        Router->>Console: Print debug message (if debug)
    end
```

### Message Types

| Content Type | Purpose | Handler |
|--------------|---------|---------|
| `datalog` | Decrypted TLS payload | PCAP writer, console output |
| `keylog` | TLS key material | Keylog writer |
| `console` | Informational messages | Console output |
| `console_dev` | Debug messages | Console output (debug mode only) |

**Message Payload Structure (datalog):**

```python
{
    "contentType": "datalog",
    "function": "SSL_read" or "SSL_write",
    "ssl_session_id": int,
    "ss_family": "AF_INET" or "AF_INET6",
    "src_addr": int (IPv4) or hex_string (IPv6),
    "src_port": int,
    "dst_addr": int (IPv4) or hex_string (IPv6),
    "dst_port": int
}
# data parameter contains the actual decrypted bytes
```

**Sources:** [friTap/ssl_logger.py:381-560]()

### Error Handling

```mermaid
graph TB
    Message["Received Message"]
    CheckType{message.type}
    
    SendType["type == 'send'"]
    ErrorType["type == 'error'"]
    
    ProcessPayload["Process payload<br/>by contentType"]
    HandleError["handle_frida_script_error()"]
    
    LogError["Log to console<br/>Log to JSON (if enabled)"]
    ShowStack["Display stacktrace<br/>(if debug mode)"]
    Terminate["os.kill(SIGTERM)"]
    
    Message --> CheckType
    CheckType -->|send| SendType
    CheckType -->|error| ErrorType
    
    SendType --> ProcessPayload
    ErrorType --> HandleError
    HandleError --> LogError
    LogError --> ShowStack
    ShowStack --> Terminate
```

**Sources:** [friTap/ssl_logger.py:327-369]()

---

## Platform-Specific Features

### Windows LSASS Hooking

On Windows, TLS keys are often stored in the LSASS (Local Security Authority Subsystem Service) process. friTap implements a dedicated `LsassHookManager` to hook LSASS in a background thread.

```mermaid
graph TB
    subgraph "LsassHookManager"
        Init["__init__"]
        Start["start_lsass_hook()"]
        Worker["lsass_hook_worker()<br/>(background thread)"]
        Stop["stop_lsass_hook()"]
        
        LsassLogger["SSL_Logger instance<br/>(for LSASS PID)"]
        LsassThread["Background Thread<br/>(daemon=True)"]
    end
    
    MainProcess["Main friTap Process<br/>(target application)"]
    LsassProcess["LSASS.EXE<br/>(system process)"]
    
    AtExit["atexit.register<br/>(cleanup_lsass_hook)"]
    
    Init --> Start
    Start --> Worker
    Worker --> LsassLogger
    LsassLogger --> LsassProcess
    Worker --> LsassThread
    
    MainProcess -.->|runs in parallel| LsassProcess
    
    Stop --> LsassLogger
    Stop --> LsassThread
    
    AtExit -.->|on exit| Stop
```

**Key Functions:**

- **`hook_lsass()`** [friTap/friTap.py:161-180](): Entry point, delegates to manager
- **`LsassHookManager.start_lsass_hook()`** [friTap/friTap.py:46-120](): Spawns background thread
- **`get_pid_of_lsass()`**: Finds LSASS PID by process name
- **`cleanup_lsass_hook()`** [friTap/friTap.py:182-184](): Registered with `atexit`

**Lifecycle:**

1. Main CLI detects Windows platform [friTap/friTap.py:315-325]()
2. If `--no-lsass` not set, start LSASS hook before main session
3. LSASS hook runs in daemon thread (terminates with main process)
4. On exit, `atexit` handler stops LSASS hook gracefully

**Sources:** [friTap/friTap.py:31-189](), [friTap/friTap.py:315-325]()

### Android Manager

For Android targets, friTap can use `AndroidFridaManager` for advanced features:

- **TCPDump Integration:** Deploy platform-specific tcpdump binary for full capture
- **ADB Communication:** Push/pull files, execute root commands
- **Multi-Process Support:** Spawn gating for apps with multiple processes

**Sources:** [friTap/ssl_logger.py:835-900]()

---

## Logging System

The host uses Python's `logging` module with custom formatters for colored output.

```mermaid
graph LR
    subgraph "Logger Hierarchy"
        RootLogger["logging.getLogger('friTap')"]
        SpecialLogger["logging.getLogger('friTap.no_prefix')"]
        LsassLogger["logging.getLogger('friTap.lsass')"]
    end
    
    subgraph "Handlers"
        ConsoleHandler["StreamHandler<br/>(stdout)"]
    end
    
    subgraph "Formatters"
        CustomFormatter["CustomFormatter<br/>(colored output)"]
        PlainFormatter["Plain Formatter<br/>(no prefix)"]
    end
    
    RootLogger --> ConsoleHandler
    SpecialLogger --> ConsoleHandler
    LsassLogger --> ConsoleHandler
    
    ConsoleHandler --> CustomFormatter
    SpecialLogger --> PlainFormatter
```

**Log Levels:**

- `INFO`: Normal operational messages
- `DEBUG`: Detailed diagnostic information (requires `-d` or `-do` flag)
- `WARNING`: Non-critical issues
- `ERROR`: Error conditions
- `CRITICAL`: Fatal errors

**Color Support:** The `CustomFormatter` class [friTap/fritap_utility.py] detects terminal color support and applies ANSI colors appropriately.

**Sources:** [friTap/ssl_logger.py:49-62](), [friTap/ssl_logger.py:158-173](), [friTap/friTap.py:290-311]()

---

# Page: Frida Agent Architecture

# Frida Agent Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/ios/ios_agent.ts](agent/ios/ios_agent.ts)
- [agent/linux/linux_agent.ts](agent/linux/linux_agent.ts)
- [agent/macos/macos_agent.ts](agent/macos/macos_agent.ts)
- [agent/ssl_log.ts](agent/ssl_log.ts)
- [agent/util/process_infos.ts](agent/util/process_infos.ts)
- [agent/windows/windows_agent.ts](agent/windows/windows_agent.ts)
- [agent/wine/wine_agent.ts](agent/wine/wine_agent.ts)
- [package-lock.json](package-lock.json)

</details>



The Frida Agent is the JavaScript/TypeScript code that executes inside the target process, performing the actual SSL/TLS interception. This document describes the agent's internal architecture, including its entry point, platform detection system, module library mapping mechanism, and dual-phase hooking strategy.

For information about the Python host process that manages the agent and processes its output, see [Python Host Architecture](#3.1). For details about the specific hooking strategies used (symbol-based, pattern-based, offset-based), see [Hooking Strategies](#3.4).

---

## Agent Entry Point and Initialization

The agent's execution begins in [agent/ssl_log.ts](), which serves as the main entry point for all instrumentation. This file orchestrates the entire agent lifecycle through a two-stage initialization process:

**Stage 1: Configuration Loading** - The agent receives configuration data from the Python host via Frida's message passing mechanism. Four configuration categories are synchronized:

| Configuration Type | Global Variable | Purpose |
|-------------------|----------------|---------|
| Offset Configuration | `offsets` | Manual address resolution for offset-based hooking |
| Pattern Configuration | `patterns` | Byte patterns for pattern-based hooking |
| Boolean Flags | `experimental`, `anti_root`, `enable_socket_tracing`, `enable_default_fd`, `install_lsass_hook` | Runtime feature toggles |

The synchronization mechanism uses `send()` and `recv()` pairs to implement bidirectional communication:

```typescript
send("offset_hooking")
const enable_offset_based_hooking_state = recv('offset_hooking', value => {
    if (value.payload !== null && value.payload !== undefined) {
        offsets = value.payload;
    }
});
enable_offset_based_hooking_state.wait();
```

[agent/ssl_log.ts:134-140]()

**Stage 2: Platform-Specific Agent Loading** - After configuration is loaded, the `load_os_specific_agent()` function detects the target platform and loads the appropriate platform-specific agent.

### Configuration Interface

The agent defines several TypeScript interfaces to structure configuration data:

```mermaid
classDiagram
    class IOffsets {
        +openssl?: OpenSSLOffsets
        +wolfssl?: WolfSSLOffsets
        +nss?: NSSOffsets
        +mbedtls?: MbedTLSOffsets
        +gnutls?: GnuTLSOffsets
        +sspi?: SSPIOffsets
        +s2n?: S2NOffsets
        +rustls?: RustlsOffsets
        +gotls?: GoTLSOffsets
        +sockets?: SocketOffsets
    }
    
    class IAddress {
        +address: string
        +absolute: boolean
    }
    
    IOffsets --> IAddress : contains
```

Sources: [agent/ssl_log.ts:16-114]()

---

## Platform Detection System

Platform detection is critical for loading the correct hooking agent. The detection logic is implemented in [agent/util/process_infos.ts]() and uses a hierarchical detection strategy.

### Detection Flow

```mermaid
graph TB
    Entry["load_os_specific_agent()"]
    
    GetPlatformInfo["getDetailedPlatformInfo()"]
    
    CheckWindows{"isWindows()?"}
    CheckAndroid{"isAndroid()?"}
    CheckWine{"isWine()?"}
    CheckLinux{"isLinux()?"}
    CheckiOS{"isiOS()?"}
    CheckMacOS{"isMacOS()?"}
    
    LoadWindows["load_windows_hooking_agent()\nload_windows_lsass_agent()"]
    LoadAndroid["load_android_hooking_agent()"]
    LoadWine["load_wine_hooking_agent()"]
    LoadLinux["load_linux_hooking_agent()"]
    LoadiOS["load_ios_hooking_agent()"]
    LoadMacOS["load_macos_hooking_agent()"]
    
    UnsupportedPlatform["Log error:\nUnsupported platform"]
    
    Entry --> GetPlatformInfo
    GetPlatformInfo --> CheckWindows
    
    CheckWindows -->|Yes| LoadWindows
    CheckWindows -->|No| CheckAndroid
    
    CheckAndroid -->|Yes| LoadAndroid
    CheckAndroid -->|No| CheckWine
    
    CheckWine -->|Yes| LoadWine
    CheckWine -->|No| CheckLinux
    
    CheckLinux -->|Yes| LoadLinux
    CheckLinux -->|No| CheckiOS
    
    CheckiOS -->|Yes| LoadiOS
    CheckiOS -->|No| CheckMacOS
    
    CheckMacOS -->|Yes| LoadMacOS
    CheckMacOS -->|No| UnsupportedPlatform
```

Sources: [agent/ssl_log.ts:206-274]()

### Platform Detection Functions

Each platform has a dedicated detection function that uses platform-specific indicators:

| Platform | Detection Function | Primary Indicators |
|----------|-------------------|-------------------|
| Windows | `isWindows()` | `Process.platform == "windows"` |
| Android | `isAndroid()` | `Java.available && Process.platform == "linux" && Java.androidVersion` |
| Linux | `isLinux()` | `Process.platform == "linux" && !Java.available` |
| Wine | `isWine()` | Module names matching "wine64", "wine-preloader", "ntdll.dll.so" |
| iOS | `isiOS()` | `Process.platform == "darwin" && ObjC.classes.UIApplication !== undefined` |
| macOS | `isMacOS()` | `Process.platform == "darwin" && ObjC.classes.NSApplication !== undefined` |

**Android Detection:** The Android check is particularly robust, using three conditions to distinguish Android from standard Linux:

```typescript
export function isAndroid(): boolean{
    if(typeof Java !== "undefined" && Java.available && Process.platform == "linux"){
        try{
            Java.androidVersion // this will raise an error when we are not under Android
            return true
        }catch(error){
            return false
        }
    }else{
        return false
    }
}
```

[agent/util/process_infos.ts:10-21]()

**iOS vs macOS Detection:** Distinguishing iOS from macOS on Darwin platforms requires framework-based detection, as both run on arm64 architecture (Apple Silicon Macs):

- **iOS**: Presence of UIKit (`UIApplication` class)
- **macOS**: Presence of AppKit (`NSApplication` class)

Sources: [agent/util/process_infos.ts:10-167](), [agent/ssl_log.ts:206-272]()

---

## Agent Loader Mechanism

The `load_os_specific_agent()` function implements conditional agent loading based on platform detection and feature flags:

```mermaid
graph TB
    LoadOSAgent["load_os_specific_agent()"]
    
    subgraph "Windows Loading"
        WinCheck["isWindows()"]
        CheckLSASS{"install_lsass_hook?"}
        LoadLSASS["load_windows_lsass_agent()"]
        SkipLSASS["Log: Skipping LSASS"]
        LoadWinAgent["load_windows_hooking_agent()"]
    end
    
    subgraph "Android Loading"
        AndroidCheck["isAndroid()"]
        CheckAntiRoot{"anti_root?"}
        AntiRootExec["anti_root_execute()"]
        CheckSocket1{"enable_socket_tracing?"}
        SocketTrace1["socket_trace_execute()"]
        LoadAndroidAgent["load_android_hooking_agent()"]
    end
    
    subgraph "Wine Loading (Experimental)"
        WineCheck["isWine()"]
        CheckExp{"experimental?"}
        LoadWineAgent["load_wine_hooking_agent()"]
        FallbackLinux["Fallback to\nload_linux_hooking_agent()"]
    end
    
    subgraph "Linux Loading"
        LinuxCheck["isLinux()"]
        CheckSocket2{"enable_socket_tracing?"}
        SocketTrace2["socket_trace_execute()"]
        LoadLinuxAgent["load_linux_hooking_agent()"]
    end
    
    LoadOSAgent --> WinCheck
    WinCheck -->|true| CheckLSASS
    CheckLSASS -->|true| LoadLSASS
    CheckLSASS -->|false| SkipLSASS
    LoadLSASS --> LoadWinAgent
    SkipLSASS --> LoadWinAgent
    
    LoadOSAgent --> AndroidCheck
    AndroidCheck -->|true| CheckAntiRoot
    CheckAntiRoot -->|true| AntiRootExec
    CheckAntiRoot -->|false| CheckSocket1
    AntiRootExec --> CheckSocket1
    CheckSocket1 -->|true| SocketTrace1
    CheckSocket1 -->|false| LoadAndroidAgent
    SocketTrace1 --> LoadAndroidAgent
    
    LoadOSAgent --> WineCheck
    WineCheck -->|true| CheckExp
    CheckExp -->|true| LoadWineAgent
    CheckExp -->|false| FallbackLinux
    
    LoadOSAgent --> LinuxCheck
    LinuxCheck -->|true| CheckSocket2
    CheckSocket2 -->|true| SocketTrace2
    CheckSocket2 -->|false| LoadLinuxAgent
    SocketTrace2 --> LoadLinuxAgent
```

### Windows LSASS Hooking

Windows has a unique dual-hooking requirement due to Schannel's architecture, where cryptographic keys are isolated in the LSASS (Local Security Authority Subsystem Service) process. The agent checks the `install_lsass_hook` flag:

- **If `true`**: Loads both `load_windows_lsass_agent()` and `load_windows_hooking_agent()`
- **If `false`**: Only loads `load_windows_hooking_agent()` (can be disabled via `--no-lsass` CLI flag)

Sources: [agent/ssl_log.ts:211-218](), [agent/windows/windows_agent.ts:96-106]()

---

## Module Library Mapping

The module library mapping system is the core routing mechanism that matches SSL/TLS libraries to their corresponding hooking functions. Each platform-specific agent populates a `module_library_mapping` dictionary with regex patterns and hooking functions.

### Module Library Mapping Structure

```mermaid
graph LR
    subgraph "module_library_mapping Data Structure"
        MappingKey["Platform Name<br/>(string key)"]
        MappingArray["Array of Tuples"]
        
        Tuple1["[regex, function, path?]"]
        Tuple2["[regex, function, path?]"]
        Tuple3["[regex, function, path?]"]
        
        Regex["RegExp Pattern<br/>e.g., /.*libssl\.so/"]
        Function["ModuleHookingType<br/>e.g., boring_execute"]
        OptionalPath["Optional Path Filter<br/>e.g., 'python'"]
    end
    
    MappingKey --> MappingArray
    MappingArray --> Tuple1
    MappingArray --> Tuple2
    MappingArray --> Tuple3
    
    Tuple1 --> Regex
    Tuple1 --> Function
    Tuple1 --> OptionalPath
```

### Linux Module Library Mapping Example

The Linux agent defines its module library mapping in `load_linux_hooking_agent()`:

```typescript
module_library_mapping[plattform_name] = [
    [/.*libssl_sb.so/, invokeHookingFunction(boring_execute)], 
    [/.*libssl\.so/, invokeHookingFunction(boring_execute)],
    [/.*libssl.*\.so/, invokeHookingFunction(ssl_python_execute), "python"], // Python-specific OpenSSL
    [/.*cronet.*\.so/, invokeHookingFunction(cronet_execute)], 
    [/.*libgnutls\.so/, invokeHookingFunction(gnutls_execute)], 
    [/.*libwolfssl\.so/, invokeHookingFunction(wolfssl_execute)], 
    [/.*libnspr[0-9]?\.so/, invokeHookingFunction(nss_execute)], 
    [/libmbedtls\.so.*/, invokeHookingFunction(mbedTLS_execute)], 
    [/.*libs2n.so/, invokeHookingFunction(s2ntls_execute)],
    [/.*rustls.*/, invokeHookingFunction(rustls_execute)],
]
```

[agent/linux/linux_agent.ts:86-100]()

Note the third tuple element (optional path filter) used for Python-specific OpenSSL detection on line 89, ensuring that only OpenSSL libraries in Python installation directories are hooked with Python-specific logic.

### Windows Module Library Mapping Example

Windows uses case-insensitive patterns and different file extensions:

```typescript
module_library_mapping[plattform_name] = [
    [/^(libssl|LIBSSL)-[0-9]+(_[0-9]+)?\.dll$/, invokeHookingFunction(boring_execute)], 
    [/^.*libssl.*\.dll$/, invokeHookingFunction(ssl_python_execute), "python"],
    [/^.*(wolfssl|WOLFSSL).*\.dll$/, invokeHookingFunction(wolfssl_execute)], 
    [/^.*(libgnutls|LIBGNUTLS)-[0-9]+\.dll$/, invokeHookingFunction(gnutls_execute)], 
    [/(sspicli|SSPICLI|SspiCli)\.dll$/, invokeHookingFunction(sspi_execute)], 
]
```

[agent/windows/windows_agent.ts:80-90]()

### ModuleHookingType

The `ModuleHookingType` is defined as a function type that takes a module name and a boolean flag:

```typescript
export type ModuleHookingType = (moduleName: string, isBaseHook: boolean) => void;
```

The `isBaseHook` parameter distinguishes between:
- **Static enumeration phase** (`true`): Hooking modules already loaded at agent startup
- **Dynamic loading phase** (`false`): Hooking modules loaded via dynamic loader interception

Sources: [agent/linux/linux_agent.ts:86-103](), [agent/windows/windows_agent.ts:80-93](), [agent/shared/shared_structures.ts]()

---

## Dual-Phase Hooking Strategy

The agent employs a two-phase hooking strategy to handle both pre-loaded and dynamically-loaded SSL/TLS libraries:

### Phase 1: Static Enumeration

```mermaid
sequenceDiagram
    participant Agent as "Agent Entry"
    participant Loader as "Platform Agent Loader"
    participant SSLLoader as "ssl_library_loader()"
    participant Enumerator as "Process.enumerateModules()"
    participant Matcher as "Regex Matcher"
    participant Hook as "Hooking Function"
    
    Agent->>Loader: load_platform_hooking_agent()
    Loader->>Loader: Populate module_library_mapping
    Loader->>SSLLoader: hook_Platform_SSL_Libs(..., is_base_hook=true)
    SSLLoader->>Enumerator: Get currently loaded modules
    Enumerator-->>SSLLoader: Module list
    
    loop For each module
        SSLLoader->>Matcher: Test module name against patterns
        alt Pattern matches
            Matcher-->>SSLLoader: Match found
            SSLLoader->>Hook: Execute hooking function(moduleName, true)
            Hook-->>SSLLoader: Hooks installed
        end
    end
```

The static enumeration phase is implemented by `ssl_library_loader()` in [agent/shared/shared_functions.ts](), which:

1. Calls `Process.enumerateModules()` to get all currently loaded modules
2. Iterates through the `module_library_mapping` for the current platform
3. Tests each module name against regex patterns
4. Executes matching hooking functions with `isBaseHook = true`

Example invocation from Linux agent:

```typescript
hook_Linux_SSL_Libs(module_library_mapping, true);
```

[agent/linux/linux_agent.ts:102]()

### Phase 2: Dynamic Loader Interception

```mermaid
sequenceDiagram
    participant App as "Target Application"
    participant DynLoader as "Dynamic Loader<br/>(dlopen/LoadLibrary)"
    participant Interceptor as "Frida Interceptor"
    participant Matcher as "Regex Matcher"
    participant Hook as "Hooking Function"
    
    App->>DynLoader: dlopen("libssl.so.3")
    DynLoader-->>Interceptor: onEnter(args)
    Interceptor->>Interceptor: Store moduleName = args[0]
    DynLoader->>DynLoader: Load library into memory
    DynLoader-->>Interceptor: onLeave(retval)
    
    loop For each pattern in module_library_mapping
        Interceptor->>Matcher: Test moduleName against regex
        alt Pattern matches
            Matcher-->>Interceptor: Match found
            Interceptor->>Hook: Execute hooking function(moduleName, false)
            Hook-->>Interceptor: Hooks installed on new library
        end
    end
    
    DynLoader-->>App: Return handle
```

### Platform-Specific Dynamic Loader Hooks

Each platform intercepts its respective dynamic loader:

| Platform | Dynamic Loader | Module | Function | Implementation |
|----------|----------------|--------|----------|----------------|
| Linux | `dlopen` | `libdl*.so` | `dlopen` | [linux/linux_agent.ts:20-78]() |
| Windows | `LoadLibraryExW` | `KERNELBASE.dll` | `LoadLibraryExW` | [windows/windows_agent.ts:20-73]() |
| Android | `android_dlopen_ext` | `linker64` / `linker` | `android_dlopen_ext` | [android/android_agent.ts]() |
| iOS/macOS | `dlopen` | `libSystem.B.dylib` | `dlopen` | [ios/ios_agent.ts:15-56]() |
| Wine | `LdrLoadDll` | `ntdll.dll.so` | `LdrLoadDll` | [wine/wine_agent.ts:46-126]() |

### Linux Dynamic Loader Hook Example

The Linux agent hooks `dlopen` to intercept library loading:

```typescript
Interceptor.attach(Process.getModuleByName(libdl).getExportByName(dlopen), {
    onEnter: function (args) {
        this.moduleName = args[0].readCString()
    },
    onLeave: function (retval: any) {
        if (this.moduleName != undefined) {
            for (let map of module_library_mapping[plattform_name]) {
                let regex = map[0]
                let func = map[1]
                let optionalPath = map[2];
                
                if (regex.test(this.moduleName)) {
                    if (optionalPath) {
                        const mod = Process.getModuleByName(this.moduleName);
                        if (!mod.path.toLowerCase().includes(optionalPath.toLowerCase())) {
                            continue;
                        }
                    }
                    
                    log(`${this.moduleName} was loaded & will be hooked on Linux!`)
                    func(this.moduleName, is_base_hook)
                }
            }
        }
    }
})
```

[agent/linux/linux_agent.ts:30-70]()

The `onEnter` callback captures the module name from the first argument, and `onLeave` matches it against patterns after the library is successfully loaded.

### Optional Path Filtering

The optional third element in mapping tuples enables path-based filtering. For example, Python-specific OpenSSL detection:

```typescript
[/.*libssl.*\.so/, invokeHookingFunction(ssl_python_execute), "python"]
```

This pattern only triggers if:
1. The module name matches the regex
2. The module's full path contains "python" (case-insensitive)

This prevents false positives when multiple OpenSSL versions are loaded.

[agent/linux/linux_agent.ts:39-53]()

Sources: [agent/linux/linux_agent.ts:20-82](), [agent/windows/windows_agent.ts:20-73](), [agent/ios/ios_agent.ts:15-56](), [agent/macos/macos_agent.ts:15-71](), [agent/wine/wine_agent.ts:46-182]()

---

## Platform-Specific Agent Overview

Each platform agent implements three key functions:

1. **Module library mapping population**: Defines regex patterns for SSL/TLS libraries
2. **Static SSL library hooking**: Scans already-loaded modules
3. **Dynamic loader hooking**: Intercepts future library loads

### Platform Agent Function Mapping

```mermaid
graph TB
    subgraph "Linux Agent"
        LA_Entry["load_linux_hooking_agent()"]
        LA_Mapping["Populate module_library_mapping<br/>14 library patterns"]
        LA_Static["hook_Linux_SSL_Libs()"]
        LA_Dynamic["hook_Linux_Dynamic_Loader()"]
        
        LA_Entry --> LA_Mapping
        LA_Mapping --> LA_Static
        LA_Mapping --> LA_Dynamic
    end
    
    subgraph "Windows Agent"
        WA_Entry["load_windows_hooking_agent()"]
        WA_Mapping["Populate module_library_mapping<br/>9 library patterns"]
        WA_Static["hook_Windows_SSL_Libs()"]
        WA_Dynamic["hook_Windows_Dynamic_Loader()"]
        
        WA_Entry --> WA_Mapping
        WA_Mapping --> WA_Static
        WA_Mapping --> WA_Dynamic
    end
    
    subgraph "Android Agent"
        AA_Entry["load_android_hooking_agent()"]
        AA_Java["Java Layer Hooks"]
        AA_Native["Native Layer Hooks"]
        AA_Dynamic["android_dlopen_ext Hook"]
        
        AA_Entry --> AA_Java
        AA_Entry --> AA_Native
        AA_Entry --> AA_Dynamic
    end
    
    subgraph "iOS Agent"
        IA_Entry["load_ios_hooking_agent()"]
        IA_Mapping["Populate module_library_mapping<br/>3 library patterns"]
        IA_Static["hook_iOS_SSL_Libs()"]
        IA_Dynamic["hook_iOS_Dynamic_Loader()"]
        
        IA_Entry --> IA_Mapping
        IA_Mapping --> IA_Static
        IA_Mapping --> IA_Dynamic
    end
    
    subgraph "macOS Agent"
        MA_Entry["load_macos_hooking_agent()"]
        MA_Mapping["Populate module_library_mapping<br/>4 library patterns"]
        MA_Static["hook_macOS_SSL_Libs()"]
        MA_Dynamic["hook_macOS_Dynamic_Loader()"]
        
        MA_Entry --> MA_Mapping
        MA_Mapping --> MA_Static
        MA_Mapping --> MA_Dynamic
    end
    
    subgraph "Wine Agent"
        WinA_Entry["load_wine_hooking_agent()"]
        WinA_Linux["load_linux_hooking_agent()"]
        WinA_Mapping["Populate Wine DLL patterns"]
        WinA_Existing["hook_Wine_Existing_DLLs()"]
        WinA_Dynamic["hook_Wine_LdrLoadDll()"]
        
        WinA_Entry --> WinA_Linux
        WinA_Entry --> WinA_Mapping
        WinA_Mapping --> WinA_Existing
        WinA_Mapping --> WinA_Dynamic
    end
```

### Socket Library Constants

Each platform agent exports a `socket_library` constant that identifies the socket API library for that platform:

| Platform | Socket Library | Purpose |
|----------|---------------|---------|
| Linux | `"libc"` | POSIX socket functions (`getpeername`, `getsockname`) |
| Windows | `"WS2_32.dll"` | Winsock API |
| Android | `"libc.so"` | Android libc socket functions |
| iOS/macOS | `"libSystem.B.dylib"` | Darwin system library |
| Wine | `"libc"` | Wine uses Linux sockets, not WS2_32 |

These constants are used by socket hooking code to locate socket metadata functions for correlating TLS sessions with network connections.

Sources: [agent/linux/linux_agent.ts:18](), [agent/windows/windows_agent.ts:18](), [agent/android/android_agent.ts](), [agent/ios/ios_agent.ts:12](), [agent/macos/macos_agent.ts:12](), [agent/wine/wine_agent.ts:18]()

---

## Global State and Init Addresses

The agent maintains global state for coordinating hooking across modules:

```typescript
(globalThis as any).init_addresses = {};
(globalThis as any).global_counter = 0;
```

[agent/ssl_log.ts:12-14]()

- **`init_addresses`**: Stores addresses of hooked functions that aren't loaded via the dynamic loader (e.g., manually resolved offsets)
- **`global_counter`**: Global counter for generating unique identifiers for hook instances

These globals enable coordination between the main agent code and library-specific hooking implementations.

---

## Configuration Export Functions

The agent provides utility functions for accessing configuration state:

```typescript
export function getOffsets(){
    return offsets;
}

export function isPatternReplaced(): boolean {
    if(patterns === null){
        return false;
    }
    return patterns.length > 10; // Check if patterns have been replaced from placeholder
}
```

[agent/ssl_log.ts:192-203]()

- **`getOffsets()`**: Returns the current offsets configuration for use by library-specific hookers
- **`isPatternReplaced()`**: Checks if pattern configuration has been provided (placeholder string is short, real patterns are longer)

These functions are called by library-specific hooking code to access configuration data.

Sources: [agent/ssl_log.ts:1-286]()

---

## Summary: Agent Execution Flow

```mermaid
graph TB
    Start["Agent Injected into Target Process"]
    
    subgraph "Configuration Phase"
        SendOffset["send('offset_hooking')"]
        RecvOffset["recv('offset_hooking')"]
        SendPattern["send('pattern_hooking')"]
        RecvPattern["recv('pattern_hooking')"]
        SendFlags["send(...) for flags"]
        RecvFlags["recv(...) for flags"]
    end
    
    subgraph "Detection Phase"
        PlatformInfo["getDetailedPlatformInfo()"]
        DetectPlatform["isWindows()/isAndroid()/isLinux()/<br/>isiOS()/isMacOS()/isWine()"]
    end
    
    subgraph "Loading Phase"
        LoadAgent["load_os_specific_agent()"]
        PlatformAgent["load_platform_hooking_agent()"]
        PopulateMapping["Populate module_library_mapping"]
    end
    
    subgraph "Hooking Phase 1: Static"
        StaticHook["hook_Platform_SSL_Libs()"]
        EnumModules["Process.enumerateModules()"]
        MatchStatic["Match against patterns"]
        ExecuteStatic["Execute hooks (isBaseHook=true)"]
    end
    
    subgraph "Hooking Phase 2: Dynamic"
        DynamicHook["hook_Platform_Dynamic_Loader()"]
        InterceptLoader["Interceptor.attach(dlopen/LoadLibrary/...)"]
        WaitForLoad["Wait for library load"]
        MatchDynamic["Match against patterns"]
        ExecuteDynamic["Execute hooks (isBaseHook=false)"]
    end
    
    Running["Agent Running: Intercepting SSL/TLS Calls"]
    
    Start --> SendOffset
    SendOffset --> RecvOffset
    RecvOffset --> SendPattern
    SendPattern --> RecvPattern
    RecvPattern --> SendFlags
    SendFlags --> RecvFlags
    
    RecvFlags --> PlatformInfo
    PlatformInfo --> DetectPlatform
    
    DetectPlatform --> LoadAgent
    LoadAgent --> PlatformAgent
    PlatformAgent --> PopulateMapping
    
    PopulateMapping --> StaticHook
    StaticHook --> EnumModules
    EnumModules --> MatchStatic
    MatchStatic --> ExecuteStatic
    
    PopulateMapping --> DynamicHook
    DynamicHook --> InterceptLoader
    InterceptLoader --> WaitForLoad
    WaitForLoad --> MatchDynamic
    MatchDynamic --> ExecuteDynamic
    
    ExecuteStatic --> Running
    ExecuteDynamic --> Running
```

Sources: [agent/ssl_log.ts:1-286](), [agent/linux/linux_agent.ts:1-104](), [agent/windows/windows_agent.ts:1-106](), [agent/ios/ios_agent.ts:1-73](), [agent/macos/macos_agent.ts:1-90]()

---

# Page: Data Flow and Communication

# Data Flow and Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [friTap/_ssl_log.js](friTap/_ssl_log.js)
- [friTap/about.py](friTap/about.py)
- [friTap/android.py](friTap/android.py)
- [friTap/friTap.py](friTap/friTap.py)
- [friTap/fritap_utility.py](friTap/fritap_utility.py)
- [friTap/pcap.py](friTap/pcap.py)
- [friTap/ssl_logger.py](friTap/ssl_logger.py)
- [package.json](package.json)

</details>



## Purpose and Scope

This document describes how data flows through friTap from the moment SSL/TLS functions are intercepted in the target process to the final output in various file formats. It covers the message passing mechanism between the Frida agent and Python host, the message handler routing logic, and how captured data is processed and written to PCAP, keylog, and JSON files.

For details on the hooking strategies used to intercept SSL/TLS functions, see [Hooking Strategies](#3.4). For platform-specific implementations, see [Platform Support](#4). For output file format specifications, see [Output Formats](#9).

## Overview

friTap operates across two processes:
1. **Target Process**: Runs the Frida JavaScript agent that hooks SSL/TLS functions
2. **Host Process**: Runs the Python `SSL_Logger` that processes messages and writes outputs

Data flows unidirectionally from the target process to the host process using Frida's message passing API. The agent intercepts plaintext data and cryptographic keys, packages them into structured messages, and sends them to the host. The host's `on_fritap_message` handler routes these messages to appropriate output processors.

**Sources:** [friTap/ssl_logger.py:46-154](), [README.md:11-29]()

## End-to-End Data Flow

```mermaid
graph TD
    subgraph "Target Process - Frida Agent"
        A["SSL_read/SSL_write<br/>Interceptor.attach"]
        B["getpeername/getsockname<br/>Socket Info Extraction"]
        C["Message Payload Construction<br/>{contentType, function, data}"]
        D["send() API<br/>Frida Message Passing"]
    end
    
    subgraph "Host Process - Python"
        E["on_fritap_message()<br/>Message Router"]
        F["payload['contentType']<br/>Message Type Dispatch"]
        
        G["Console Handler<br/>logger.info()"]
        H["PCAP Writer<br/>log_plaintext_payload()"]
        I["Keylog Writer<br/>keylog_file.write()"]
        J["JSON Writer<br/>session_data.append()"]
        K["print_fritap_message()<br/>Debug Output"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    
    F -->|"contentType: console"| G
    F -->|"contentType: datalog"| H
    F -->|"contentType: keylog"| I
    F -->|"All messages"| J
    F -->|"debug mode"| K
    
    style E fill:#f9f9f9,stroke:#333,stroke-width:2px
    style F fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [friTap/ssl_logger.py:381-560](), [friTap/pcap.py:254-374]()

## Data Capture in the Agent

### SSL Function Interception

The Frida agent uses `Interceptor.attach()` to hook SSL read and write functions. When these functions execute, the agent captures:

1. **Plaintext Data**: The decrypted payload passed to/from SSL functions
2. **Socket File Descriptor**: The FD argument to identify the connection
3. **Function Name**: Which SSL function was called (e.g., "SSL_read", "SSL_write")

The agent extracts socket information by calling `getpeername()` and `getsockname()` on the file descriptor to obtain source/destination IP addresses and ports.

**Sources:** [friTap/ssl_logger.py:42-44](), [README.md:74-106]()

### Key Material Extraction

For key logging, the agent intercepts key generation callbacks:

1. **OpenSSL/BoringSSL**: Hooks `SSL_CTX_set_keylog_callback` or installs custom callback
2. **NSS**: Hooks `ssl_log_secret` function
3. **Pattern-based**: Scans memory for key generation functions using byte patterns

When keys are generated, the agent formats them in NSS Key Log format: `<label> <client_random> <secret>`

**Sources:** [README.md:24-29](), [friTap/ssl_logger.py:445-458]()

## Message Payload Structure

### Datalog Messages

Messages with `contentType: "datalog"` contain intercepted plaintext traffic:

```typescript
{
  "type": "send",
  "payload": {
    "contentType": "datalog",
    "function": "SSL_read",              // or "SSL_write"
    "ssl_session_id": "<session_id>",
    "ss_family": "AF_INET",              // or "AF_INET6"
    "src_addr": 167772161,               // IPv4 as uint32
    "src_port": 443,
    "dst_addr": 167772162,
    "dst_port": 54321
  },
  "data": <bytes>                        // The decrypted payload
}
```

The `data` field contains raw bytes passed as a separate parameter to the message handler.

**Sources:** [friTap/ssl_logger.py:461-521]()

### Keylog Messages

Messages with `contentType: "keylog"` contain TLS session keys:

```typescript
{
  "type": "send",
  "payload": {
    "contentType": "keylog",
    "keylog": "CLIENT_RANDOM <client_random_hex> <master_secret_hex>"
  }
}
```

The keylog format follows the NSS Key Log specification, which Wireshark can parse for decryption.

**Sources:** [friTap/ssl_logger.py:530-534](), [friTap/ssl_logger.py:445-458]()

### Console Messages

Messages with `contentType: "console"` or `contentType: "console_dev"` are informational outputs from the agent:

```typescript
{
  "type": "send",
  "payload": {
    "contentType": "console",
    "console": "[*] Hooked OpenSSL successfully"
  }
}
```

Debug messages (`console_dev`) include additional metadata like timestamps, file names, and line numbers.

**Sources:** [friTap/ssl_logger.py:433-443](), [friTap/ssl_logger.py:259-324]()

## Host-Side Message Handler

### Message Handler Entry Point

The `on_fritap_message` method in `SSL_Logger` is registered as Frida's message callback:

```mermaid
graph LR
    A["script.on('message',<br/>on_fritap_message)"] --> B["on_fritap_message()<br/>job, message, data"]
    B --> C{"message['type']"}
    C -->|"'send'"| D["Extract payload"]
    C -->|"'error'"| E["handle_frida_script_error()"]
    D --> F{"payload['contentType']"}
    F -->|"'console'"| G["Log to console"]
    F -->|"'datalog'"| H["Route to PCAP"]
    F -->|"'keylog'"| I["Route to keylog file"]
    F -->|"Any"| J["Route to JSON"]
```

**Sources:** [friTap/ssl_logger.py:381-560]()

### Configuration Exchange

During session startup, the host sends configuration messages back to the agent:

```python
if self.startup and payload == 'experimental':
    self.script.post({'type':'experimental', 'payload': self.experimental})

if self.startup and payload == 'defaultFD':
    self.script.post({'type':'defaultFD', 'payload': self.enable_default_fd})

if self.startup and payload == 'pattern_hooking':
    self.script.post({'type':'pattern_hooking', 'payload': self.pattern_data})
```

This bidirectional communication allows the agent to query host settings before proceeding with hooking.

**Sources:** [friTap/ssl_logger.py:404-425]()

### Message Type Routing

The handler dispatches messages based on `contentType`:

| Content Type | Handler | Output Destination |
|--------------|---------|-------------------|
| `console` | `logger.info()` | Console/stdout |
| `console_dev` | `logger.debug()` or `print_fritap_message()` | Console (debug mode only) |
| `datalog` | `pcap_obj.log_plaintext_payload()` | PCAP file |
| `keylog` | `keylog_file.write()` | Keylog file |
| (any) | `session_data.append()` | JSON file |

**Sources:** [friTap/ssl_logger.py:433-560]()

## Output Processing

### PCAP Writer Flow

When `contentType: "datalog"` messages arrive, they are routed to the PCAP writer:

```mermaid
sequenceDiagram
    participant Agent as "Frida Agent"
    participant Handler as "on_fritap_message()"
    participant PCAP as "PCAP.log_plaintext_payload()"
    participant File as "pcap_file"
    
    Agent->>Handler: "datalog message + bytes"
    Handler->>Handler: "Extract socket info"
    Handler->>PCAP: "log_plaintext_payload(ss_family, function,<br/>src_addr, src_port, dst_addr, dst_port, data)"
    PCAP->>PCAP: "Determine TCP seq/ack numbers"
    PCAP->>PCAP: "Build IPv4/IPv6 + TCP headers"
    PCAP->>File: "write(pcap_record_header)"
    PCAP->>File: "write(ip_header)"
    PCAP->>File: "write(tcp_header)"
    PCAP->>File: "write(plaintext_data)"
```

The PCAP writer maintains TCP sequence numbers per connection to create valid TCP streams. It generates fake IP and TCP headers around the plaintext payload.

**Sources:** [friTap/pcap.py:254-374](), [friTap/ssl_logger.py:519-528]()

### Keylog Writer Flow

Keylog messages are deduplicated and written to a file in NSS Key Log format:

```python
if self.keylog and payload["contentType"] == "keylog":
    if payload["keylog"] not in self.keydump_Set:
        self.keylog_file.write(payload["keylog"] + "\n")
        self.keylog_file.flush()
        self.keydump_Set.add(payload["keylog"])
```

The `keydump_Set` prevents duplicate keys from being written multiple times.

**Sources:** [friTap/ssl_logger.py:530-534](), [friTap/ssl_logger.py:115-116]()

### JSON Session Logger

When JSON output is enabled, all traffic and keys are logged to a structured JSON file:

```python
if self.json_output:
    connection_entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "function": payload["function"],
        "ssl_session_id": payload.get("ssl_session_id"),
        "src_addr": src_addr,
        "src_port": payload["src_port"],
        "dst_addr": dst_addr,
        "dst_port": payload["dst_port"],
        "ss_family": payload["ss_family"],
        "data_length": len(data) if data else 0
    }
    self.session_data["connections"].append(connection_entry)
```

The JSON output includes session metadata, statistics, and a complete record of all connections and key extractions.

**Sources:** [friTap/ssl_logger.py:503-518](), [friTap/ssl_logger.py:119-141]()

## Socket Information Collection

### Address Resolution

For each intercepted SSL call, the agent resolves socket addresses:

```mermaid
graph TD
    A["File Descriptor (FD)"] --> B["getpeername(FD)"]
    A --> C["getsockname(FD)"]
    B --> D["struct sockaddr*<br/>(peer address)"]
    C --> E["struct sockaddr*<br/>(local address)"]
    D --> F["Parse AF_INET/AF_INET6"]
    E --> F
    F --> G["Extract IP addresses + ports"]
    G --> H["Package in message payload"]
```

If socket information cannot be retrieved (e.g., invalid FD), friTap can use default fallback addresses (`127.0.0.1:1234 to 127.0.0.1:2345`) when `--enable_default_fd` is set.

**Sources:** [friTap/ssl_logger.py:461-494](), [README.md:119-125]()

### Address Format Conversion

The agent sends IPv4 addresses as 32-bit integers and IPv6 addresses as hex strings. The host converts them to human-readable format:

```python
src_addr = get_addr_string(payload["src_addr"], payload["ss_family"])
dst_addr = get_addr_string(payload["dst_addr"], payload["ss_family"])
```

The `get_addr_string()` utility function handles both address families.

**Sources:** [friTap/ssl_logger.py:462-463]()

## Socket Tracing and Filtering

### Socket Set Collection

When socket tracing is enabled (`--socket_tracing`), friTap maintains sets of traced sockets:

```python
display_filter_entry = {
    "src_addr": src_addr,
    "dst_addr": dst_addr,
    "src_port": payload["src_port"],
    "dst_port": payload["dst_port"],
    "ss_family": payload["ss_family"]
}
self.traced_Socket_Set.add(frozenset(display_filter_entry.items()))
```

These sets are used to generate Wireshark display filters and BPF filters for full packet captures.

**Sources:** [friTap/ssl_logger.py:477-491](), [friTap/ssl_logger.py:543-559]()

### Filter Generation

The `PCAP.get_filter_from_traced_sockets()` method converts socket sets into filter strings:

```python
@staticmethod
def get_filter_from_traced_sockets(traced_Socket_Set, filter_type="bpf"):
    filters = []
    for socket_info in traced_Socket_Set:
        socket_dict = dict(socket_info)
        src_addr = socket_dict.get("src_addr", "0.0.0.0")
        dst_addr = socket_dict.get("dst_addr", "0.0.0.0")
        
        if filter_type == "bpf":
            filter_part = PCAP.get_bpf_filter(src_addr, dst_addr)
        elif filter_type == "display":
            filter_part = PCAP.get_display_filter(src_addr, dst_addr)
        
        filters.append(filter_part)
    
    return " or ".join(filters)
```

This allows friTap to extract only the target application's traffic from full packet captures.

**Sources:** [friTap/pcap.py:378-406](), [friTap/pcap.py:464-473]()

## Live Capture Mode

### Named Pipe Communication

When live mode is enabled (`-l` flag), friTap creates a named pipe that Wireshark can read from in real-time:

```mermaid
graph LR
    A["friTap creates<br/>/tmp/fritap_sharkfin"] --> B["Wireshark opens<br/>named pipe"]
    B --> C["on_fritap_message()"]
    C --> D["PCAP.log_plaintext_payload()"]
    D --> E["write() to named pipe"]
    E --> F["Wireshark reads packets<br/>in real-time"]
    
    C -->|"BrokenPipeError"| G["Wireshark closed"]
    G --> H["detach_with_timeout()"]
```

The named pipe acts as a streaming PCAP file. If Wireshark closes (breaking the pipe), friTap detects this and initiates cleanup.

**Sources:** [friTap/ssl_logger.py:206-214](), [friTap/ssl_logger.py:522-528](), [friTap/ssl_logger.py:371-379]()

### Live Capture Error Handling

```python
if self.live and payload["contentType"] == "datalog" and not self.full_capture:
    try:
        self.pcap_obj.log_plaintext_payload(payload["ss_family"], payload["function"], 
                 payload["src_addr"], payload["src_port"], payload["dst_addr"], 
                 payload["dst_port"], data)
    except (BrokenPipeError, IOError):
        self.detach_with_timeout(self.process)
        self.cleanup(self.live, self.socket_trace, self.full_capture, self.debug)
```

When the named pipe breaks, friTap gracefully detaches from the target process and cleans up resources.

**Sources:** [friTap/ssl_logger.py:522-528]()

## Error Message Handling

### Script Error Processing

When the Frida agent encounters an error, it sends an error message:

```python
def handle_frida_script_error(self, message: dict):
    error_msg = message.get("description", "Unknown error")
    stack = message.get("stack", "No stacktrace provided")
    file = message.get("fileName", "")
    line = message.get("lineNumber", "")
    column = message.get("columnNumber", "")
    
    # Log to JSON if enabled
    if self.json_output:
        error_entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "type": "frida_script_error",
            "description": error_msg,
            "file": file,
            "line": line,
            "column": column,
            "stack": stack
        }
        self.session_data["errors"].append(error_entry)
```

The handler logs the error, optionally displays it in a formatted panel (if `rich` library is available), and terminates the process.

**Sources:** [friTap/ssl_logger.py:327-369](), [friTap/ssl_logger.py:427-429]()

## Debug Message Processing

### Structured Logging

In debug mode, the agent sends messages with extended metadata:

```python
def print_fritap_message(self, message: dict, data: bytes):
    payload = message.get("payload", {})
    level = payload.get("level", "info")
    ts = payload.get("time") or payload.get("timestamp")
    text = payload.get("message") or payload.get("msg")
    file = payload.get("file")
    line = payload.get("line")
    func = payload.get("func")
    
    dt = self._to_datetime(ts)
    time_str = dt.isoformat(sep=" ") if dt else str(ts)
    
    # Build [File: <name:line>] bit
    short = self._short_file(file)
    file_tag = ""
    if short and line is not None:
        file_tag = f"[File: {short}:{line}]"
```

This provides detailed trace information for debugging the agent's execution.

**Sources:** [friTap/ssl_logger.py:259-324]()

## Communication Performance Considerations

### Message Deduplication

To avoid redundant I/O, friTap deduplicates keylog entries using a set:

```python
if payload["keylog"] not in self.keydump_Set:
    self.keylog_file.write(payload["keylog"] + "\n")
    self.keylog_file.flush()
    self.keydump_Set.add(payload["keylog"])
```

This prevents the same TLS session key from being logged multiple times if the agent captures it repeatedly.

**Sources:** [friTap/ssl_logger.py:445-449](), [friTap/ssl_logger.py:530-534]()

### Unbuffered PCAP Writing

PCAP files are opened with buffering disabled for plaintext captures:

```python
pcap_file = open(self.pcap_file_name, "wb", 0)  # 0 = unbuffered
```

This ensures that packets are written immediately to disk, allowing real-time viewing of captured traffic.

**Sources:** [friTap/pcap.py:250-252]()

---

# Page: Hooking Strategies

# Hooking Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [USAGE.md](USAGE.md)
- [agent/android/android_agent.ts](agent/android/android_agent.ts)
- [agent/android/conscrypt.ts](agent/android/conscrypt.ts)
- [agent/android/cronet_android.ts](agent/android/cronet_android.ts)
- [agent/shared/pattern_based_hooking.ts](agent/shared/pattern_based_hooking.ts)
- [agent/ssl_lib/cronet.ts](agent/ssl_lib/cronet.ts)
- [agent/ssl_log.ts](agent/ssl_log.ts)
- [agent/util/process_infos.ts](agent/util/process_infos.ts)
- [agent/wine/wine_agent.ts](agent/wine/wine_agent.ts)
- [images/live_view.png](images/live_view.png)
- [offsets_example.json](offsets_example.json)
- [package-lock.json](package-lock.json)
- [pattern.json](pattern.json)

</details>



This document explains the three hooking strategies friTap employs to intercept SSL/TLS functions: **symbol-based**, **pattern-based**, and **offset-based** hooking. Each strategy represents a different method of resolving function addresses in target processes, with varying trade-offs in reliability, performance, and setup complexity.

For information about how these strategies are applied to specific SSL/TLS libraries, see [SSL/TLS Library Support](#5). For platform-specific hooking implementations, see [Platform Support](#4).

---

## Overview and Strategy Selection

friTap uses a hierarchical fallback mechanism to hook SSL/TLS functions, attempting strategies in order of decreasing reliability and increasing complexity:

```mermaid
graph TD
    Start["Target Module Loaded"]
    CheckSymbols{"Exports Available?<br/>Module.enumerateExports()"}
    SymbolHook["Symbol-Based Hooking<br/>Module.getExportByName()"]
    CheckPatterns{"Patterns Provided?<br/>patterns.json or<br/>default patterns"}
    PatternHook["Pattern-Based Hooking<br/>Memory.scan()"]
    CheckOffsets{"Offsets Provided?<br/>offsets.json"}
    OffsetHook["Offset-Based Hooking<br/>Base + Offset"]
    NoHook["No Hooking Possible<br/>Log Warning"]
    Success["Hooks Installed"]
    
    Start --> CheckSymbols
    CheckSymbols -->|Yes| SymbolHook
    CheckSymbols -->|No| CheckPatterns
    SymbolHook --> Success
    
    CheckPatterns -->|Yes| PatternHook
    CheckPatterns -->|No| CheckOffsets
    PatternHook -->|Match Found| Success
    PatternHook -->|No Match| CheckOffsets
    
    CheckOffsets -->|Yes| OffsetHook
    CheckOffsets -->|No| NoHook
    OffsetHook --> Success
```

**Strategy Selection Decision Table:**

| Condition | Strategy Used | Use Case |
|-----------|---------------|----------|
| Module has symbol exports | Symbol-Based | Standard SSL libraries (OpenSSL, NSS, GnuTLS) |
| Module stripped or statically linked | Pattern-Based | Cronet, Flutter, embedded BoringSSL |
| Non-standard offsets or custom builds | Offset-Based | Custom compiled libraries, obfuscated binaries |
| Pattern and offset config both provided | Both attempted | Maximum coverage for difficult targets |

Sources: [agent/ssl_log.ts:206-274](), [agent/shared/pattern_based_hooking.ts:35-51]()

---

## Symbol-Based Hooking

Symbol-based hooking is the fastest and most reliable strategy, leveraging exported function symbols to resolve addresses. This is the default strategy for standard SSL/TLS libraries.

### Implementation

Symbol-based hooking uses Frida's `Module.getExportByName()` API to resolve function addresses:

```mermaid
graph LR
    Module["Target Module<br/>libssl.so"]
    EnumExports["Module.enumerateExports()"]
    GetExport["Module.getExportByName('SSL_read')"]
    Address["NativePointer<br/>0x7fff12345678"]
    Attach["Interceptor.attach()"]
    Hook["Installed Hook"]
    
    Module --> EnumExports
    EnumExports --> GetExport
    GetExport --> Address
    Address --> Attach
    Attach --> Hook
```

The address resolution occurs in the `readAddresses()` function, which iterates over a library-to-function mapping:

**File: agent/shared/shared_functions.ts (not shown but referenced)**
- Takes `library_method_mapping` as input
- For each library pattern, matches loaded modules
- For each function in the mapping, calls `getExportByName()`
- Returns a dictionary: `{ [moduleName]: { [functionName]: NativePointer } }`

### Symbol Resolution Example

For OpenSSL/BoringSSL on Android, the library method mapping defines required exports:

```mermaid
graph TD
    Mapping["library_method_mapping"]
    OpenSSL["'*libssl.so*'"]
    Functions["Function List"]
    SSL_read["SSL_read"]
    SSL_write["SSL_write"]
    SSL_new["SSL_new"]
    SSL_CTX["SSL_CTX_set_keylog_callback"]
    
    Resolution["Address Resolution"]
    Module["Process.getModuleByName('libssl.so')"]
    Export["module.getExportByName('SSL_read')"]
    Ptr["NativePointer(0x...)"]
    
    Mapping --> OpenSSL
    OpenSSL --> Functions
    Functions --> SSL_read
    Functions --> SSL_write
    Functions --> SSL_new
    Functions --> SSL_CTX
    
    SSL_read --> Resolution
    Resolution --> Module
    Module --> Export
    Export --> Ptr
```

Sources: [agent/android/conscrypt.ts:11-16](), [agent/ssl_lib/cronet.ts:20-49]()

### Advantages and Limitations

**Advantages:**
- **Fast**: No memory scanning required
- **Reliable**: Direct symbol resolution
- **Maintenance-free**: Works across library versions with stable ABIs

**Limitations:**
- **Requires exports**: Fails on stripped binaries
- **Symbol name stability**: Requires predictable function names
- **Static linking**: Cannot hook statically linked libraries

**When Symbol-Based Hooking Fails:**

The code explicitly checks symbol availability before attempting hooks:

```typescript
// Example from agent/ssl_lib/cronet.ts
if (checkNumberOfExports(moduleName) > 2) {
    if (isSymbolAvailable(moduleName, "SSL_CTX_new") && 
        isSymbolAvailable(moduleName, "SSL_CTX_set_keylog_callback")) {
        // Symbol-based hooking possible
        this.library_method_mapping[`*${moduleName}*`] = 
            ["SSL_CTX_new", "SSL_new", "SSL_CTX_set_keylog_callback"];
    }
}
```

Sources: [agent/ssl_lib/cronet.ts:27-32](), [agent/android/conscrypt.ts:24-36]()

---

## Pattern-Based Hooking

Pattern-based hooking scans memory for byte patterns that match known function prologues. This strategy is essential for hooking stripped or statically-linked libraries.

### PatternBasedHooking Class Architecture

```mermaid
classDiagram
    class PatternBasedHooking {
        -Module module
        -boolean found_ssl_log_secret
        -boolean no_hooking_success
        -any patterns
        -Set~string~ rescannedRanges
        
        +constructor(module)
        +hookModuleByPattern(patterns, callback, onComplete)
        +hookByPatternOnlyReadableParts(patterns, callback, onComplete)
        +hook_DumpKeys(moduleName, jsonModuleName, patterns, callback)
        +hook_SSL_Read(moduleName, jsonModuleName, patterns, callback)
        +hook_SSL_Write(moduleName, jsonModuleName, patterns, callback)
    }
    
    class MemoryScanner {
        <<Frida API>>
        +Memory.scan(base, size, pattern, callbacks)
    }
    
    class Interceptor {
        <<Frida API>>
        +Interceptor.attach(address, hooks)
    }
    
    PatternBasedHooking --> MemoryScanner : uses
    PatternBasedHooking --> Interceptor : installs hooks
```

Sources: [agent/shared/pattern_based_hooking.ts:35-51]()

### Pattern Structure

Patterns are organized hierarchically: **Module → Platform → Architecture → Action → Pattern Type**

```mermaid
graph TD
    JSON["patterns.json"]
    Modules["modules { }"]
    ModuleName["'libcronet.so'"]
    Platform["'android'"]
    Arch["'arm64'"]
    Action["'Dump-Keys'"]
    Primary["primary: 'FF 83 02...'"]
    Fallback["fallback: '3F 23 03...'"]
    
    JSON --> Modules
    Modules --> ModuleName
    ModuleName --> Platform
    Platform --> Arch
    Arch --> Action
    Action --> Primary
    Action --> Fallback
```

**Pattern Action Categories:**

| Action | Purpose | Arguments Captured | Post-Processing |
|--------|---------|-------------------|-----------------|
| `Dump-Keys` | Extract TLS keys directly | `args[0-3]`: label, ssl_struct, key, keylen | Parse and format keys |
| `Install-Key-Log-Callback` | Hook callback installer | `args[0-1]`: ssl_ctx, callback_ptr | None required |
| `KeyLogCallback-Function` | Hook keylog callback | `args[0-1]`: ssl_ctx, keylog_line | Read formatted string |
| `SSL_Read` | Hook read function | `args[0-2]`: ssl, buffer, size | Extract plaintext on return |
| `SSL_Write` | Hook write function | `args[0-2]`: ssl, buffer, size | Extract plaintext on enter |

Sources: [agent/shared/pattern_based_hooking.ts:4-16](), [pattern.json:1-114]()

### Memory Scanning Process

The pattern scanning occurs in multiple phases with progressive fallback:

```mermaid
sequenceDiagram
    participant P as PatternBasedHooking
    participant M as Memory.scan
    participant F as Frida Runtime
    
    P->>M: scan(moduleBase, moduleSize, primaryPattern)
    M->>F: Scan executable memory
    
    alt Pattern Found
        F-->>M: onMatch(address)
        M->>P: Trigger onMatchCallback
        P->>P: Interceptor.attach(address)
    else onError
        F-->>M: onError(reason)
        M->>P: Error reported
        P->>P: hookByPatternOnlyReadableParts()
        P->>M: scan(ranges[r-x], primaryPattern)
        
        alt Still No Match
            M->>P: Try fallback pattern
            P->>M: scan(ranges[r-x], fallbackPattern)
            
            alt Still No Match
                M->>P: Try second_fallback
                P->>M: scan(ranges[rwx], secondFallbackPattern)
            end
        end
    end
```

The scanning strategy progresses through permission sets to handle memory protection:

**Scanning Permission Order:**
1. Full module scan (fastest)
2. Readable-executable ranges (`r-x`)
3. Read-only ranges (`r--`)
4. Readable-writable ranges (`rw-`)
5. All readable ranges (`rwx`)

Sources: [agent/shared/pattern_based_hooking.ts:263-336](), [agent/shared/pattern_based_hooking.ts:339-469]()

### Pattern-Based Hooking in Practice: Cronet Example

Cronet embeds BoringSSL statically, making symbol-based hooking impossible:

```mermaid
graph LR
    Cronet["Cronet_Android Instance"]
    DefaultPat["default_pattern<br/>{arm64: {primary, fallback}}"]
    CustomPat["STABLE_CRONET_PATTERNS<br/>LIBSIGNAL_PATTERNS"]
    
    Hooker["PatternBasedHooking"]
    Module["libcronet.so"]
    
    Scan["Memory.scan()"]
    Match["Pattern Match<br/>ssl_log_secret address"]
    Attach["Interceptor.attach()"]
    DumpKeys["dumpKeys() callback"]
    
    Cronet --> DefaultPat
    Cronet --> CustomPat
    Cronet --> Hooker
    Hooker --> Module
    Hooker --> Scan
    Scan --> Match
    Match --> Attach
    Attach --> DumpKeys
```

**Cronet Pattern Sets:**

Different Cronet variants require different patterns:

```typescript
// Standard Cronet (e.g., Chrome)
const STABLE_CRONET_PATTERNS = {
    "arm64": {
        primary: "FF 83 02 D1 FD 7B 05 A9 F9 33 00 F9...",
        fallback: "3F 23 03 D5 FF ?3 02 D1 FD 7B 0? A9..."
    }
};

// Signal messenger's libsignal_jni
const LIBSIGNAL_PATTERNS = {
    "arm64": {
        primary: "FF 43 02 D1 FD 7B 05 A9 F? ?? 0? ?9...",
        fallback: "3F 23 03 D5 FF 43 02 D1 FD 7B 05 A9..."
    }
};
```

The pattern contains wildcards (`?`) to match slight variations across builds:
- `?` = any single nibble (4 bits)
- `??` = any full byte
- Fixed bytes = exact match required

Sources: [agent/android/cronet_android.ts:22-35](), [agent/android/cronet_android.ts:81-112]()

### CPU Architecture Pattern Selection

Patterns are architecture-specific. The `get_CPU_specific_pattern()` function selects the appropriate pattern set:

```mermaid
graph TD
    GetPattern["get_CPU_specific_pattern()"]
    Arch["Process.arch"]
    
    x64["x64 patterns"]
    arm64["arm64 patterns"]
    x86["x86/ia32 patterns"]
    arm["arm patterns"]
    
    Error["Error: No patterns<br/>for architecture"]
    
    GetPattern --> Arch
    Arch -->|"'x64'"| x64
    Arch -->|"'arm64'"| arm64
    Arch -->|"'ia32'"| x86
    Arch -->|"'arm'"| arm
    Arch -->|Unknown| Error
```

Architecture mapping:
- `ia32` → `x86` (normalized for compatibility)
- `x64` → `x64`
- `arm` → `arm`
- `arm64` → `arm64`

Sources: [agent/shared/pattern_based_hooking.ts:18-33]()

### onEnter vs onReturn Hooking

Pattern-based hooks can capture arguments on function entry or both entry and exit:

**Standard Hook (onEnter only):**
```typescript
hookByPattern(patterns, onMatchCallback) {
    Interceptor.attach(address, {
        onEnter: function(args) {
            onMatchCallback(args);
        }
    });
}
```

**onReturn Hook (capture args + return value):**
```typescript
hookByPatternOnReturn(patterns, userCallback, maxArgs) {
    Interceptor.attach(address, {
        onEnter: function(args) {
            this.storedArgs = Array.from(args).slice(0, maxArgs);
        },
        onLeave: function(retval) {
            userCallback(this.storedArgs, retval);
        }
    });
}
```

The `onReturn` variant is used for functions where the return value determines success:
- SSL_Read: returns number of bytes read
- SSL_Write: returns number of bytes written

Sources: [agent/shared/pattern_based_hooking.ts:63-145](), [agent/shared/pattern_based_hooking.ts:150-177]()

---

## Offset-Based Hooking

Offset-based hooking allows manual specification of function addresses, either as absolute addresses or offsets from a module's base address. This is the last-resort strategy when symbols are unavailable and patterns fail.

### Offset Configuration Format

Offsets are provided via JSON configuration loaded at runtime:

```mermaid
graph TD
    JSON["offsets.json"]
    Library["Library Name<br/>(openssl, wolfssl, etc)"]
    Function["Function Name<br/>(SSL_read, etc)"]
    Address["address: '0x15b4'"]
    Absolute["absolute: false"]
    
    Calculation["Address Calculation"]
    Base["Module Base Address"]
    Final["Final Address"]
    
    JSON --> Library
    Library --> Function
    Function --> Address
    Function --> Absolute
    
    Address --> Calculation
    Absolute --> Calculation
    Base --> Calculation
    Calculation --> Final
```

**Offset JSON Structure:**

```json
{
    "openssl": {
        "SSL_read": {
            "address": "0x15b4",
            "absolute": false
        },
        "SSL_write": {
            "address": "0x572115b4",
            "absolute": true
        }
    },
    "sockets": {
        "getpeername": {
            "address": "0x572115b4",
            "absolute": true
        }
    }
}
```

**Address Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `address` | String (hex) | Function address as hexadecimal string |
| `absolute` | Boolean | If `true`, interpret as absolute address; if `false`, add to module base |

Sources: [offsets_example.json:1-55](), [agent/ssl_log.ts:16-114]()

### Offset Interface Definition

The TypeScript interface defines supported libraries and functions:

```mermaid
classDiagram
    class IOffsets {
        +openssl?: OpenSSLOffsets
        +wolfssl?: WolfSSLOffsets
        +nss?: NSSOffsets
        +mbedtls?: MbedTLSOffsets
        +gnutls?: GnuTLSOffsets
        +sspi?: SSPIOffsets
        +s2n?: S2NOffsets
        +rustls?: RustlsOffsets
        +gotls?: GoTLSOffsets
        +sockets?: SocketOffsets
    }
    
    class IAddress {
        +string address
        +boolean absolute
    }
    
    class OpenSSLOffsets {
        +IAddress? SSL_read
        +IAddress? SSL_write
        +IAddress? SSL_SESSION_get_id
        +IAddress? BIO_get_fd
        +IAddress? SSL_get_session
        +IAddress? ssl_get_fd
        +IAddress? SSL_new
        +IAddress? SSL_CTX_set_keylog_callback
    }
    
    IOffsets --> OpenSSLOffsets
    OpenSSLOffsets --> IAddress
```

The interface is comprehensive, supporting major SSL/TLS libraries and socket functions. Each library has its specific function set defined.

Sources: [agent/ssl_log.ts:16-114]()

### Offset Loading and Application

Offsets are loaded during agent initialization via a message-passing protocol:

```mermaid
sequenceDiagram
    participant Python as Python Host
    participant Frida as Frida Runtime
    participant Agent as Agent (TypeScript)
    
    Python->>Frida: send("offset_hooking")
    Frida->>Agent: Trigger send handler
    Agent->>Python: Request offset data
    Python->>Agent: respond({payload: offsetsJSON})
    Agent->>Agent: Parse JSON into offsets object
    
    Agent->>Agent: load_os_specific_agent()
    Agent->>Agent: Load platform agent
    Agent->>Agent: readAddresses(module, offsets)
    
    alt Absolute Address
        Agent->>Agent: Use address directly
    else Offset
        Agent->>Agent: moduleBase + offset
    end
    
    Agent->>Agent: Interceptor.attach(resolvedAddress)
```

The loading sequence:

1. Python host sends placeholder `"{OFFSETS}"` in compiled agent
2. Agent sends `"offset_hooking"` message on startup
3. Python responds with actual JSON payload
4. Agent parses and stores in `offsets` global variable
5. Platform agents use `readAddresses()` to resolve final addresses

Sources: [agent/ssl_log.ts:134-148](), [agent/ssl_log.ts:192-194]()

### Use Cases for Offset-Based Hooking

**Scenario 1: Custom Compiled OpenSSL**
```
Library compiled with -fvisibility=hidden
→ No exports available
→ User reverse-engineers offsets in Ghidra
→ Provides offsets.json with relative offsets
```

**Scenario 2: Obfuscated Binary**
```
Functions renamed/mangled
→ Symbol names don't match expected patterns
→ User identifies correct functions
→ Provides absolute addresses from memory dump
```

**Scenario 3: Partial Symbol Availability**
```
SSL_read/SSL_write have symbols
getpeername/getsockname stripped
→ Mix of symbol-based and offset-based
→ User provides only socket function offsets
```

Sources: [USAGE.md:71-118]()

---

## Strategy Selection Logic

### Module Library Mapping

The `module_library_mapping` data structure defines which hooking function to invoke for each module pattern:

```mermaid
graph TD
    Mapping["module_library_mapping"]
    Platform["platform_name<br/>(android, linux, windows)"]
    
    Entry1["[/.*libssl\.so/, boring_execute]"]
    Entry2["[/.*cronet.*\.so/, cronet_execute]"]
    Entry3["[/.*flutter.*\.so/, flutter_execute]"]
    
    Loader["ssl_library_loader()"]
    ModuleEnum["Process.enumerateModules()"]
    Match{"Regex Match?"}
    Execute["Invoke hooking function"]
    
    Mapping --> Platform
    Platform --> Entry1
    Platform --> Entry2
    Platform --> Entry3
    
    Loader --> ModuleEnum
    ModuleEnum --> Match
    Match -->|Yes| Execute
    Execute --> Entry1
    Execute --> Entry2
    Execute --> Entry3
```

Each hooking function implements its own strategy selection:

**Example: Cronet Hooking Function**
```
cronet_execute(moduleName) {
    1. Create Cronet_Android instance
    2. Try execute_hooks():
       a. If symbols available → install callback hook
       b. Else → pattern-based hook
    3. If pattern fails:
       a. Wait 1 second
       b. Try symbol-based as fallback
}
```

Sources: [agent/android/android_agent.ts:136-167](), [agent/android/cronet_android.ts:201-220]()

### Fallback Mechanism Flow

```mermaid
graph TD
    Start["Module Loaded"]
    
    CheckExports["Check Symbol Exports<br/>checkNumberOfExports()"]
    SymbolsAvail{"Symbols > 2?"}
    
    SymbolHook["Symbol-Based Hooking<br/>Module.getExportByName()"]
    SymbolSuccess{"Success?"}
    
    PatternHook["Pattern-Based Hooking<br/>hookModuleByPattern()"]
    PrimaryPat["Try Primary Pattern"]
    PrimarySuccess{"Match?"}
    FallbackPat["Try Fallback Pattern"]
    FallbackSuccess{"Match?"}
    SecondFallback["Try Second Fallback"]
    SecondSuccess{"Match?"}
    
    OffsetHook["Offset-Based Hooking<br/>Use offsets.json"]
    OffsetAvail{"Offsets<br/>Provided?"}
    
    Success["Hooks Installed"]
    Fail["Warning Logged<br/>No Hooks"]
    
    Start --> CheckExports
    CheckExports --> SymbolsAvail
    
    SymbolsAvail -->|Yes| SymbolHook
    SymbolsAvail -->|No| PatternHook
    
    SymbolHook --> SymbolSuccess
    SymbolSuccess -->|Yes| Success
    SymbolSuccess -->|No| PatternHook
    
    PatternHook --> PrimaryPat
    PrimaryPat --> PrimarySuccess
    PrimarySuccess -->|Yes| Success
    PrimarySuccess -->|No| FallbackPat
    
    FallbackPat --> FallbackSuccess
    FallbackSuccess -->|Yes| Success
    FallbackSuccess -->|No| SecondFallback
    
    SecondFallback --> SecondSuccess
    SecondSuccess -->|Yes| Success
    SecondSuccess -->|No| OffsetAvail
    
    OffsetAvail -->|Yes| OffsetHook
    OffsetAvail -->|No| Fail
    OffsetHook --> Success
```

**Retry with Delay:**

For certain modules (especially Cronet), a delayed retry helps catch symbols loaded asynchronously:

```typescript
if (!success) {
    setTimeout(function() {
        try {
            cronet.execute_symbol_based_hooking(hooker);
        } catch(e) {
            devlog_error("Error in cronet.execute_symbol_based_hooking: " + e);
        }
    }, 1000); // 1 second delay
}
```

This handles cases where:
- Module loads before symbols are fully resolved
- JIT compilation makes symbols available later
- Dynamic linking completes after initial scan

Sources: [agent/android/cronet_android.ts:243-258](), [agent/android/cronet_android.ts:115-143]()

---

## Performance and Trade-offs

### Strategy Comparison

| Strategy | Resolution Time | Memory Overhead | Reliability | Maintenance |
|----------|----------------|-----------------|-------------|-------------|
| Symbol-Based | ~1ms | None | 95%+ | None required |
| Pattern-Based | 10-500ms | Moderate (scanning) | 70-90% | Pattern updates needed |
| Offset-Based | ~1ms | None | 100% (if correct) | Manual per-target |

### Memory Scanning Performance

Pattern-based hooking involves scanning potentially large memory regions:

**Typical Module Sizes:**
- `libssl.so`: 2-4 MB
- `libcronet.so`: 10-30 MB
- `libflutter.so`: 20-50 MB

**Scanning Strategies:**
1. **Full module scan**: Fastest but may fail due to permissions
2. **Permission-filtered scan**: Slower but more reliable
3. **Multi-pattern scan**: Multiple patterns per module increase chance of success

**Optimization: Rescanned Range Tracking**

The `PatternBasedHooking` class maintains a `rescannedRanges` set to avoid duplicate scans:

```typescript
private rescannedRanges: Set<string> = new Set();

// Before scanning a range:
const rangeKey = `${range.base}-${range.size}`;
if (this.rescannedRanges.has(rangeKey)) {
    // Skip already scanned range
    continue;
}
this.rescannedRanges.add(rangeKey);
```

This prevents redundant scanning when multiple fallback attempts target overlapping memory regions.

Sources: [agent/shared/pattern_based_hooking.ts:40](), [agent/shared/pattern_based_hooking.ts:391-400]()

### Pattern Maintenance

Pattern-based hooking requires ongoing maintenance:

**When Patterns Break:**
- Library updates change function prologue
- Compiler optimizations alter instruction sequences
- Build configurations produce different code

**Pattern Generation Tools:**

friTap integrates with **BoringSecretHunter** for automated pattern extraction:

```mermaid
graph LR
    Target["Target Library<br/>libcronet.so"]
    BSH["BoringSecretHunter"]
    Disasm["Disassembly Analysis"]
    Pattern["Pattern Extraction"]
    JSON["patterns.json"]
    friTap["friTap Agent"]
    
    Target --> BSH
    BSH --> Disasm
    Disasm --> Pattern
    Pattern --> JSON
    JSON --> friTap
```

BoringSecretHunter analyzes binaries to identify:
- `ssl_log_secret()` function location
- Common instruction patterns
- Architecture-specific variations

Sources: [USAGE.md:119-152](), [agent/android/cronet_android.ts:92-98]()

---

## Configuration Examples

### Complete Offset Configuration

```json
{
    "openssl": {
        "SSL_read": {
            "address": "0x15b4",
            "absolute": false
        },
        "SSL_write": {
            "address": "0x144c",
            "absolute": false
        },
        "SSL_SESSION_get_id": {
            "address": "0x1195",
            "absolute": false
        },
        "SSL_get_session": {
            "address": "0x572113ed",
            "absolute": true
        },
        "SSL_new": {
            "address": "0x1a2c",
            "absolute": false
        },
        "SSL_CTX_set_keylog_callback": {
            "address": "0x1f88",
            "absolute": false
        }
    },
    "sockets": {
        "getpeername": {
            "address": "0x572115b4",
            "absolute": true
        },
        "getsockname": {
            "address": "0x5721163",
            "absolute": true
        },
        "ntohs": {
            "address": "0x572116f2",
            "absolute": true
        },
        "ntohl": {
            "address": "0x572116c2",
            "absolute": true
        }
    }
}
```

**Usage:**
```bash
fritap -m --offsets /path/to/offsets.json com.example.app
```

Sources: [offsets_example.json:1-55](), [USAGE.md:71-118]()

### Complete Pattern Configuration

```json
{
  "modules": {
    "libcronet.so": {
      "android": {
        "arm64": {
          "Dump-Keys": {
            "primary": "FF 83 02 D1 FD 7B 05 A9 F9 33 00 F9 F8 5F 07 A9",
            "fallback": "3F 23 03 D5 FF ?3 02 D1 FD 7B 0? A9 F? ?? 0? ?9"
          },
          "SSL_Read": {
            "primary": "AA 55 FF 00 11 22 33 44 55 66 77 88",
            "fallback": "22 11 00 FF 55 AA BB CC DD EE FF 00"
          },
          "SSL_Write": {
            "primary": "BB CC DD EE FF 00 11 22 33 44 55 66",
            "fallback": "00 FF EE DD CC BB AA 99 88 77 66 55"
          }
        },
        "x64": {
          "Dump-Keys": {
            "primary": "41 57 41 56 41 55 41 54 53 48 83 EC",
            "fallback": "55 41 57 41 56 41 54 53 48 83 EC 30"
          }
        }
      }
    }
  }
}
```

**Usage:**
```bash
fritap -m --patterns /path/to/patterns.json -v com.example.app
```

Sources: [pattern.json:1-114](), [USAGE.md:119-205]()

---

## Advanced Pattern Techniques

### Wildcard Patterns

Patterns support wildcards to match variations:

**Wildcard Syntax:**
- `?` = Single nibble (4 bits) wildcard
- `??` = Full byte wildcard
- Fixed hex digits = Exact match

**Example:**
```
Pattern: "FF ?3 02 D1 FD 7B 0? A9"
Matches: "FF 03 02 D1 FD 7B 04 A9"  ✓
         "FF 83 02 D1 FD 7B 05 A9"  ✓
         "FF A3 02 D1 FD 7B 0C A9"  ✓
         "FF 44 02 D1 FD 7B 04 A9"  ✗ (4? doesn't match ?3)
```

This flexibility accommodates:
- Register allocation variations
- Stack frame size differences
- Compiler optimization choices

Sources: [agent/android/cronet_android.ts:22-35](), [agent/android/cronet_android.ts:52-57]()

### Multi-Pattern Fallback

The scanning system tries up to three pattern variants:

1. **Primary Pattern**: Most specific, latest version
2. **Fallback Pattern**: More relaxed, older versions
3. **Second Fallback Pattern**: Maximum compatibility

```typescript
const default_pattern = {
    "arm64": {
        primary: "3F 23 03 D5 FF ?3 01 D1 FD 7B 0? A9...",
        fallback: "3F 23 03 D5 FF ?3 02 D1 FD 7B 0? A9...",
        second_fallback: "3F 23 03 D5 FF C3 05 D1 FD 7B 14 A9..."
    }
};
```

Each pattern represents a different version or build configuration of the same function.

Sources: [agent/android/cronet_android.ts:42-63]()

### Module Exclusion

Certain modules must be excluded to prevent false positives:

```typescript
const EXCLUDED_MODULE_SUFFIXES = [
    "_libpki.so",
    "_libcrypto.so",
    "libmainlinecronet.136.0.7091.2.so",
    "libsignal_jni_testing.so"
];

const EXCLUDED_MODULE_PRAEFIXES = [
    "libmainlinecronet."
];

if (EXCLUDED_MODULE_SUFFIXES.some(suffix => moduleName.endsWith(suffix)) ||
    EXCLUDED_MODULE_PRAEFIXES.some(prefix => moduleName.startsWith(prefix))) {
    // Skip this module
    return;
}
```

This prevents:
- Hooking support libraries that don't contain target functions
- Duplicate hooks on related modules
- Hooking test/debug variants

Sources: [agent/android/cronet_android.ts:9-10](), [agent/android/cronet_android.ts:227-231]()

---

This document covered the three hooking strategies employed by friTap, their trade-offs, implementation details, and configuration methods. For library-specific hooking implementations, see [SSL/TLS Library Support](#5). For platform-specific considerations, see [Platform Support](#4).

---

# Page: Platform Support

# Platform Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/ios/ios_agent.ts](agent/ios/ios_agent.ts)
- [agent/linux/linux_agent.ts](agent/linux/linux_agent.ts)
- [agent/macos/macos_agent.ts](agent/macos/macos_agent.ts)
- [agent/windows/windows_agent.ts](agent/windows/windows_agent.ts)
- [docs/libraries/index.md](docs/libraries/index.md)
- [docs/platforms/index.md](docs/platforms/index.md)
- [docs/platforms/ios.md](docs/platforms/ios.md)
- [docs/platforms/macos.md](docs/platforms/macos.md)
- [docs/platforms/windows.md](docs/platforms/windows.md)

</details>



## Purpose and Scope

This page provides an overview of friTap's platform-specific implementations and the mechanisms used to detect, load, and hook SSL/TLS libraries across different operating systems. It explains the high-level architecture that enables friTap to function on Linux, Windows, macOS, Android, and iOS platforms.

For detailed platform-specific setup, usage patterns, and troubleshooting, see the individual platform guides:
- [Linux Platform](#4.1) - Full support with comprehensive library coverage
- [Windows Platform](#4.2) - Full support including Schannel via LSASS hooking
- [Android Platform](#4.3) - Full support for mobile app analysis
- [iOS and macOS Platforms](#4.4) - Limited to TLS key extraction (keylog only)

For information about specific SSL/TLS library implementations, see [SSL/TLS Library Support](#5).

## Platform Architecture Overview

friTap uses a platform detection and loading system to dynamically initialize the appropriate platform-specific agent code when running inside a target process. The architecture consists of three key components:

1. **Platform Detection** - Identifies the operating system and framework environment
2. **Platform Agent Loading** - Loads platform-specific hooking logic
3. **Dynamic Loader Interception** - Hooks native library loaders to catch SSL/TLS libraries loaded at runtime

### Platform Detection and Loading Flow

```mermaid
flowchart TD
    Entry["Agent Entry Point<br/>agent/ssl_log.ts"]
    Detection["getDetailedPlatformInfo()<br/>Detect OS and frameworks"]
    
    IsWindows{"Process.platform<br/>== 'windows'?"}
    IsLinux{"Process.platform<br/>== 'linux'?"}
    IsDarwin{"Process.platform<br/>== 'darwin'?"}
    
    AndroidCheck{"ObjC.available &&<br/>Java.available?"}
    iOSCheck{"ObjC.available &&<br/>UIKit framework?"}
    macOSCheck{"ObjC.available &&<br/>AppKit framework?"}
    WineCheck{"Wine detected?"}
    
    LoadWindows["load_windows_hooking_agent()<br/>agent/windows/windows_agent.ts"]
    LoadLinux["load_linux_hooking_agent()<br/>agent/linux/linux_agent.ts"]
    LoadAndroid["load_android_hooking_agent()<br/>agent/android/android_agent.ts"]
    LoadiOS["load_ios_hooking_agent()<br/>agent/ios/ios_agent.ts"]
    LoadMacOS["load_macos_hooking_agent()<br/>agent/macos/macos_agent.ts"]
    LoadWine["load_wine_hooking_agent()<br/>agent/wine/wine_agent.ts"]
    
    Entry --> Detection
    Detection --> IsWindows
    Detection --> IsLinux
    Detection --> IsDarwin
    
    IsWindows -->|Yes| WineCheck
    WineCheck -->|Yes| LoadWine
    WineCheck -->|No| LoadWindows
    
    IsLinux -->|Yes| AndroidCheck
    AndroidCheck -->|Yes| LoadAndroid
    AndroidCheck -->|No| LoadLinux
    
    IsDarwin -->|Yes| iOSCheck
    iOSCheck -->|Yes| LoadiOS
    iOSCheck -->|No| macOSCheck
    macOSCheck -->|Yes| LoadMacOS
    macOSCheck -->|No| LoadiOS
```

**Sources:** [agent/ssl_log.ts](), [agent/linux/linux_agent.ts:85-104](), [agent/windows/windows_agent.ts:79-94](), [agent/macos/macos_agent.ts:80-90](), [agent/ios/ios_agent.ts:65-73]()

## Platform Detection System

Platform detection in friTap uses a combination of Frida's `Process.platform` property and framework-specific checks to determine the exact execution environment.

| Detection Method | Platforms | Code Reference |
|-----------------|-----------|----------------|
| `Process.platform == 'windows'` | Windows, Wine | [agent/ssl_log.ts]() |
| `Process.platform == 'linux'` | Linux, Android | [agent/ssl_log.ts]() |
| `Process.platform == 'darwin'` | macOS, iOS | [agent/ssl_log.ts]() |
| `Java.available && ObjC.available` | Android | [agent/ssl_log.ts]() |
| `ObjC.available && UIKit` | iOS | [agent/ssl_log.ts]() |
| `ObjC.available && AppKit` | macOS | [agent/ssl_log.ts]() |
| Wine-specific module patterns | Wine on Linux | [agent/ssl_log.ts]() |

The detection system accounts for edge cases such as Android (which reports as Linux but has Java runtime) and Wine (which emulates Windows on Linux). Framework availability checks using Frida's `Java.available` and `ObjC.available` properties enable distinguishing between similar platforms.

**Sources:** [agent/ssl_log.ts](), [agent/android/android_agent.ts]()

## Platform Agent Loaders

Each platform implements a loader function that initializes platform-specific hooking logic. These loaders configure the `module_library_mapping` data structure with regex patterns matching SSL/TLS library names and their corresponding hooking functions.

### Platform Loader Functions

```mermaid
graph TB
    subgraph "Platform Loaders"
        LinuxLoader["load_linux_hooking_agent()<br/>agent/linux/linux_agent.ts:85"]
        WindowsLoader["load_windows_hooking_agent()<br/>agent/windows/windows_agent.ts:79"]
        MacOSLoader["load_macos_hooking_agent()<br/>agent/macos/macos_agent.ts:80"]
        iOSLoader["load_ios_hooking_agent()<br/>agent/ios/ios_agent.ts:65"]
        AndroidLoader["load_android_hooking_agent()<br/>agent/android/android_agent.ts"]
        WineLoader["load_wine_hooking_agent()<br/>agent/wine/wine_agent.ts"]
    end
    
    subgraph "Initialization Tasks"
        MapLibs["Configure module_library_mapping<br/>Map regex patterns to hook functions"]
        StaticHook["hook_*_SSL_Libs()<br/>Hook already-loaded SSL libraries"]
        DynHook["hook_*_Dynamic_Loader()<br/>Hook dlopen/LoadLibrary for future loads"]
    end
    
    LinuxLoader --> MapLibs
    WindowsLoader --> MapLibs
    MacOSLoader --> MapLibs
    iOSLoader --> MapLibs
    AndroidLoader --> MapLibs
    WineLoader --> MapLibs
    
    MapLibs --> StaticHook
    MapLibs --> DynHook
```

**Sources:** [agent/linux/linux_agent.ts:85-104](), [agent/windows/windows_agent.ts:79-94](), [agent/macos/macos_agent.ts:80-90](), [agent/ios/ios_agent.ts:65-73]()

### Module Library Mapping Structure

Each platform loader populates the `module_library_mapping` dictionary with entries that map library name patterns to hooking functions:

```typescript
module_library_mapping[plattform_name] = [
    [/regex_pattern/, invokeHookingFunction(hook_function)],
    [/regex_pattern/, invokeHookingFunction(hook_function), "optional_path_filter"],
    // ...
]
```

This structure enables:
- **Pattern-based library detection** using regular expressions
- **Lazy loading** of hooking logic via `invokeHookingFunction` wrapper
- **Path filtering** (third array element) to distinguish between libraries with similar names

**Sources:** [agent/linux/linux_agent.ts:86-100](), [agent/windows/windows_agent.ts:80-90](), [agent/macos/macos_agent.ts:81-86](), [agent/ios/ios_agent.ts:66-69](), [agent/shared/shared_structures.ts]()

## Platform-Specific Implementations

Each platform has unique architectural characteristics that require specialized implementation approaches.

### Platform Comparison Matrix

| Platform | Full Support | Key Extraction | Dynamic Loader | Socket Library | Special Features |
|----------|-------------|----------------|----------------|----------------|------------------|
| **Linux** | ✓ | ✓ | `dlopen` in `libdl*.so` | `libc` | Most comprehensive library support |
| **Windows** | ✓ | ✓ | `LoadLibraryExW` in `KERNELBASE.dll` | `WS2_32.dll` | Dual hooking: target app + LSASS |
| **macOS** | ✗ | ✓ | `dlopen` in `libSystem.B.dylib` | `libSystem.B.dylib` | BoringSSL and Python OpenSSL only |
| **Android** | ✓ | ✓ | `android_dlopen_ext` | `libc` | Java + Native dual-layer hooking |
| **iOS** | ✗ | ✓ | `dlopen` in `libSystem.B.dylib` | `libSystem.B.dylib` | BoringSSL and Flutter only |
| **Wine** | ✓ | ✓ | Hybrid DLL/SO | `libc` + `WS2_32.dll` | Experimental Windows-on-Linux |

**Legend:**
- ✓ = Supported
- ✗ = Not implemented

**Sources:** [docs/platforms/index.md:40-50](), [agent/linux/linux_agent.ts:18](), [agent/windows/windows_agent.ts:18](), [agent/macos/macos_agent.ts:12](), [agent/ios/ios_agent.ts:12]()

### Linux Platform

Linux provides the most comprehensive support with full read/write hooking and key extraction for the widest range of SSL/TLS libraries.

**Key characteristics:**
- **Socket library:** `libc` (for `getpeername`, `getsockname`, `socket` functions)
- **Dynamic loader:** `dlopen` in `libdl*.so` or similar libraries
- **Library detection:** Pattern matching on `.so` files

**Supported libraries:** OpenSSL, BoringSSL, GnuTLS, NSS, WolfSSL, mbedTLS, S2N-TLS, MatrixSSL, Rustls, Cronet, Go TLS

**Sources:** [agent/linux/linux_agent.ts:1-104](), [docs/platforms/linux.md]()

### Windows Platform

Windows has a unique architecture due to the Schannel SSL/TLS provider using LSASS (Local Security Authority Subsystem Service) for key isolation.

**Key characteristics:**
- **Socket library:** `WS2_32.dll` (Windows Sockets 2 API)
- **Dynamic loader:** `LoadLibraryExW` in `KERNELBASE.dll`
- **Dual-hooking strategy:** Hooks both target application and `lsass.exe` process
- **LSASS hooking:** Required for native Windows applications using Schannel/SSPI

**Supported libraries:** Schannel (via LSASS), OpenSSL, BoringSSL, NSS, GnuTLS, WolfSSL, mbedTLS, Cronet

**Special functions:**
- `load_windows_hooking_agent()` - Standard application hooks
- `load_windows_lsass_agent()` - LSASS-specific hooks for `ncrypt.dll` and `sspicli.dll`

**Sources:** [agent/windows/windows_agent.ts:1-106](), [docs/platforms/windows.md:155-286]()

### macOS Platform

macOS support is limited to TLS key extraction (keylog) due to lack of support for Apple's native SecureTransport and Network.framework APIs.

**Key characteristics:**
- **Socket library:** `libSystem.B.dylib`
- **Dynamic loader:** `dlopen` in `libSystem.B.dylib`
- **Limitation:** No plaintext traffic interception, only keylog extraction
- **Supported apps:** BoringSSL-based (Chrome, Chromium derivatives) and Python OpenSSL

**Supported libraries:** BoringSSL (keylog only), Python OpenSSL (keylog only), Cronet (experimental)

**Sources:** [agent/macos/macos_agent.ts:1-90](), [docs/platforms/macos.md:1-659]()

### iOS Platform

iOS support mirrors macOS limitations with additional mobile-specific considerations.

**Key characteristics:**
- **Socket library:** `libSystem.B.dylib`
- **Dynamic loader:** `dlopen` in `libSystem.B.dylib`
- **Requirement:** Jailbroken device with frida-server
- **Limitation:** No plaintext traffic interception, only keylog extraction
- **Supported apps:** BoringSSL-based, Flutter, Cronet

**Supported libraries:** BoringSSL (keylog only), Flutter (keylog only), Cronet (experimental)

**Sources:** [agent/ios/ios_agent.ts:1-73](), [docs/platforms/ios.md:1-550]()

### Android Platform

Android has the most complex architecture due to its dual Java and native execution layers.

**Key characteristics:**
- **Socket library:** `libc` (native layer)
- **Dynamic loader:** `android_dlopen_ext` and standard `dlopen`
- **Dual-layer hooking:** Both Java SSL APIs and native SSL libraries
- **Special handling:** Conscrypt (Android's Java SSL provider), OkHttp, Flutter

**Supported libraries:** BoringSSL, Conscrypt, OpenSSL, GnuTLS, WolfSSL, S2N-TLS, Flutter, Cronet, Go TLS

**Sources:** [agent/android/android_agent.ts](), [docs/platforms/android.md]()

## Dynamic Loader Hooking Strategy

All platforms implement a dual-phase hooking strategy:

1. **Static Phase** - Enumerate and hook SSL/TLS libraries already loaded when friTap attaches
2. **Dynamic Phase** - Hook the platform's dynamic loader to intercept libraries loaded after friTap attachment

### Dynamic Loader Functions by Platform

```mermaid
graph LR
    subgraph "Linux"
        LinuxApp["Application"]
        LinuxDL["dlopen()<br/>in libdl*.so"]
        LinuxSSL["SSL Library<br/>.so files"]
        
        LinuxApp -->|"dlopen('libssl.so')"| LinuxDL
        LinuxDL -->|"returns handle"| LinuxSSL
    end
    
    subgraph "Windows"
        WinApp["Application"]
        WinDL["LoadLibraryExW()<br/>in KERNELBASE.dll"]
        WinSSL["SSL Library<br/>.dll files"]
        
        WinApp -->|"LoadLibraryExW(L'libssl.dll')"| WinDL
        WinDL -->|"returns handle"| WinSSL
    end
    
    subgraph "macOS/iOS"
        DarwinApp["Application"]
        DarwinDL["dlopen()<br/>in libSystem.B.dylib"]
        DarwinSSL["SSL Library<br/>.dylib files"]
        
        DarwinApp -->|"dlopen('libssl.dylib')"| DarwinDL
        DarwinDL -->|"returns handle"| DarwinSSL
    end
    
    subgraph "Android"
        AndroidApp["Application"]
        AndroidDL["android_dlopen_ext()<br/>Bionic linker"]
        AndroidSSL["SSL Library<br/>.so files"]
        
        AndroidApp -->|"dlopen_ext('libssl.so')"| AndroidDL
        AndroidDL -->|"returns handle"| AndroidSSL
    end
```

**Sources:** [agent/linux/linux_agent.ts:20-78](), [agent/windows/windows_agent.ts:20-73](), [agent/macos/macos_agent.ts:15-71](), [agent/ios/ios_agent.ts:15-56]()

### Dynamic Loader Hook Implementation

Each platform's dynamic loader hook follows this pattern:

1. **Attach interceptor** to the dynamic loader function
2. **In `onEnter`** - Capture the library path being loaded
3. **In `onLeave`** - Check if the loaded library matches any SSL/TLS patterns
4. **Execute hooks** - If matched, invoke the corresponding hooking function

Example from Linux:

```
Interceptor.attach(Process.getModuleByName(libdl).getExportByName(dlopen), {
    onEnter: function (args) {
        this.moduleName = args[0].readCString()  // Library path
    },
    onLeave: function (retval: any) {
        // Check against module_library_mapping patterns
        // If matched, execute hooking function
    }
})
```

**Sources:** [agent/linux/linux_agent.ts:30-71](), [agent/windows/windows_agent.ts:29-67](), [agent/macos/macos_agent.ts:25-64](), [agent/ios/ios_agent.ts:25-49]()

## SSL/TLS Library Support by Platform

The following matrix shows which SSL/TLS libraries are supported on each platform. For detailed information about each library's implementation, see [SSL/TLS Library Support](#5).

| Library | Linux | Windows | macOS | Android | iOS |
|---------|-------|---------|-------|---------|-----|
| **OpenSSL** | Full | R/W | Keys | Full | Keys |
| **BoringSSL** | Full | R/W | Keys | Full | Keys |
| **NSS** | Full | R/W | - | Full | - |
| **GnuTLS** | R/W | R/W | - | Full | - |
| **WolfSSL** | R/W | R/W | - | Full | - |
| **mbedTLS** | R/W | R/W | - | R/W | - |
| **Schannel** | - | Full (LSASS) | - | - | - |
| **Conscrypt** | - | - | - | Full | - |
| **S2N-TLS** | Full | - | - | Full | - |
| **Rustls** | Keys | - | - | Keys | - |
| **Go TLS** | Full | Full | Full | Full | Full |
| **Cronet** | Full | Full | Keys | Full | Experimental |
| **Flutter** | - | - | - | Full | Keys |

**Legend:**
- **Full** = Complete key extraction and plaintext traffic interception
- **R/W** = Read/write traffic hooks (may not include key extraction)
- **Keys** = Key extraction only (keylog)
- **-** = Not implemented or not applicable

**Sources:** [docs/libraries/index.md:6-32](), [agent/linux/linux_agent.ts:86-100](), [agent/windows/windows_agent.ts:80-90](), [agent/macos/macos_agent.ts:81-86](), [agent/ios/ios_agent.ts:66-69]()

## Socket Library Integration

Each platform uses different socket APIs for network operations. friTap must hook the appropriate socket library to extract connection metadata (IP addresses, ports) for correlating SSL/TLS traffic with network connections.

### Socket Library Exports

```mermaid
graph TB
    subgraph "Linux & Android"
        LinuxSocket["socket_library = 'libc'<br/>agent/linux/linux_agent.ts:18"]
        LinuxFuncs["Functions:<br/>socket()<br/>getpeername()<br/>getsockname()<br/>recv()/send()"]
        LinuxSocket --> LinuxFuncs
    end
    
    subgraph "Windows"
        WinSocket["socket_library = 'WS2_32.dll'<br/>agent/windows/windows_agent.ts:18"]
        WinFuncs["Functions:<br/>socket()<br/>getpeername()<br/>getsockname()<br/>recv()/send()"]
        WinSocket --> WinFuncs
    end
    
    subgraph "macOS & iOS"
        DarwinSocket["socket_library = 'libSystem.B.dylib'<br/>agent/macos/macos_agent.ts:12"]
        DarwinFuncs["Functions:<br/>socket()<br/>getpeername()<br/>getsockname()<br/>recv()/send()"]
        DarwinSocket --> DarwinFuncs
    end
```

**Sources:** [agent/linux/linux_agent.ts:18](), [agent/windows/windows_agent.ts:18](), [agent/macos/macos_agent.ts:12](), [agent/ios/ios_agent.ts:12]()

The `socket_library` constant exported by each platform agent informs the socket hooking logic where to find socket-related functions. This is critical for:
- Extracting source/destination IP addresses and ports
- Correlating decrypted SSL/TLS data with network connections
- Generating accurate PCAP files with proper TCP/IP headers

## Platform Limitations and Considerations

### macOS and iOS Limitations

**Critical limitation:** Apple's native SSL/TLS implementations (SecureTransport and Network.framework) are **not supported**. This means:

- Most native Apple applications cannot be analyzed (Safari, Mail, Messages, etc.)
- Only applications using BoringSSL (Chrome, Chromium-based browsers) or bundled OpenSSL (Python) can be analyzed
- Only **keylog extraction** is available - no plaintext traffic interception
- Socket file descriptor information is often unavailable

**Workaround:** Use `--enable_default_fd` flag to enable default socket correlation behavior.

**Sources:** [docs/platforms/macos.md:1-7](), [docs/platforms/ios.md:1-7]()

### Windows Schannel and LSASS

**Architectural requirement:** Windows applications using Schannel (native Windows SSL/TLS) store TLS secrets in `lsass.exe` due to key isolation security features. This requires:

- Administrator privileges to hook `lsass.exe`
- friTap automatically hooks both target application and LSASS (enabled by default)
- Use `--no-lsass` flag to disable LSASS hooking (for non-Schannel applications)

**Security considerations:**
- Antivirus software may block LSASS access
- Protected Process Light (PPL) may prevent hooking on some systems
- EDR solutions typically monitor LSASS access

**Sources:** [agent/windows/windows_agent.ts:96-106](), [docs/platforms/windows.md:155-286]()

### Android Complexity

**Multi-layer architecture:** Android requires hooking at multiple levels:

1. **Java layer** - Javax.net.ssl APIs, Conscrypt provider
2. **Native layer** - NDK-based SSL libraries (BoringSSL, OpenSSL)
3. **Special handling** - Flutter, Cronet, OkHttp frameworks

**Requirements:**
- Root access on device
- frida-server running as root
- ADB connection (USB or network)

**Sources:** [docs/platforms/android.md]()

### Platform-Specific File Path Filtering

Some platform agents support optional path filtering (third element in `module_library_mapping` tuples) to distinguish between libraries with similar names:

```typescript
[/.*libssl.*\.so/, invokeHookingFunction(ssl_python_execute), "python"]
```

This pattern matches `libssl*.so` files but **only** if the module's full path contains "python", enabling special handling for Python's bundled OpenSSL on Linux, Windows, and macOS.

**Sources:** [agent/linux/linux_agent.ts:39-53](), [agent/windows/windows_agent.ts:39-53](), [agent/macos/macos_agent.ts:34-48]()

## Summary

friTap's platform support architecture provides:

1. **Automatic platform detection** using `Process.platform` and framework checks
2. **Platform-specific loaders** that configure library patterns and hooking logic
3. **Dual-phase hooking** - static enumeration plus dynamic loader interception
4. **Socket library abstraction** for network metadata extraction
5. **Platform-appropriate SSL/TLS library coverage** based on ecosystem characteristics

The most comprehensive support is available on **Linux** and **Android**, with full key extraction and plaintext traffic interception. **Windows** provides full support but requires LSASS hooking for native applications. **macOS** and **iOS** are limited to keylog extraction for BoringSSL-based applications due to lack of SecureTransport support.

For platform-specific setup instructions, usage examples, and troubleshooting, refer to the detailed platform guides:
- [Linux Platform](#4.1)
- [Windows Platform](#4.2)
- [Android Platform](#4.3)
- [iOS and macOS Platforms](#4.4)

---

# Page: Linux Platform

# Linux Platform

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/ios/ios_agent.ts](agent/ios/ios_agent.ts)
- [agent/linux/linux_agent.ts](agent/linux/linux_agent.ts)
- [agent/macos/macos_agent.ts](agent/macos/macos_agent.ts)
- [agent/windows/windows_agent.ts](agent/windows/windows_agent.ts)
- [docs/libraries/index.md](docs/libraries/index.md)
- [docs/platforms/index.md](docs/platforms/index.md)
- [docs/platforms/ios.md](docs/platforms/ios.md)
- [docs/platforms/macos.md](docs/platforms/macos.md)
- [docs/platforms/windows.md](docs/platforms/windows.md)

</details>



## Purpose and Scope

This document describes the Linux-specific implementation of friTap's Frida agent, covering dynamic library interception, SSL/TLS library detection, and hooking strategies unique to Linux systems. The Linux platform agent provides comprehensive support for SSL/TLS traffic analysis on Linux, including both key extraction and plaintext traffic interception.

For Windows-specific features (Schannel, LSASS hooking), see [Windows Platform](#4.2). For Android-specific features (Java hooks, ADB integration), see [Android Platform](#4.3). For details on specific SSL/TLS library implementations, see [SSL/TLS Library Support](#5).

## Linux Agent Architecture

The Linux agent is implemented in [agent/linux/linux_agent.ts]() and serves as the platform-specific loader that detects and hooks SSL/TLS libraries on Linux systems.

### Agent Entry Point

```mermaid
graph TB
    LoadAgent["load_linux_hooking_agent()<br/>[linux_agent.ts:85]"]
    ModuleMapping["module_library_mapping<br/>Platform: 'linux'"]
    StaticHook["hook_Linux_SSL_Libs()<br/>[linux_agent.ts:80-82]"]
    DynamicHook["hook_Linux_Dynamic_Loader()<br/>[linux_agent.ts:20-78]"]
    
    SSLLoader["ssl_library_loader()<br/>[shared_functions.ts]"]
    DlopenIntercept["Interceptor.attach(dlopen)<br/>libdl*.so"]
    
    LibraryHandlers["Library-Specific Handlers"]
    OpenSSL["boring_execute<br/>[openssl_boringssl_linux.js]"]
    GnuTLS["gnutls_execute<br/>[gnutls_linux.js]"]
    NSS["nss_execute<br/>[nss_linux.js]"]
    WolfSSL["wolfssl_execute<br/>[wolfssl_linux.js]"]
    Others["mbedTLS, S2N, Rustls, Go, etc."]
    
    LoadAgent --> ModuleMapping
    ModuleMapping --> StaticHook
    ModuleMapping --> DynamicHook
    
    StaticHook --> SSLLoader
    DynamicHook --> DlopenIntercept
    
    SSLLoader --> LibraryHandlers
    DlopenIntercept --> LibraryHandlers
    
    LibraryHandlers --> OpenSSL
    LibraryHandlers --> GnuTLS
    LibraryHandlers --> NSS
    LibraryHandlers --> WolfSSL
    LibraryHandlers --> Others
    
    style LoadAgent fill:#f9f9f9,stroke:#333,stroke-width:2px
    style DlopenIntercept fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Key Functions:**

- **`load_linux_hooking_agent()`** [agent/linux/linux_agent.ts:85-104](): Main entry point that initializes the Linux platform agent
- **`hook_Linux_SSL_Libs()`** [agent/linux/linux_agent.ts:80-82](): Performs static enumeration of loaded modules
- **`hook_Linux_Dynamic_Loader()`** [agent/linux/linux_agent.ts:20-78](): Hooks `dlopen` to intercept dynamically loaded libraries

**Sources:** [agent/linux/linux_agent.ts:1-104]()

## Dynamic Library Loading Interception

Linux uses the dynamic linker (`libdl*.so`) to load shared libraries at runtime. friTap intercepts the `dlopen` function to hook SSL/TLS libraries as they are loaded.

### dlopen Hooking Mechanism

```mermaid
sequenceDiagram
    participant App as "Target Application"
    participant Libdl as "libdl*.so<br/>dlopen()"
    participant LinuxAgent as "hook_Linux_Dynamic_Loader()"
    participant Mapping as "module_library_mapping['linux']"
    participant Handler as "Library Handler<br/>(e.g., boring_execute)"
    
    App->>Libdl: dlopen("libssl.so.1.1", ...)
    activate Libdl
    
    Note over LinuxAgent: Interceptor.attach() on dlopen
    LinuxAgent->>LinuxAgent: onEnter: capture args[0]<br/>(moduleName)
    
    Libdl-->>LinuxAgent: onLeave: library loaded
    
    LinuxAgent->>LinuxAgent: this.moduleName = "libssl.so.1.1"
    
    loop For each regex in mapping
        LinuxAgent->>Mapping: Check if /.*libssl\.so/.test(moduleName)
        Mapping-->>LinuxAgent: Match found
        
        alt Has optional path condition
            LinuxAgent->>LinuxAgent: Process.getModuleByName()
            LinuxAgent->>LinuxAgent: Check mod.path.includes(optionalPath)
        end
        
        LinuxAgent->>Handler: func(moduleName, is_base_hook=false)
        Handler-->>LinuxAgent: Hooks installed
        
        LinuxAgent->>LinuxAgent: log("libssl.so.1.1 was loaded & will be hooked")
    end
    
    deactivate Libdl
```

**Implementation Details:**

The `dlopen` hook is established in [agent/linux/linux_agent.ts:30-71](). The key steps are:

1. **Find Dynamic Loader**: Uses regex `/.*libdl.*\.so/` to locate the dynamic linker module [agent/linux/linux_agent.ts:22-26]()
2. **Attach Interceptor**: Hooks `dlopen` function using `Interceptor.attach()` [agent/linux/linux_agent.ts:30]()
3. **Capture Module Name**: In `onEnter`, reads the first argument (library path) as a string [agent/linux/linux_agent.ts:31-33]()
4. **Match and Hook**: In `onLeave`, iterates through `module_library_mapping['linux']` to find matching libraries [agent/linux/linux_agent.ts:36-64]()
5. **Optional Path Filter**: Supports additional path filtering for disambiguation (e.g., Python-specific OpenSSL) [agent/linux/linux_agent.ts:44-53]()

**Sources:** [agent/linux/linux_agent.ts:20-78]()

## SSL/TLS Library Support

The Linux agent supports a comprehensive set of SSL/TLS libraries through the `module_library_mapping` structure.

### Supported Libraries and Detection Patterns

| Library | Regex Pattern | Handler Function | Special Handling |
|---------|---------------|------------------|------------------|
| **OpenSSL/BoringSSL** | `/.*libssl_sb.so/` | `boring_execute` | - |
| **OpenSSL (standard)** | `/.*libssl\.so/` | `boring_execute` | - |
| **Python OpenSSL** | `/.*libssl.*\.so/` + `"python"` path | `ssl_python_execute` | Path-based filter |
| **Cronet** | `/.*cronet.*\.so/` | `cronet_execute` | Pattern-based hooking |
| **GnuTLS** | `/.*libgnutls\.so/` | `gnutls_execute` | - |
| **WolfSSL** | `/.*libwolfssl\.so/` | `wolfssl_execute` | - |
| **NSS** | `/.*libnspr[0-9]?\.so/` | `nss_execute` | - |
| **mbedTLS** | `/libmbedtls\.so.*/` | `mbedTLS_execute` | - |
| **MatrixSSL** | `/libssl_s.a/` | `matrixSSL_execute` | Statically linked |
| **S2N-TLS** | `/.*libs2n.so/` | `s2ntls_execute` | - |
| **Rustls** | `/.*rustls.*/` | `rustls_execute` | Pattern-based |
| **Go TLS** | `/.*\.go.so$/` | `gotls_execute` | Go shared objects |
| **Go TLS (binary)** | `/.*go[0-9.]+$/` | `gotls_execute` | Go versioned binaries |

**Module Library Mapping Structure:**

```mermaid
graph LR
    Mapping["module_library_mapping['linux']<br/>[linux_agent.ts:86-100]"]
    
    subgraph "Array<[RegExp, Function, string?]>"
        Entry1["[/.*libssl_sb.so/, boring_execute]"]
        Entry2["[/.*libssl\.so/, boring_execute]"]
        Entry3["[/.*libssl.*\.so/, ssl_python_execute, 'python']"]
        Entry4["[/.*cronet.*\.so/, cronet_execute]"]
        Entry5["[/.*libgnutls\.so/, gnutls_execute]"]
        Entry6["[...]"]
    end
    
    Mapping --> Entry1
    Mapping --> Entry2
    Mapping --> Entry3
    Mapping --> Entry4
    Mapping --> Entry5
    Mapping --> Entry6
    
    Entry3 -.->|Optional Path| PathFilter["Path must contain 'python'<br/>[linux_agent.ts:44-53]"]
```

The mapping is defined in [agent/linux/linux_agent.ts:86-100]() as an array of tuples. Each tuple contains:
- **Index 0**: Regular expression to match module names
- **Index 1**: Handler function wrapped by `invokeHookingFunction()`
- **Index 2** (optional): Path substring for additional filtering

**Python-Specific OpenSSL Handling:**

Python applications often bundle their own OpenSSL. To distinguish these from system OpenSSL, the mapping includes a path-based filter [agent/linux/linux_agent.ts:89]():

```typescript
[/.*libssl.*\.so/, invokeHookingFunction(ssl_python_execute), "python"]
```

This ensures that only OpenSSL libraries in paths containing `"python"` are handled by `ssl_python_execute`.

**Sources:** [agent/linux/linux_agent.ts:86-100]()

## Module Detection Strategy

friTap employs a two-phase module detection strategy on Linux to ensure comprehensive coverage:

### Two-Phase Detection Architecture

```mermaid
graph TB
    Start["Agent Initialization"]
    
    subgraph "Phase 1: Static Detection"
        GetModules["getModuleNames()<br/>Process.enumerateModules()"]
        StaticScan["hook_Linux_SSL_Libs()<br/>[linux_agent.ts:80-82]"]
        SSLLoader["ssl_library_loader()<br/>[shared_functions.ts]"]
        AlreadyLoaded["Already Loaded Modules"]
    end
    
    subgraph "Phase 2: Dynamic Detection"
        DlopenHook["hook_Linux_Dynamic_Loader()<br/>[linux_agent.ts:20-78]"]
        DlopenIntercept["Interceptor.attach(dlopen)"]
        FutureLoads["Future Module Loads"]
    end
    
    Start --> GetModules
    GetModules --> StaticScan
    StaticScan --> SSLLoader
    SSLLoader --> AlreadyLoaded
    
    Start --> DlopenHook
    DlopenHook --> DlopenIntercept
    DlopenIntercept --> FutureLoads
    
    AlreadyLoaded --> Complete["Complete Coverage"]
    FutureLoads --> Complete
    
    style StaticScan fill:#f9f9f9,stroke:#333,stroke-width:2px
    style DlopenHook fill:#f9f9f9,stroke:#333,stroke-width:2px
```

### Phase 1: Static Module Enumeration

Executed by `hook_Linux_SSL_Libs()` [agent/linux/linux_agent.ts:80-82](), this phase:

1. Calls `getModuleNames()` to enumerate all currently loaded modules [agent/linux/linux_agent.ts:16]()
2. Invokes `ssl_library_loader()` from [agent/shared/shared_functions.ts]() to iterate through modules
3. Matches module names against patterns in `module_library_mapping['linux']`
4. Immediately hooks any matching SSL/TLS libraries

This phase is executed with `is_base_hook=true` [agent/linux/linux_agent.ts:102](), indicating these are statically detected libraries.

### Phase 2: Dynamic Module Interception

Executed by `hook_Linux_Dynamic_Loader()` [agent/linux/linux_agent.ts:20-78](), this phase:

1. Hooks the `dlopen` function in `libdl*.so` [agent/linux/linux_agent.ts:30]()
2. Captures library names as they are dynamically loaded [agent/linux/linux_agent.ts:32]()
3. Applies the same pattern matching logic in the `onLeave` callback [agent/linux/linux_agent.ts:34-68]()
4. Hooks newly loaded SSL/TLS libraries

This phase is executed with `is_base_hook=false` [agent/linux/linux_agent.ts:103](), distinguishing dynamically loaded libraries.

**Why Two Phases?**

- **Static Detection**: Catches libraries loaded before friTap starts (e.g., preloaded system libraries)
- **Dynamic Detection**: Catches lazy-loaded libraries (e.g., loaded on first SSL connection, plugin systems)

**Sources:** [agent/linux/linux_agent.ts:16](), [agent/linux/linux_agent.ts:80-82](), [agent/linux/linux_agent.ts:20-78](), [agent/linux/linux_agent.ts:102-103]()

## Socket Library Integration

Unlike Windows (which uses `WS2_32.dll`) or macOS (which uses `libSystem.B.dylib`), Linux uses the standard C library for socket operations.

### Socket Library Definition

```typescript
export const socket_library = "libc"
```

Defined in [agent/linux/linux_agent.ts:18](), this constant is used by SSL/TLS library handlers to locate socket functions for extracting connection metadata (IP addresses, ports).

**Common Socket Functions Hooked:**

- `getsockname()` - Retrieves local socket address
- `getpeername()` - Retrieves remote socket address
- `recv()`, `send()` - Socket I/O operations

These functions are typically resolved from `libc.so.6` or similar variants on Linux systems.

**Sources:** [agent/linux/linux_agent.ts:18]()

## Implementation Details

### Module Name Retrieval

```typescript
var moduleNames: Array<string> = getModuleNames()
```

[agent/linux/linux_agent.ts:16]() - Retrieves all loaded module names at agent initialization for static scanning.

### Dynamic Loader Location

```typescript
const regex_libdl = /.*libdl.*\.so/
const libdl = moduleNames.find(element => element.match(regex_libdl))
```

[agent/linux/linux_agent.ts:22-23]() - Locates the dynamic linker library using a regex pattern. Throws an error if not found.

### dlopen Hook Installation

```typescript
Interceptor.attach(Process.getModuleByName(libdl).getExportByName(dlopen), {
    onEnter: function (args) {
        this.moduleName = args[0].readCString()
    },
    onLeave: function (retval: any) {
        if (this.moduleName != undefined) {
            // Pattern matching logic
        }
    }
})
```

[agent/linux/linux_agent.ts:30-71]() - Hooks the `dlopen` export from the dynamic linker module.

### Pattern Matching with Optional Path Filtering

```typescript
for (let map of module_library_mapping[plattform_name]) {
    let regex = map[0]
    let func = map[1]
    let optionalPath = map[2]; // Optional path for module matching
    
    if (regex.test(this.moduleName)) {
        // If path condition exists, try to retrieve module and check path
        if (optionalPath) {
            try {
                const mod = Process.getModuleByName(this.moduleName);
                if (!mod.path.toLowerCase().includes(optionalPath.toLowerCase())) {
                    continue;
                }
            } catch (_) {
                continue; // Module not yet loaded or not found
            }
        }
        
        log(`${this.moduleName} was loaded & will be hooked on Linux!`)
        func(this.moduleName, is_base_hook)
    }
}
```

[agent/linux/linux_agent.ts:36-64]() - Iterates through the module mapping, applying regex tests and optional path filters before invoking handlers.

**Sources:** [agent/linux/linux_agent.ts:16](), [agent/linux/linux_agent.ts:22-23](), [agent/linux/linux_agent.ts:30-71](), [agent/linux/linux_agent.ts:36-64]()

## Library-Specific Handlers

Each supported SSL/TLS library has a dedicated handler module in [agent/linux/]():

### Handler Imports

```mermaid
graph LR
    LinuxAgent["linux_agent.ts"]
    
    subgraph "Library Handlers"
        GnuTLS["gnutls_linux.js<br/>gnutls_execute"]
        WolfSSL["wolfssl_linux.js<br/>wolfssl_execute"]
        NSS["nss_linux.js<br/>nss_execute"]
        MbedTLS["mbedTLS_linux.js<br/>mbedTLS_execute"]
        OpenSSL["openssl_boringssl_linux.js<br/>boring_execute, ssl_python_execute"]
        MatrixSSL["matrixssl_linux.js<br/>matrixSSL_execute"]
        S2NTLS["s2ntls_linux.js<br/>s2ntls_execute"]
        Cronet["cronet_linux.js<br/>cronet_execute"]
        Rustls["rustls_linux.js<br/>rustls_execute"]
        GoTLS["gotls_linux.js<br/>gotls_execute"]
    end
    
    LinuxAgent -->|import| GnuTLS
    LinuxAgent -->|import| WolfSSL
    LinuxAgent -->|import| NSS
    LinuxAgent -->|import| MbedTLS
    LinuxAgent -->|import| OpenSSL
    LinuxAgent -->|import| MatrixSSL
    LinuxAgent -->|import| S2NTLS
    LinuxAgent -->|import| Cronet
    LinuxAgent -->|import| Rustls
    LinuxAgent -->|import| GoTLS
```

Imported in [agent/linux/linux_agent.ts:4-13]():

- **`gnutls_execute`** - GnuTLS library hooks
- **`wolfssl_execute`** - WolfSSL library hooks
- **`nss_execute`** - Mozilla NSS library hooks
- **`mbedTLS_execute`** - ARM mbedTLS library hooks
- **`boring_execute`** - OpenSSL/BoringSSL standard hooks
- **`ssl_python_execute`** - Python-specific OpenSSL hooks
- **`matrixSSL_execute`** - MatrixSSL library hooks
- **`s2ntls_execute`** - AWS S2N-TLS library hooks
- **`cronet_execute`** - Chromium Cronet library hooks
- **`rustls_execute`** - Rust TLS library hooks
- **`gotls_execute`** - Go TLS library hooks

For detailed information on specific library implementations, see [SSL/TLS Library Support](#5).

**Sources:** [agent/linux/linux_agent.ts:4-13]()

## Usage Examples

### Basic SSL/TLS Analysis

```bash
# Analyze curl with OpenSSL
sudo fritap -k keys.log --pcap traffic.pcap curl https://httpbin.org/get

# Analyze Firefox (NSS)
sudo fritap -k firefox_keys.log firefox

# Analyze wget (GnuTLS)
sudo fritap -k wget_keys.log wget https://example.com
```

### Attach to Running Process

```bash
# Find process ID
ps aux | grep nginx

# Attach by PID
sudo fritap -k nginx_keys.log --pcap nginx_traffic.pcap 12345

# Attach by process name
sudo fritap -k nginx_keys.log nginx
```

### Spawn Mode (Start Fresh)

```bash
# Spawn application under friTap control
sudo fritap -s -k keys.log --pcap traffic.pcap /usr/bin/application

# Capture initialization traffic
sudo fritap -s -k init_keys.log python3 script.py
```

### Debug Library Detection

```bash
# Verbose output
sudo fritap -v -k keys.log application

# Debug output (shows module detection)
sudo fritap -do -v application

# List detected SSL libraries
sudo fritap --list-libraries application
```

### Pattern-Based Hooking

```bash
# Use custom patterns for stripped libraries
sudo fritap --patterns linux_patterns.json -k keys.log ./stripped_app

# Use BoringSecretHunter-generated patterns
sudo fritap --patterns boringssl_patterns.json -k keys.log chrome
```

## Platform-Specific Considerations

### Root/Sudo Privileges

Linux requires elevated privileges for:
- **Packet capture**: Accessing network interfaces
- **Process attachment**: Attaching to processes owned by other users
- **BPF operations**: Berkeley Packet Filter for traffic capture

```bash
# Always use sudo
sudo fritap -k keys.log application

# Alternative: Grant capabilities (CAP_SYS_PTRACE, CAP_NET_RAW)
sudo setcap cap_sys_ptrace,cap_net_raw+ep $(which fritap)
```

### SELinux and AppArmor

Security frameworks may block Frida operations:

```bash
# Check SELinux status
getenforce

# Temporarily set to permissive (testing only)
sudo setenforce 0

# Check AppArmor status
sudo aa-status

# Disable AppArmor profile (testing only)
sudo aa-complain /path/to/application
```

### Container and Namespace Support

friTap can analyze applications in containers:

```bash
# Docker container
docker ps  # Find container ID
sudo fritap -k keys.log --pid $(docker inspect -f '{{.State.Pid}}' container_id)

# LXC container
sudo fritap -k keys.log --pid $(lxc-info -n container_name -p)

# Namespace-isolated process
sudo nsenter -t <pid> -a fritap -k keys.log application
```

### Library Path Variations

Linux distributions vary in library naming and paths:

| Distribution | OpenSSL Path | GnuTLS Path |
|--------------|--------------|-------------|
| **Ubuntu/Debian** | `/lib/x86_64-linux-gnu/libssl.so.1.1` | `/usr/lib/x86_64-linux-gnu/libgnutls.so.30` |
| **RHEL/CentOS** | `/lib64/libssl.so.1.1` | `/lib64/libgnutls.so.3` |
| **Arch Linux** | `/usr/lib/libssl.so.1.1` | `/usr/lib/libgnutls.so.30` |
| **Alpine** | `/lib/libssl.so.1.1` | `/usr/lib/libgnutls.so` |

The regex patterns in `module_library_mapping` are designed to match these variations automatically.

### System vs. Bundled Libraries

Applications may bundle their own SSL/TLS libraries:

```bash
# Check library dependencies
ldd /usr/bin/application | grep ssl

# Find bundled libraries
find /opt/application -name "libssl*.so"

# System-wide libraries
ldconfig -p | grep libssl
```

friTap handles both system and bundled libraries through its dynamic loader hooking mechanism.

**Sources:** General Linux platform knowledge

---

# Page: Windows Platform

# Windows Platform

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/ios/ios_agent.ts](agent/ios/ios_agent.ts)
- [agent/linux/linux_agent.ts](agent/linux/linux_agent.ts)
- [agent/macos/macos_agent.ts](agent/macos/macos_agent.ts)
- [agent/windows/sspi.ts](agent/windows/sspi.ts)
- [agent/windows/windows_agent.ts](agent/windows/windows_agent.ts)
- [create_legacy_agent/package.json](create_legacy_agent/package.json)
- [create_standalone_release/__init__.py](create_standalone_release/__init__.py)
- [create_standalone_release/android.py](create_standalone_release/android.py)
- [create_standalone_release/createRelease.py](create_standalone_release/createRelease.py)
- [create_standalone_release/friTap_release_template.py](create_standalone_release/friTap_release_template.py)
- [create_standalone_release/pcap.py](create_standalone_release/pcap.py)
- [docs/libraries/index.md](docs/libraries/index.md)
- [docs/platforms/index.md](docs/platforms/index.md)
- [docs/platforms/ios.md](docs/platforms/ios.md)
- [docs/platforms/macos.md](docs/platforms/macos.md)
- [docs/platforms/windows.md](docs/platforms/windows.md)
- [friTap/__init__.py](friTap/__init__.py)
- [friTap/_ssl_log_legacy.js](friTap/_ssl_log_legacy.js)

</details>



## Purpose and Scope

This page documents friTap's Windows-specific implementation, covering the unique dual-hooking architecture required for Windows TLS interception. The Windows platform requires special handling due to key isolation in the LSASS (Local Security Authority Subsystem Service) process, which stores all Schannel TLS secrets separately from application processes.

This page covers:
- Windows TLS architecture and the role of LSASS.EXE
- The `load_windows_hooking_agent()` and `load_windows_lsass_agent()` functions
- Schannel/SSPI hooking via ncrypt.dll functions
- LoadLibraryExW dynamic loader interception
- When to use the `--no-lsass` flag

For general platform comparison, see [Platform Support](#4). For Schannel library details, see [Platform-Specific Libraries](#5.2).

---

## Windows TLS Architecture

### Key Isolation Model

Windows implements a unique security architecture where TLS cryptographic operations are isolated in the LSASS process. Unlike Linux or macOS where applications directly handle TLS keys, Windows uses a centralized approach:

```mermaid
graph TB
    App["Application Process<br/>(e.g., Edge, PowerShell)"]
    SSPI["sspicli.dll / secur32.dll<br/>SSPI Interface"]
    ALPC["ALPC<br/>(Async Local Procedure Call)"]
    LSASS["LSASS.EXE Process"]
    Schannel["schannel.dll<br/>TLS Implementation"]
    NCrypt["ncrypt.dll<br/>CNG Functions"]
    
    App -->|"InitializeSecurityContext()<br/>EncryptMessage()<br/>DecryptMessage()"| SSPI
    SSPI -->|"Cross-process RPC"| ALPC
    ALPC --> LSASS
    LSASS --> Schannel
    Schannel --> NCrypt
    
    NCrypt -.->|"TLS 1.2 Keys"| MasterKey["SslGenerateMasterKey()<br/>SslImportMasterKey()"]
    NCrypt -.->|"TLS 1.3 Keys"| TrafficKey["SslExpandTrafficKeys()<br/>SslExpandExporterMasterKey()"]
    NCrypt -.->|"Client Random"| HashHS["SslHashHandshake()"]
    
    style LSASS fill:#f9f9f9,stroke:#333,stroke-width:2px
    style NCrypt fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Key Architectural Points:**

| Component | Role | Key Functions |
|-----------|------|---------------|
| **sspicli.dll** | User-mode SSPI interface | `EncryptMessage()`, `DecryptMessage()` |
| **LSASS.EXE** | Security subsystem process | Hosts all TLS key material |
| **schannel.dll** | TLS protocol implementation | Lives inside LSASS process |
| **ncrypt.dll** | CNG (Cryptography Next Generation) | `SslGenerateMasterKey()`, `SslExpandTrafficKeys()` |
| **ALPC** | Inter-process communication | Connects applications to LSASS |

**Why LSASS Hooking is Required:**

1. **Application processes never see TLS secrets** - Keys remain in LSASS memory
2. **All Schannel traffic flows through LSASS** - Single interception point
3. **Key isolation prevents direct memory access** - Must hook LSASS functions

Sources: [agent/windows/sspi.ts:1-352](), [docs/platforms/windows.md:155-191]()

---

## Windows Agent Implementation

### Agent Loading Flow

```mermaid
graph TB
    Entry["ssl_log.ts<br/>load_os_specific_agent()"]
    IsWindows{"isWindows()"}
    LoadAgent["load_windows_hooking_agent()"]
    LoadLSASS["load_windows_lsass_agent()"]
    
    Entry --> IsWindows
    IsWindows -->|"true"| LoadAgent
    LoadAgent -->|"Always executed"| HookSSL["hook_Windows_SSL_Libs()"]
    LoadAgent --> HookLoader["hook_Windows_Dynamic_Loader()"]
    
    LoadLSASS -->|"If experimental enabled"| HookLSASSLibs["hook_Windows_SSL_Libs()<br/>(LSASS context)"]
    LoadLSASS --> HookLSASSLoader["hook_Windows_Dynamic_Loader()<br/>(LSASS context)"]
    
    style LoadAgent fill:#f9f9f9,stroke:#333,stroke-width:2px
    style LoadLSASS fill:#f9f9f9,stroke:#333,stroke-width:2px
```

The Windows platform detection and agent loading follows this flow:

1. `isWindows()` checks `Process.platform` for Windows
2. `load_windows_hooking_agent()` initializes the application-level hooks
3. `load_windows_lsass_agent()` initializes LSASS-specific hooks (when enabled)

Sources: [agent/windows/windows_agent.ts:79-106]()

### Module Library Mapping

The `module_library_mapping` for Windows defines which libraries to hook and which functions to invoke:

```typescript
module_library_mapping[plattform_name] = [
    [/^(libssl|LIBSSL)-[0-9]+(_[0-9]+)?\.dll$/, invokeHookingFunction(boring_execute)], 
    [/^.*libssl.*\.dll$/, invokeHookingFunction(ssl_python_execute), "python"],
    [/^.*(wolfssl|WOLFSSL).*\.dll$/, invokeHookingFunction(wolfssl_execute)], 
    [/^.*(libgnutls|LIBGNUTLS)-[0-9]+\.dll$/, invokeHookingFunction(gnutls_execute)], 
    [/^(nspr|NSPR)[0-9]*\.dll/, invokeHookingFunction(nss_execute)], 
    [/(sspicli|SSPICLI|SspiCli)\.dll$/, invokeHookingFunction(sspi_execute)], 
    [/mbedTLS\.dll/, invokeHookingFunction(mbedTLS_execute)],
    [/^.*(cronet|CRONET).*\.dll/, invokeHookingFunction(cronet_execute)], 
    ["/matrixSSL\.dll", invokeHookingFunction(matrixSSL_execute)]
]
```

**Key Patterns:**

| Pattern | Library | Execute Function |
|---------|---------|------------------|
| `/(sspicli\|SSPICLI\|SspiCli)\.dll$/` | Schannel/SSPI | `sspi_execute()` |
| `/^(libssl\|LIBSSL)-[0-9]+(_[0-9]+)?\.dll$/` | OpenSSL/BoringSSL | `boring_execute()` |
| `/^.*libssl.*\.dll$/` with "python" path | Python OpenSSL | `ssl_python_execute()` |
| `/^(nspr\|NSPR)[0-9]*\.dll/` | NSS | `nss_execute()` |

The third parameter (optional path) enables filtering by module path, used for distinguishing Python's OpenSSL from system OpenSSL.

Sources: [agent/windows/windows_agent.ts:80-90](), [agent/windows/windows_agent.ts:98-101]()

---

## Dynamic Loader Hooking

### LoadLibraryExW Interception

Windows uses `LoadLibraryExW` in KERNELBASE.dll as its primary dynamic loader:

```mermaid
graph LR
    App["Application"]
    Resolver["ApiResolver<br/>'module'"]
    KERNELBASE["KERNELBASE.dll"]
    LoadLibExW["LoadLibraryExW"]
    
    App -->|"Load DLL"| LoadLibExW
    LoadLibExW --> KERNELBASE
    
    Resolver -->|"enumerateMatches()<br/>'exports:KERNELBASE.dll!*LoadLibraryExW'"| Hook["Interceptor.attach()"]
    Hook -.->|"onLeave"| CheckModule["Check moduleName<br/>against regex patterns"]
    CheckModule -.-> Execute["Execute matching<br/>hooking function"]
    
    style Hook fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Implementation Details:**

```typescript
function hook_Windows_Dynamic_Loader(module_library_mapping, is_base_hook): void {
    const resolver: ApiResolver = new ApiResolver('module')
    var loadLibraryExW = resolver.enumerateMatches("exports:KERNELBASE.dll!*LoadLibraryExW")
    
    Interceptor.attach(loadLibraryExW[0].address, {
        onLeave(retval: NativePointer) {
            let map = new ModuleMap();
            let moduleName = map.findName(retval)
            
            for (let map of module_library_mapping[plattform_name]) {
                let regex = new RegExp(map[0])
                let func = map[1]
                let optionalPath = map[2];
                
                if (regex.test(moduleName)) {
                    // Check optional path condition
                    if (optionalPath) {
                        const mod = Process.getModuleByName(this.moduleName);
                        if (!mod.path.toLowerCase().includes(optionalPath.toLowerCase())) {
                            continue;
                        }
                    }
                    
                    func(moduleName, is_base_hook)
                }
            }
        }
    })
}
```

**Key Differences from Linux:**

- Uses `ApiResolver` instead of direct `Module.getExportByName()`
- Hooks `LoadLibraryExW` instead of `dlopen`
- Uses `ModuleMap` to resolve loaded module names
- Located in KERNELBASE.dll instead of libdl.so

Sources: [agent/windows/windows_agent.ts:20-73]()

---

## Schannel/SSPI Hooking

### SSPI_Windows Class Architecture

The `SSPI_Windows` class implements Schannel interception for Windows native TLS:

```mermaid
graph TB
    Constructor["SSPI_Windows<br/>constructor()"]
    
    Constructor --> LibMapping["library_method_mapping"]
    LibMapping --> SSPI["sspicli.dll:<br/>DecryptMessage, EncryptMessage"]
    LibMapping --> NCrypt["ncrypt.dll:<br/>SslHashHandshake<br/>SslGenerateMasterKey<br/>SslImportMasterKey<br/>SslGenerateSessionKeys<br/>SslExpandTrafficKeys<br/>SslExpandExporterMasterKey"]
    LibMapping --> Socket["WS2_32.dll:<br/>getpeername, getsockname<br/>ntohs, ntohl"]
    
    Constructor --> ReadAddr["readAddresses()<br/>Resolve function pointers"]
    ReadAddr --> Addresses["this.addresses{}"]
    
    Constructor -->|"offsets != '{OFFSETS}'"| OffsetOverride["Apply manual offsets<br/>from offsets.json"]
    
    Execute["execute_hooks()"]
    Execute --> PlainRead["install_plaintext_read_hook()<br/>DecryptMessage"]
    Execute --> PlainWrite["install_plaintext_write_hook()<br/>EncryptMessage"]
    Execute --> TLSKeys["install_tls_keys_hook()<br/>ncrypt.dll functions"]
    
    style SSPI_Windows fill:#f9f9f9,stroke:#333,stroke-width:2px
    style NCrypt fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Constructor Initialization:**

The constructor sets up three groups of functions:

1. **SSPI Functions** - Plaintext data interception
2. **NCrypt Functions** - TLS key material (when `experimental` flag enabled)
3. **Socket Functions** - Network metadata extraction

| Function Group | DLL | Functions | Purpose |
|----------------|-----|-----------|---------|
| SSPI | sspicli.dll | `DecryptMessage`, `EncryptMessage` | Intercept plaintext |
| NCrypt (TLS 1.2) | ncrypt.dll | `SslGenerateMasterKey`, `SslImportMasterKey`, `SslGenerateSessionKeys` | Extract master secrets |
| NCrypt (TLS 1.3) | ncrypt.dll | `SslExpandTrafficKeys`, `SslExpandExporterMasterKey` | Extract traffic secrets |
| Handshake | ncrypt.dll | `SslHashHandshake` | Extract client random |
| Sockets | WS2_32.dll | `getpeername`, `getsockname`, `ntohs`, `ntohl` | Socket information |

Sources: [agent/windows/sspi.ts:28-74]()

### Plaintext Interception

**DecryptMessage Hook (SSL_read equivalent):**

```mermaid
graph LR
    App["Application calls<br/>DecryptMessage()"]
    OnEnter["onEnter:<br/>Save pMessage pointer"]
    OnLeave["onLeave:<br/>Parse SecBufferDesc"]
    
    App --> OnEnter
    OnEnter --> OnLeave
    OnLeave --> ParseBuffers["Read cBuffers count<br/>Read pBuffers array"]
    ParseBuffers --> Iterate["Iterate SecBuffer[]<br/>(16 bytes each)"]
    Iterate --> CheckType["Check BufferType == 1<br/>(SECBUFFER_DATA)"]
    CheckType --> Extract["Extract plaintext from<br/>pvBuffer pointer"]
    Extract --> Send["send() message<br/>contentType: 'datalog'"]
    
    style OnLeave fill:#f9f9f9,stroke:#333,stroke-width:2px
```

The Windows SSPI uses `SecBufferDesc` structures instead of simple buffers:

```c
typedef struct _SecBufferDesc {
    ULONG         ulVersion;
    ULONG         cBuffers;      // Count at offset +4
    PSecBuffer    pBuffers;      // Pointer at offset +8
} SecBufferDesc;

typedef struct _SecBuffer {
    ULONG cbBuffer;      // Size at offset +0
    ULONG BufferType;    // Type at offset +4
    PVOID pvBuffer;      // Data pointer at offset +8
} SecBuffer;             // Total size: 16 bytes
```

friTap parses these structures to extract plaintext:

```typescript
onLeave: function() {
    this.cBuffers = this.pMessage.add(4).readULong();
    this.pBuffers = this.pMessage.add(8).readPointer();
    
    for (let i = 0; i < this.cBuffers; i++) {
        var secBuffer = this.pBuffers.add(i * 16);
        var size = secBuffer.add(0).readULong();
        var type = secBuffer.add(4).readULong();
        var bufferPointer = secBuffer.add(8).readPointer();
        
        if (type == 1) {  // SECBUFFER_DATA
            var bytes = bufferPointer.readByteArray(size);
            send(message, bytes);
        }
    }
}
```

**Current Limitation:** Socket information is hardcoded with placeholder values (444, 222) and needs extraction from the actual connection context.

Sources: [agent/windows/sspi.ts:78-120](), [agent/windows/sspi.ts:122-162]()

### TLS Key Extraction

**TLS 1.2 Key Extraction:**

```mermaid
graph TB
    SslHashHS["SslHashHandshake()"]
    SslGenMK["SslGenerateMasterKey()"]
    SslImpMK["SslImportMasterKey()"]
    SslGenSK["SslGenerateSessionKeys()"]
    
    SslHashHS -->|"onEnter: Parse ClientHello"| ExtractCR["Extract client random<br/>from handshake buffer"]
    ExtractCR --> StoreCR["Store in client_randoms[threadId]"]
    
    SslGenMK -->|"onEnter: Save phMasterKey"| ParseParams["parse_parameter_list()<br/>Get client random"]
    SslGenMK -->|"onLeave"| ParseKey["parse_h_master_key()<br/>Extract 48-byte master key"]
    ParseKey --> KeylogMK["keylog('CLIENT_RANDOM ' +<br/>client_random + ' ' + master_key)"]
    
    SslImpMK -->|"Similar flow"| KeylogIMP["Export CLIENT_RANDOM<br/>master key"]
    
    SslGenSK -->|"hMasterKey parameter"| DirectKey["Direct master key access"]
    DirectKey --> KeylogSK["Export CLIENT_RANDOM<br/>master key"]
    
    style KeylogMK fill:#f9f9f9,stroke:#333,stroke-width:2px
    style KeylogIMP fill:#f9f9f9,stroke:#333,stroke-width:2px
    style KeylogSK fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**TLS 1.3 Key Extraction:**

```mermaid
graph TB
    ExpandTraffic["SslExpandTrafficKeys()"]
    ExpandExporter["SslExpandExporterMasterKey()"]
    
    ExpandTraffic -->|"onEnter: Save retkey1, retkey2"| CheckStage["Check stages[threadId]<br/>for handshake vs application"]
    CheckStage -->|"handshake stage"| HS["suffix = 'HANDSHAKE_TRAFFIC_SECRET'"]
    CheckStage -->|"application stage"| APP["suffix = 'TRAFFIC_SECRET_0'"]
    
    ExpandTraffic -->|"onLeave"| ExtractSecrets["get_secret_from_BDDD()<br/>Extract both keys"]
    ExtractSecrets --> SendClient["keylog('CLIENT_' + suffix)"]
    ExtractSecrets --> SendServer["keylog('SERVER_' + suffix)"]
    
    ExpandExporter -->|"onLeave"| ExtractExp["Extract 48-byte<br/>exporter secret"]
    ExtractExp --> SendExp["keylog('EXPORTER_SECRET')"]
    
    style ExtractSecrets fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Key Internal Functions:**

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `parse_h_master_key()` | Extract TLS 1.2 master key | Reads from NcryptSslKey structure at offset +0x10, then ssl5 structure at offset +28 |
| `parse_parameter_list()` | Extract client random from NCryptBufferDesc | Iterates buffers looking for type 20 (NCRYPTBUFFER_SSL_CLIENT_RANDOM) |
| `get_secret_from_BDDD()` | Extract TLS 1.3 secrets | Traverses nested structures: BDDD → 3lss → RUUU → YKSM → secret pointer |
| `buf2hex()` | Convert buffer to hex string | Maps Uint8Array to hex representation |

Sources: [agent/windows/sspi.ts:165-330]()

---

## LSASS Hooking Implementation

### LSASS Agent Loading

When `experimental` mode is enabled, friTap also loads hooks into the LSASS.EXE process:

```typescript
export function load_windows_lsass_agent() {
    devlog("Loading Windows LSASS agent...");
    module_library_mapping[plattform_name] = [
        [/ncrypt*\.dll/, invokeHookingFunction(lsass_execute)], 
        [/(sspicli|SSPICLI|SspiCli)\.dll$/, invokeHookingFunction(sspi_execute)]
    ]
    
    hook_Windows_SSL_Libs(module_library_mapping, true);
    hook_Windows_Dynamic_Loader(module_library_mapping, false);
}
```

**LSASS Module Patterns:**

| Pattern | Target | Purpose |
|---------|--------|---------|
| `/ncrypt*\.dll/` | ncrypt.dll | Direct hooking of CNG key generation functions |
| `/(sspicli\|SSPICLI\|SspiCli)\.dll$/` | sspicli.dll | SSPI interface in LSASS context |

The LSASS agent uses the same `sspi_execute()` function but runs in the LSASS process space, allowing direct access to key material.

Sources: [agent/windows/windows_agent.ts:96-106]()

### Dual-Hooking Architecture

```mermaid
graph TB
    subgraph "friTap Python Host"
        PythonMain["SSL_Logger<br/>start_fritap_session()"]
    end
    
    subgraph "Target Application Process"
        TargetApp["Application<br/>(e.g., Edge)"]
        AppAgent["Windows Agent<br/>load_windows_hooking_agent()"]
        
        TargetApp --> SSPIAPI["sspicli.dll API calls"]
        AppAgent -->|"Hook"| SSPIAPI
        AppAgent -->|"Hook"| OpenSSLApp["OpenSSL/BoringSSL<br/>(if bundled)"]
        
        SSPIAPI -.->|"ALPC"| LSASSProc
    end
    
    subgraph "LSASS.EXE Process"
        LSASSProc["LSASS.EXE"]
        LSASSAgent["LSASS Agent<br/>load_windows_lsass_agent()"]
        
        LSASSProc --> Schannel["schannel.dll"]
        Schannel --> NCryptDLL["ncrypt.dll"]
        
        LSASSAgent -->|"Hook"| NCryptDLL
        NCryptDLL --> KeyFuncs["SslGenerateMasterKey()<br/>SslExpandTrafficKeys()"]
    end
    
    AppAgent -.->|"Messages"| PythonMain
    LSASSAgent -.->|"Messages"| PythonMain
    
    style AppAgent fill:#f9f9f9,stroke:#333,stroke-width:2px
    style LSASSAgent fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Why Dual-Hooking:**

1. **Application hooks** capture OpenSSL/BoringSSL traffic (non-Schannel apps)
2. **LSASS hooks** capture Schannel key material (Windows native TLS)
3. **Both can run simultaneously** for comprehensive coverage

Sources: [agent/windows/windows_agent.ts:79-106]()

---

## Socket Library Integration

Windows uses WS2_32.dll for socket operations:

```typescript
export const socket_library = "WS2_32.dll";
```

The SSPI_Windows constructor includes socket functions in its library mapping:

```typescript
this.library_method_mapping[`*${socket_library}*`] = [
    "getpeername", 
    "getsockname", 
    "ntohs", 
    "ntohl"
]
```

**Socket Functions:**

| Function | Purpose | Return Value |
|----------|---------|--------------|
| `getpeername()` | Get remote peer address | sockaddr structure |
| `getsockname()` | Get local socket address | sockaddr structure |
| `ntohs()` | Network to host byte order (short) | Converted port number |
| `ntohl()` | Network to host byte order (long) | Converted address |

**Current Status:** Socket information extraction is planned but currently uses placeholder values. The infrastructure is in place via the library_method_mapping.

Sources: [agent/windows/windows_agent.ts:18](), [agent/windows/sspi.ts:43]()

---

## Supported Libraries on Windows

### Library Support Matrix

| Library | Module Pattern | Execute Function | Full Support |
|---------|----------------|------------------|--------------|
| **Schannel** | `/(sspicli\|SSPICLI\|SspiCli)\.dll$/` | `sspi_execute()` | ✓ Keys + Traffic |
| **OpenSSL/BoringSSL** | `/^(libssl\|LIBSSL)-[0-9]+(_[0-9]+)?\.dll$/` | `boring_execute()` | ✓ Keys + Traffic |
| **Python OpenSSL** | `/^.*libssl.*\.dll$/` + "python" path | `ssl_python_execute()` | ✓ Keys + Traffic |
| **WolfSSL** | `/^.*(wolfssl\|WOLFSSL).*\.dll$/` | `wolfssl_execute()` | ✓ Keys + Traffic |
| **GnuTLS** | `/^.*(libgnutls\|LIBGNUTLS)-[0-9]+\.dll$/` | `gnutls_execute()` | ✓ Keys + Traffic |
| **NSS** | `/^(nspr\|NSPR)[0-9]*\.dll/` | `nss_execute()` | ✓ Keys + Traffic |
| **mbedTLS** | `/mbedTLS\.dll/` | `mbedTLS_execute()` | ✓ Keys + Traffic |
| **Cronet** | `/^.*(cronet\|CRONET).*\.dll/` | `cronet_execute()` | Pattern-based |
| **MatrixSSL** | `"/matrixSSL\.dll"` | `matrixSSL_execute()` | ✓ Keys + Traffic |

### Application Library Detection

**Schannel Applications:**
- Microsoft Edge
- Internet Explorer  
- .NET applications
- PowerShell
- Windows Update
- Any application using Windows native TLS

**Third-Party SSL Applications:**
- Chrome (BoringSSL)
- Firefox (NSS)
- curl (OpenSSL)
- Python applications (OpenSSL)
- Custom applications with bundled SSL libraries

Sources: [agent/windows/windows_agent.ts:80-90]()

---

## Usage Patterns

### Standard Windows Analysis

```bash
# Default: Hooks both application and LSASS
fritap -k keys.log --pcap traffic.pcap application.exe

# Explicitly hook LSASS (same as default)
fritap --experimental -k keys.log application.exe
```

### Application-Only Hooking

```bash
# Disable LSASS hooking for non-Schannel apps
fritap --no-lsass -k keys.log chrome.exe
fritap -nl -k keys.log firefox.exe
fritap --no-lsass -k keys.log python.exe script.py
```

### Offset-Based Hooking

```bash
# Use manual offsets for stripped libraries
fritap --offsets windows_offsets.json -k keys.log application.exe
```

The offsets file can specify absolute or relative addresses:

```json
{
  "sspi": {
    "DecryptMessage": {
      "address": "0x12345678",
      "absolute": true
    }
  },
  "sockets": {
    "getpeername": {
      "address": "0x1000",
      "absolute": false
    }
  }
}
```

When `absolute: false`, the address is added to the module's base address.

Sources: [agent/windows/sspi.ts:48-72]()

---

## Command-Line Flags

### Windows-Specific Flags

| Flag | Description | Default |
|------|-------------|---------|
| `--no-lsass` / `-nl` | Disable LSASS hooking | Disabled (LSASS enabled) |
| `--experimental` / `-exp` | Enable experimental features including LSASS | Disabled |
| `--offsets <file>` | Manual offset configuration | Auto-detection |

### Python API Configuration

```python
from friTap import SSL_Logger

# Disable LSASS hooking programmatically
logger = SSL_Logger(
    target="application.exe",
    enable_lsass=False  # Disable LSASS
)

# Enable with offsets
logger = SSL_Logger(
    target="application.exe",
    offsets="windows_offsets.json"
)
```

---

## Troubleshooting Windows Issues

### LSASS Access Denied

**Symptom:** Cannot attach to LSASS.EXE

**Causes:**
- Insufficient privileges (not running as Administrator)
- Protected Process Light (PPL) enabled
- Antivirus/EDR blocking access
- Windows Defender protecting LSASS

**Solutions:**
```powershell
# 1. Run as Administrator
Start-Process powershell -Verb RunAs

# 2. Check LSASS protection status
Get-Process lsass | Select-Object Name, Id, Protection

# 3. Disable LSASS PPL (requires registry edit + reboot)
# HKLM:\SYSTEM\CurrentControlSet\Control\Lsa\RunAsPPL = 0

# 4. Add exclusion to Windows Defender
Add-MpPreference -ExclusionPath "C:\path\to\fritap"

# 5. Use --no-lsass flag
fritap --no-lsass -k keys.log application.exe
```

### Library Detection Failures

**Symptom:** No SSL libraries detected

**Debug Commands:**
```powershell
# List loaded DLLs
fritap --list-libraries application.exe

# Enable debug output
fritap -do -v application.exe | Select-String "ssl|tls|schannel"

# Check DLL dependencies
dumpbin /dependents application.exe | Select-String "ssl|tls"
```

**Solutions:**
- Use pattern-based hooking for custom libraries
- Provide manual offsets for stripped DLLs
- Check if application uses Schannel vs third-party SSL

### Socket Information Issues

**Symptom:** Incorrect IP addresses/ports in output

**Current Status:** Socket extraction from Schannel contexts is a known limitation. Placeholder values are used:
- src_port: 444 / 443
- dst_port: 443 / 444  
- addresses: 222

**Workaround:**
```bash
# Use --full_capture for complete traffic analysis
fritap --full_capture --pcap full.pcap application.exe

# Or combine with external packet capture
tcpdump -i any -w network.pcap &
fritap -k keys.log application.exe
```

Sources: [agent/windows/sspi.ts:102-114]()

### Performance Issues

**Symptom:** High CPU usage or slow performance

**Causes:**
- Hooking LSASS affects all Schannel traffic system-wide
- Many applications using Schannel simultaneously

**Solutions:**
```bash
# 1. Disable LSASS hooking
fritap --no-lsass -k keys.log application.exe

# 2. Target specific application only
fritap -k keys.log --spawn application.exe

# 3. Limit to specific functions
fritap --offsets minimal_offsets.json -k keys.log application.exe
```

---

## Architecture Comparison

### Windows vs Other Platforms

| Aspect | Windows | Linux | macOS | Android |
|--------|---------|-------|-------|---------|
| **Dynamic Loader** | LoadLibraryExW (KERNELBASE.dll) | dlopen (libdl.so) | dlopen (libSystem.B.dylib) | android_dlopen_ext |
| **Socket Library** | WS2_32.dll | libc | libSystem.B.dylib | libc |
| **Native SSL** | Schannel (LSASS) | N/A | SecureTransport (not supported) | Conscrypt |
| **Key Isolation** | Yes (LSASS) | No | No | No |
| **Dual Hooking** | Required (app + LSASS) | No | No | No |
| **Platform Name** | "windows" | "linux" | "darwin" | "linux" (Android) |

### Code Entity Mapping

| Natural Language Term | Code Entity | File Location |
|----------------------|-------------|---------------|
| Windows Agent | `load_windows_hooking_agent()` | [agent/windows/windows_agent.ts:79-94]() |
| LSASS Agent | `load_windows_lsass_agent()` | [agent/windows/windows_agent.ts:96-106]() |
| Schannel Hooking | `SSPI_Windows` class | [agent/windows/sspi.ts:28-338]() |
| Dynamic Loader Hook | `hook_Windows_Dynamic_Loader()` | [agent/windows/windows_agent.ts:20-73]() |
| SSPI Execute | `sspi_execute()` | [agent/windows/sspi.ts:341-352]() |
| Socket Library Constant | `socket_library = "WS2_32.dll"` | [agent/windows/windows_agent.ts:18]() |
| Platform Detection | `isWindows()` | agent/util/process_infos.ts |

Sources: [agent/windows/windows_agent.ts:1-106](), [agent/windows/sspi.ts:1-352]()

---

# Page: Android Platform

# Android Platform

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [agent/android/android_agent.ts](agent/android/android_agent.ts)
- [agent/android/conscrypt.ts](agent/android/conscrypt.ts)
- [agent/android/cronet_android.ts](agent/android/cronet_android.ts)
- [agent/shared/pattern_based_hooking.ts](agent/shared/pattern_based_hooking.ts)
- [agent/ssl_lib/cronet.ts](agent/ssl_lib/cronet.ts)
- [docs/libraries/index.md](docs/libraries/index.md)
- [docs/platforms/index.md](docs/platforms/index.md)
- [docs/platforms/ios.md](docs/platforms/ios.md)
- [docs/platforms/macos.md](docs/platforms/macos.md)
- [docs/platforms/windows.md](docs/platforms/windows.md)
- [friTap/android.py](friTap/android.py)
- [friTap/fritap_utility.py](friTap/fritap_utility.py)
- [friTap/pcap.py](friTap/pcap.py)
- [pattern.json](pattern.json)

</details>



This page documents friTap's Android-specific implementation, covering the dual-layer hooking architecture (Java + Native), frida-server setup, ADB integration, tcpdump deployment, and Android-specific SSL/TLS library support.

For general platform comparison, see [Platform Support](#4). For Linux-specific features that also apply to Android's native layer, see [Linux Platform](#4.1).

## Overview and Scope

Android support in friTap is **fully featured**, providing both TLS key extraction and plaintext traffic decryption. The implementation handles Android's unique architecture with both Java (Dalvik/ART) and native (ELF) SSL/TLS libraries through a dual-layer hooking strategy.

**Key capabilities:**
- Full key + traffic capture (unlike iOS/macOS which are keylog-only)
- Java SSL library hooking via Frida's Java API
- Native library hooking for BoringSSL, Conscrypt, and others
- Full packet capture via tcpdump integration
- Dynamic library loading interception
- Anti-root detection bypass
- Pattern-based hooking for stripped/obfuscated libraries

**Requirements:**
- Rooted Android device (mandatory)
- frida-server installed on device
- ADB access (USB or network)
- Python host with friTap installed

## Android Architecture Overview

```mermaid
graph TB
    subgraph "Python Host"
        CLI["friTap CLI"]
        Android["Android class<br/>friTap/android.py"]
        ADB["ADB wrapper<br/>RootADB/SuADB/MagiskADB"]
        PCAP["PCAP writer<br/>friTap/pcap.py"]
    end
    
    subgraph "Android Device"
        subgraph "Target App Process"
            AppCode["Application Code"]
            
            subgraph "Java Layer (ART/Dalvik)"
                JavaSSL["javax.net.ssl<br/>SSLSocket, TrustManager"]
                OkHttp["OkHttp<br/>HTTP client"]
                HttpsURLConnection["HttpsURLConnection"]
            end
            
            subgraph "Native Layer (ELF)"
                BoringSSL["libssl.so<br/>BoringSSL"]
                Conscrypt["libconscrypt_jni.so<br/>Native bridge"]
                Flutter["libflutter.so<br/>Embedded BoringSSL"]
                Cronet["libcronet.so<br/>Chrome network stack"]
            end
        end
        
        subgraph "Frida Agent"
            AgentLoader["load_android_hooking_agent<br/>agent/android/android_agent.ts"]
            JavaHooks["java_execute<br/>android_java_tls_libs.ts"]
            NativeHooks["Native hookers<br/>boring_execute, cronet_execute, etc."]
            DlopenHook["android_dlopen_ext hook<br/>Dynamic loader interception"]
        end
        
        FridaServer["frida-server<br/>/data/local/tmp/"]
        TCPDump["tcpdump binary<br/>Architecture-specific<br/>arm64/arm32/x86/x86_64"]
    end
    
    CLI --> Android
    Android --> ADB
    ADB -->|"adb shell<br/>adb push/pull"| FridaServer
    ADB -->|"Install tcpdump"| TCPDump
    
    FridaServer --> AgentLoader
    AgentLoader --> JavaHooks
    AgentLoader --> NativeHooks
    AgentLoader --> DlopenHook
    
    JavaHooks --> JavaSSL
    JavaHooks --> OkHttp
    JavaHooks --> HttpsURLConnection
    
    NativeHooks --> BoringSSL
    NativeHooks --> Conscrypt
    NativeHooks --> Flutter
    NativeHooks --> Cronet
    
    DlopenHook -->|"Intercept new libraries"| NativeLayer
    
    JavaSSL --> AppCode
    BoringSSL --> AppCode
    
    TCPDump -->|"Full packet capture"| PCAP
    AgentLoader -->|"Plaintext data"| PCAP
    AgentLoader -->|"Key material"| CLI
```

**Sources:** [friTap/android.py:15-236](), [agent/android/android_agent.ts:1-184]()

## Dual-Layer Hooking Architecture

Android applications use SSL/TLS libraries at two distinct layers, requiring different hooking strategies:

### Layer Architecture

```mermaid
graph TB
    subgraph "Application Layer"
        App["Android App"]
    end
    
    subgraph "Java Layer (Framework)"
        SSLSocket["SSLSocket"]
        SSLEngine["SSLEngine"]
        TrustManager["X509TrustManager"]
        HttpsURLConnection["HttpsURLConnection"]
        OkHttp["OkHttp Library"]
    end
    
    subgraph "JNI Boundary"
        JNI["JNI Bridge<br/>Java ⟷ Native"]
    end
    
    subgraph "Native Layer (ELF .so)"
        Conscrypt["libconscrypt_jni.so<br/>conscrypt_native_execute"]
        BoringSSL["libssl.so<br/>boring_execute"]
        Flutter["libflutter.so<br/>flutter_execute"]
        Cronet["libcronet.so<br/>cronet_execute"]
        GnuTLS["libgnutls.so<br/>gnutls_execute"]
        WolfSSL["libwolfssl.so<br/>wolfssl_execute"]
    end
    
    subgraph "Hooking Layer"
        JavaHook["Java.perform()<br/>Interceptor.attach<br/>on Java methods"]
        NativeHook["Interceptor.attach<br/>on native functions<br/>Module.getExportByName"]
        PatternHook["Memory.scan()<br/>Pattern-based<br/>for stripped libs"]
    end
    
    App --> SSLSocket
    App --> SSLEngine
    App --> HttpsURLConnection
    App --> OkHttp
    
    SSLSocket --> JNI
    SSLEngine --> JNI
    OkHttp --> JNI
    
    JNI --> Conscrypt
    JNI --> BoringSSL
    
    App -.-> Flutter
    App -.-> Cronet
    
    JavaHook -.->|"Hook"| SSLSocket
    JavaHook -.->|"Hook"| TrustManager
    JavaHook -.->|"Hook"| OkHttp
    
    NativeHook -.->|"Hook"| Conscrypt
    NativeHook -.->|"Hook"| BoringSSL
    NativeHook -.->|"Hook"| GnuTLS
    
    PatternHook -.->|"Hook"| Flutter
    PatternHook -.->|"Hook"| Cronet
```

**Sources:** [agent/android/android_agent.ts:136-184](), [agent/android/android_java_tls_libs.ts:1-100]()

### Layer 1: Java Framework Hooking

The Java layer uses Frida's `Java.perform()` API to hook Java methods in the Android framework.

**Hooked Classes:**
- `javax.net.ssl.SSLSocket` - Socket-level SSL/TLS
- `javax.net.ssl.SSLEngine` - Non-blocking SSL/TLS engine
- `javax.net.ssl.X509TrustManager` - Certificate validation
- `javax.net.ssl.HttpsURLConnection` - High-level HTTPS
- `okhttp3.OkHttpClient` - Popular HTTP client library

**Implementation:**
```
agent/android/android_java_tls_libs.ts:
  - install_java_hooks()
  - Hooks SSLSocket.startHandshake()
  - Hooks TrustManager.checkServerTrusted()
  - Hooks OkHttp certificate pinning
```

**Activation:** [agent/android/android_agent.ts:161]() - `install_java_hooks()` called during agent initialization.

**Sources:** [agent/android/android_java_tls_libs.ts](), [agent/android/android_agent.ts:28-30]()

### Layer 2: Native Library Hooking

The native layer hooks ELF shared objects (`.so` files) using standard Frida native hooking techniques.

**Hooked Libraries:**
- `libssl.so` / `libssl_sb.so` - OpenSSL/BoringSSL variants
- `libconscrypt_jni.so` / `libconscrypt_gmscore_jni.so` - Conscrypt native bridge
- `libflutter.so` - Flutter framework with embedded BoringSSL
- `libcronet.so` / `monochrome.so` - Chrome networking stack
- `libgnutls.so`, `libwolfssl.so`, `libmbedtls.so` - Standard SSL libraries
- `libs2n.so` - AWS s2n-TLS
- `librustls.so` - Rust TLS implementation

**Implementation:** Each library has a dedicated hooking module in `agent/android/`:
- `openssl_boringssl_android.ts` - `boring_execute()`
- `conscrypt.ts` - `conscrypt_native_execute()`
- `cronet_android.ts` - `cronet_execute()`
- `flutter_android.ts` - `flutter_execute()`
- `gnutls_android.ts` - `gnutls_execute()`
- `wolfssl_android.ts` - `wolfssl_execute()`
- `s2ntls_android.ts` - `s2ntls_execute()`
- `rustls_android.ts` - `rustls_execute()`

**Activation:** [agent/android/android_agent.ts:137-158]() - `module_library_mapping` regex patterns map library names to hooking functions.

**Sources:** [agent/android/android_agent.ts:136-184](), [agent/android/openssl_boringssl_android.ts](), [agent/android/cronet_android.ts:225-276]()

## Python Host Components

### Android Class

The `Android` class manages all device interactions from the Python host.

**Class hierarchy:**
```
Android (friTap/android.py:15-236)
  ├── device: frida.Device - Frida USB/remote device
  ├── adb: ADB - ADB command wrapper (auto-detected)
  │   ├── RootADB - Direct root shell (uid=0)
  │   ├── SuADB - Traditional `su 0` elevation
  │   └── MagiskADB - Magisk `su -c` elevation
  └── tcpdump_version: str - Architecture-specific binary name
```

**Key methods:**

| Method | Purpose | Implementation |
|--------|---------|---------------|
| `get_frida_device()` | Connect to USB/remote device | [friTap/android.py:48-55]() |
| `adb_check_root()` | Verify root access | [friTap/android.py:57-58]() |
| `install_tcpdump()` | Deploy tcpdump binary | [friTap/android.py:128-140]() |
| `run_tcpdump_capture()` | Start full packet capture | [friTap/android.py:188-196]() |
| `get_pids()` | Get PIDs by process name | [friTap/android.py:156-168]() |
| `pull_pcap_from_device()` | Retrieve capture file | [friTap/android.py:142-150]() |

**Device architecture detection:** [friTap/android.py:72-78]() - Uses `device.query_system_parameters()['arch']` to determine ARM64/ARM32/x86/x86_64.

**Sources:** [friTap/android.py:15-236]()

### ADB Wrapper Classes

friTap abstracts ADB command execution through a class hierarchy that auto-detects the best elevation method.

**Detection flow:**
```mermaid
graph LR
    Start["ADB.find()"]
    TryRoot["Try RootADB<br/>Check 'id -u' == 0"]
    TrySu["Try SuADB<br/>'su 0 cmd'"]
    TryMagisk["Try MagiskADB<br/>'su -c cmd'"]
    Fail["Raise Failure"]
    Success["Return ADB instance"]
    
    Start --> TryRoot
    TryRoot -->|"uid=0"| Success
    TryRoot -->|"Failed"| TrySu
    TrySu -->|"Works"| Success
    TrySu -->|"Failed"| TryMagisk
    TryMagisk -->|"Works"| Success
    TryMagisk -->|"Failed"| Fail
```

**Class implementations:**

| Class | Elevation Method | Line Reference |
|-------|-----------------|----------------|
| `RootADB` | Direct shell (uid=0) | [friTap/android.py:341-344]() |
| `SuADB` | `su 0 <cmd>` | [friTap/android.py:346-348]() |
| `MagiskADB` | `su -c '<cmd>'` | [friTap/android.py:350-356]() |

**Auto-detection:** [friTap/android.py:324-331]() - `ADB.find()` iterates through subclasses, testing each elevation method with `id -u` command.

**Sources:** [friTap/android.py:237-356]()

### tcpdump Binary Management

friTap includes pre-compiled tcpdump binaries for all Android architectures to enable full packet capture.

**Architecture mapping:**
```python
tcpdump_arch_map = {
    "arm64": "tcpdump_arm64_android",
    "arm": "tcpdump_arm32_android",
    "ia32": "tcpdump_x86_android",
    "x64": "tcpdump_x86_64_android",
}
```

**Binary location:** `friTap/assets/tcpdump_binaries/` (not shown in files, but referenced in [friTap/android.py:118]())

**Deployment process:**
1. Detect device architecture: [friTap/android.py:72-78]()
2. Select appropriate binary: [friTap/android.py:38-46]()
3. Push to `/data/local/tmp/`: [friTap/android.py:131]()
4. Make executable: [friTap/android.py:82]()

**Execution:** [friTap/android.py:188-196]() - Runs with filter to exclude frida-server traffic (ports 5555 and 27042).

**Sources:** [friTap/android.py:16-22](), [friTap/android.py:113-140](), [friTap/android.py:188-196]()

## Frida Agent Components

### Agent Loader

The `load_android_hooking_agent()` function orchestrates all Android-specific hooking.

**Initialization sequence:**
```mermaid
graph TD
    Start["load_android_hooking_agent()"]
    BuildMapping["Build module_library_mapping<br/>Regex patterns → hook functions"]
    InstallJava["install_java_hooks()<br/>Java.perform()"]
    StaticNative["hook_native_Android_SSL_Libs()<br/>Enumerate existing modules"]
    DynamicLoader["hook_Android_Dynamic_Loader()<br/>Intercept android_dlopen_ext"]
    PatternBased["install_pattern_based_hooks()<br/>If patterns.json provided"]
    BoringSSLDiscovery["findModulesWithSSLKeyLogCallback()<br/>Heuristic BoringSSL detection"]
    
    Start --> BuildMapping
    BuildMapping --> InstallJava
    InstallJava --> StaticNative
    StaticNative --> DynamicLoader
    DynamicLoader --> PatternBased
    PatternBased --> BoringSSLDiscovery
```

**Module library mapping:** [agent/android/android_agent.ts:137-158]() - Maps library name patterns to hooking functions:

```typescript
module_library_mapping[plattform_name] = [
    [/.*libssl_sb.so/, invokeHookingFunction(boring_execute)],
    [/.*libssl\.so/, invokeHookingFunction(boring_execute)],
    [/libconscrypt_gmscore_jni.so/, invokeHookingFunction(conscrypt_native_execute)],
    [/.*flutter.*\.so/, invokeHookingFunction(flutter_execute)],
    [/.*cronet.*\.so/, invokeHookingFunction(cronet_execute)],
    // ... more patterns
];
```

**Static hooking:** [agent/android/android_agent.ts:162]() - Calls `ssl_library_loader()` which enumerates already-loaded modules and applies hooks.

**Dynamic hooking:** [agent/android/android_agent.ts:163]() - Hooks `android_dlopen_ext` to intercept future library loads.

**Sources:** [agent/android/android_agent.ts:136-184]()

### Dynamic Loader Interception

Android's dynamic linker uses `android_dlopen_ext()` (instead of standard `dlopen()`). friTap intercepts this to hook libraries loaded after agent initialization.

**Hook implementation:**
```mermaid
graph LR
    App["Application code"]
    LoadLib["android_dlopen_ext<br/>'libssl.so'"]
    OnEnter["Interceptor.onEnter<br/>Store library path"]
    Load["System loads library"]
    OnLeave["Interceptor.onLeave<br/>Check module_library_mapping"]
    ApplyHook["Apply appropriate hook<br/>e.g., boring_execute()"]
    
    App --> LoadLib
    LoadLib --> OnEnter
    OnEnter --> Load
    Load --> OnLeave
    OnLeave --> ApplyHook
```

**Implementation details:**

| Component | Code Reference |
|-----------|---------------|
| Locate libdl | [agent/android/android_agent.ts:34-38]() |
| Find dlopen variant | [agent/android/android_agent.ts:40-47]() |
| Attach interceptor | [agent/android/android_agent.ts:50-74]() |
| Pattern matching | [agent/android/android_agent.ts:56-69]() |

**Example:** When an app loads `libcronet.so` dynamically:
1. `onEnter`: Store `args[0].readCString()` = `"libcronet.so"`
2. `onLeave`: Match against `/.*cronet.*\.so/` pattern
3. Execute: `cronet_execute("libcronet.so", false)`

**Sources:** [agent/android/android_agent.ts:32-81]()

## Supported SSL/TLS Libraries

### Library Support Matrix

| Library | Module Pattern | Hook Function | Key Features |
|---------|---------------|---------------|--------------|
| **BoringSSL** | `libssl.so`, `libssl_sb.so` | `boring_execute()` | Keylog callback, SSL_read/write hooks |
| **Conscrypt** | `libconscrypt_jni.so`, `libconscrypt_gmscore_jni.so` | `conscrypt_native_execute()` | Java + Native bridge, GMS integration |
| **Flutter** | `libflutter.so` | `flutter_execute()` | Pattern-based, embedded BoringSSL |
| **Cronet** | `libcronet.so`, `monochrome.so` | `cronet_execute()` | Chrome network stack, pattern-based |
| **Signal/RingRTC** | `libsignal_jni.so`, `libringrtc_rffi.so` | `cronet_execute()` (special patterns) | Messaging apps |
| **GnuTLS** | `libgnutls.so` | `gnutls_execute()` | Standard GNU TLS |
| **WolfSSL** | `libwolfssl.so` | `wolfssl_execute()` | Embedded SSL |
| **mbedTLS** | `libmbedtls.so` | `mbedTLS_execute()` | Lightweight SSL |
| **s2n-TLS** | `libs2n.so` | `s2ntls_execute()` | AWS TLS |
| **Rustls** | `librustls.so` | `rustls_execute()` | Rust implementation |
| **Go TLS** | `libgojni.so` | `gotls_execute()` | Go crypto/tls |
| **Mono BTLS** | `mono-btls.so` | `mono_btls_execute()` | Xamarin/.NET apps |

**Pattern-based libraries:** Cronet, Flutter, Signal - require byte pattern matching due to stripped symbols or static linking.

**Sources:** [agent/android/android_agent.ts:137-158]()

### Conscrypt - Android's Default SSL Provider

Conscrypt is Android's default SSL/TLS implementation, bridging Java SSL APIs to native BoringSSL.

**Architecture:**
```mermaid
graph TB
    JavaApp["Java Application<br/>javax.net.ssl.SSLSocket"]
    JavaFramework["Android Framework<br/>javax.net.ssl classes"]
    ConscryptJava["Conscrypt Java classes<br/>com.android.org.conscrypt"]
    JNI["JNI Boundary"]
    ConscryptNative["libconscrypt_jni.so<br/>Native implementation"]
    BoringSSL["BoringSSL<br/>TLS protocol"]
    
    JavaApp --> JavaFramework
    JavaFramework --> ConscryptJava
    ConscryptJava --> JNI
    JNI --> ConscryptNative
    ConscryptNative --> BoringSSL
    
    JavaHook["Java hooks<br/>execute()"]
    NativeHook["conscrypt_native_execute()<br/>SSL_CTX_set_keylog_callback"]
    
    JavaHook -.->|"Hook"| ConscryptJava
    NativeHook -.->|"Hook"| ConscryptNative
```

**Hook implementation:**
- **Native side:** [agent/android/conscrypt.ts:46-69]() - `Consycrypt_BoringSSL_Android` hooks `SSL_CTX_new` and injects keylog callback
- **Java side:** [agent/android/conscrypt.ts:136-245]() - `execute()` hooks `ProviderInstallerImpl` and `ProviderInstaller` to prevent security provider updates that could break hooks

**Provider blocking:** Conscrypt updates via Google Play Services can invalidate hooks. friTap blocks:
- `com.google.android.gms.common.security.ProviderInstallerImpl.insertProvider()`
- `com.google.android.gms.security.ProviderInstaller.installIfNeeded()`
- `com.google.android.gms.security.ProviderInstaller.installIfNeededAsync()`

**Sources:** [agent/android/conscrypt.ts:1-245]()

### Cronet - Chrome Network Stack

Cronet is Chrome's network stack used by many high-profile Android apps (Chrome, some Google apps, Signal).

**Pattern-based hooking:** Cronet libraries are often stripped of symbols, requiring byte pattern matching.

**Pattern sets:**
```typescript
STABLE_CRONET_PATTERNS = {
    "arm64": {
        primary:  "FF 83 02 D1 FD 7B 05 A9 ...",
        fallback: "3F 23 03 D5 FF ?3 02 D1 ..."
    }
};

LIBSIGNAL_PATTERNS = {
    "arm64": {
        primary:  "FF 43 02 D1 FD 7B 05 A9 ...",
        fallback: "3F 23 03 D5 FF 43 02 D1 ..."
    }
};
```

**Hook strategies:**
1. **Symbol-based:** If `SSL_CTX_set_keylog_callback` is available: [agent/android/cronet_android.ts:145-199]()
2. **Pattern-based:** If symbols stripped: [agent/android/cronet_android.ts:81-112]()
3. **Fallback symbol-based:** Retry after 1 second: [agent/android/cronet_android.ts:115-143]()

**Special handling:**
- `stable_cronet` modules: Use `STABLE_CRONET_PATTERNS` [agent/android/cronet_android.ts:234-235]()
- `libsignal_jni`, `libringrtc_rffi`: Use `LIBSIGNAL_PATTERNS` [agent/android/cronet_android.ts:236-237]()
- Module exclusions: [agent/android/cronet_android.ts:9-10]() - Skip `_libpki.so`, `_libcrypto.so`, `libmainlinecronet.*`

**Sources:** [agent/android/cronet_android.ts:1-277](), [agent/ssl_lib/cronet.ts:1-206]()

## Android-Specific Features

### Full Packet Capture with tcpdump

Unlike iOS and macOS, Android support includes full packet capture by deploying and running tcpdump on the device.

**Capture flow:**
```mermaid
graph TB
    Start["friTap starts with --full_capture"]
    CheckAndroid["Android.is_Android<br/>Check device connected"]
    CheckTcpdump["is_tcpdump_available<br/>Check system tcpdump"]
    InstallBinary["install_tcpdump()<br/>Push binary to device"]
    StartCapture["run_tcpdump_capture()<br/>adb shell tcpdump"]
    Filter["BPF filter:<br/>Exclude ADB (5555)<br/>Exclude frida (27042)"]
    WriteFile["Write to /data/local/tmp/<name>.pcap"]
    Stop["Stop capture<br/>SIGINT via ADB"]
    Pull["pull_pcap_from_device()<br/>Retrieve file"]
    
    Start --> CheckAndroid
    CheckAndroid --> CheckTcpdump
    CheckTcpdump -->|"Not found"| InstallBinary
    CheckTcpdump -->|"Found"| StartCapture
    InstallBinary --> StartCapture
    StartCapture --> Filter
    Filter --> WriteFile
    WriteFile --> Stop
    Stop --> Pull
```

**Binary selection:** [friTap/android.py:38-46]() - Automatically selects correct tcpdump binary based on device architecture.

**tcpdump command:** [friTap/android.py:193]()
```bash
tcpdump -U -i any -s 0 -w /data/local/tmp/<name>.pcap \
  "not (tcp port 5555 or tcp port 27042)"
```
- `-U`: Unbuffered (immediate write)
- `-i any`: All interfaces
- `-s 0`: Full packet capture
- Filter excludes ADB and frida-server traffic

**BPF filter generation:** After capture, friTap filters the PCAP to only include traced sockets using `PCAP.get_filter_from_traced_sockets()` [friTap/pcap.py:379-406]().

**Sources:** [friTap/android.py:128-140](), [friTap/android.py:188-211](), [friTap/pcap.py:412-457]()

### Anti-Root Detection Bypass

Many Android apps detect root and refuse to run. friTap includes `--anti_root` flag to bypass common detection methods.

**Common detection methods:**
- Check for `su` binary
- Check for Magisk/SuperSU apps
- Check system properties (`ro.debuggable`, `ro.secure`)
- SafetyNet attestation
- Root management apps

**friTap bypass strategy:** Uses frida-server's hooking capabilities to:
1. Hook file existence checks (`access()`, `stat()`)
2. Hook system property readers (`__system_property_get()`)
3. Hook package manager queries
4. Return non-rooted results

**Usage:**
```bash
fritap -m --anti_root com.example.banking_app
```

**Implementation note:** The actual bypass implementation is in the Frida agent, loaded when `--anti_root` flag is used. The specific techniques are not shown in provided files but are loaded via custom Frida scripts.

**Sources:** Referenced in command-line documentation but implementation not in provided files.

### Socket Tracing and Full Capture Integration

When using `--full_capture`, friTap correlates SSL/TLS sessions with network sockets to filter captured traffic.

**Socket information extraction:**
```mermaid
graph LR
    SSLRead["SSL_read() hook"]
    SSLWrite["SSL_write() hook"]
    GetPeerName["getpeername()<br/>Get remote address"]
    GetSockName["getsockname()<br/>Get local address"]
    SocketInfo["Socket info:<br/>src_addr, src_port<br/>dst_addr, dst_port"]
    TracedSet["traced_Socket_Set<br/>frozenset collection"]
    BPFFilter["Generate BPF filter<br/>for Scapy"]
    
    SSLRead --> GetPeerName
    SSLWrite --> GetPeerName
    GetPeerName --> GetSockName
    GetSockName --> SocketInfo
    SocketInfo --> TracedSet
    TracedSet --> BPFFilter
```

**BPF filter generation:** [friTap/pcap.py:379-406]() - Converts traced socket set to BPF filter:
```python
def get_filter_from_traced_sockets(traced_Socket_Set, filter_type="bpf"):
    filters = []
    for socket_info in traced_Socket_Set:
        src_addr = socket_dict.get("src_addr")
        dst_addr = socket_dict.get("dst_addr")
        filter_part = f"(src host {src_addr} and dst host {dst_addr})"
        filters.append(filter_part)
    return " or ".join(filters)
```

**Filtering process:** [friTap/pcap.py:412-457]()
1. Full capture to `_<name>.pcap` (all device traffic)
2. Collect socket info from SSL hooks
3. Generate BPF filter from traced sockets
4. Apply filter: `sniff(offline="_<name>.pcap", filter=bpf_filter)`
5. Write filtered PCAP to `<name>.pcap` (only app traffic)

**Sources:** [friTap/pcap.py:379-474]()

### Pattern-Based Hooking for Custom Libraries

Android apps often include custom-built or obfuscated SSL libraries. friTap supports JSON-based pattern hooking.

**Pattern JSON structure:**
```json
{
  "modules": {
    "libcustom.so": {
      "android": {
        "arm64": {
          "Dump-Keys": {
            "primary": "FF 83 02 D1 FD 7B 05 A9 ...",
            "fallback": "3F 23 03 D5 FF ?3 02 D1 ..."
          },
          "SSL_Read": {
            "primary": "1F 20 03 D5 ?? ?? ?? ??...",
            "fallback": "..."
          }
        }
      }
    }
  }
}
```

**Pattern types:**
- `Dump-Keys`: Hook key derivation function
- `Install-Key-Log-Callback`: Hook callback installation
- `SSL_Read`: Hook read function
- `SSL_Write`: Hook write function
- `KeyLogCallback-Function`: Hook keylog callback itself

**Loading patterns:** [agent/android/android_agent.ts:88-96]() - `loadPatternsFromJSON()`

**Applying patterns:** [agent/android/android_agent.ts:99-133]() - `install_pattern_based_hooks()` iterates through modules in patterns.json and calls `pattern_execute()`.

**Pattern execution:** [agent/android/pattern_android.ts]() - Uses `PatternBasedHooking` class to scan memory and install hooks.

**Sources:** [agent/android/android_agent.ts:88-133](), [agent/shared/pattern_based_hooking.ts:1-814](), [pattern.json:1-114]()

## Usage Examples

### Basic Key Extraction

```bash
# Extract TLS keys from Instagram app
fritap -m -k instagram_keys.log com.instagram.android

# With process name instead of package
fritap -m -k keys.log "Instagram"
```

### Full Traffic Capture

```bash
# Keys + full packet capture
fritap -m --full_capture -k keys.log com.example.app

# Keys + plaintext decrypted traffic only
fritap -m -k keys.log --pcap decrypted.pcap com.example.app
```

### Spawn Mode (Capture Initialization)

```bash
# Start app from scratch under friTap control
fritap -m -s -k keys.log com.example.app

# Spawn mode with full capture
fritap -m -s --full_capture -k keys.log com.example.app
```

### Multiple Output Formats

```bash
# Keys, PCAP, and JSON metadata
fritap -m -k keys.log --pcap traffic.pcap --json metadata.json com.example.app
```

### Custom Patterns

```bash
# Use custom pattern file for obfuscated app
fritap -m --patterns custom_android.json -k keys.log com.obfuscated.app
```

### Live Analysis with Wireshark

```bash
# Stream to Wireshark via named pipe
fritap -m -l com.example.app

# In another terminal, open Wireshark:
# File → Open → /tmp/sharkfin
```

### Anti-Root Bypass

```bash
# Bypass root detection in banking app
fritap -m --anti_root -k keys.log com.bank.android
```

### Debug Mode

```bash
# Verbose output to debug hooking issues
fritap -m -v -do com.example.app

# List all loaded libraries
fritap -m --list-libraries com.example.app
```

**Sources:** Command-line examples derived from system architecture understanding.

## Troubleshooting

### Device Connection Issues

**Problem:** `Device not found`

**Solutions:**
```bash
# Check ADB connection
adb devices

# Check device ID if multiple devices
fritap -m -H <device-id> com.example.app

# Restart ADB server
adb kill-server
adb start-server

# Check frida-server status
adb shell "ps -A | grep frida-server"
```

**Sources:** [friTap/android.py:48-55]()

### Root Access Problems

**Problem:** `none rooted device` error

**Check root status:**
```bash
# Via ADB
adb shell su -c "id"
# Should output: uid=0(root) gid=0(root)

# Via friTap debug
fritap -m -do com.example.app
# Look for "Root detection" messages
```

**Root types:** friTap auto-detects root method (RootADB, SuADB, MagiskADB) [friTap/android.py:324-331]().

**Sources:** [friTap/android.py:257-265](), [friTap/android.py:324-339]()

### Library Detection Failures

**Problem:** No SSL libraries detected or no traffic captured

**Debug steps:**
```bash
# List loaded libraries
fritap -m --list-libraries com.example.app

# Verbose output
fritap -m -v -do com.example.app | grep -i "library\|module"

# Check for pattern-based libraries
fritap -m -do com.example.app | grep -i "pattern\|boring"
```

**Common causes:**
- App uses custom SSL implementation → Use `--patterns`
- App loads libraries dynamically → Check `android_dlopen_ext` hook
- Obfuscated library names → Add to `module_library_mapping`

**Sources:** [agent/android/android_agent.ts:83-86]()

### tcpdump Installation Issues

**Problem:** `can't find tcpdump` or `error pushing tcpdump`

**Check binary:**
```bash
# Verify binary exists
ls friTap/assets/tcpdump_binaries/

# Check device architecture
adb shell "getprop ro.product.cpu.abi"

# Manual installation
adb push tcpdump_arm64_android /data/local/tmp/
adb shell "chmod +x /data/local/tmp/tcpdump_arm64_android"
```

**Sources:** [friTap/android.py:113-127]()

### Permission Errors during Full Capture

**Problem:** tcpdump fails to start or capture

**Solutions:**
```bash
# Verify root shell
adb shell su -c "whoami"
# Should output: root

# Check SELinux mode
adb shell "getenforce"
# If "Enforcing", try:
adb shell "su -c setenforce 0"

# Check /data/local/tmp permissions
adb shell "su -c 'ls -ld /data/local/tmp'"
```

**Sources:** [friTap/android.py:188-211]()

### App Crashes on Hook

**Problem:** App crashes immediately after friTap attaches

**Debugging:**
```bash
# Use spawn mode with delay
fritap -m -s --enable_spawn_gating com.example.app

# Disable Java hooks (if crashing in Java layer)
# Edit agent to comment out install_java_hooks()

# Check for anti-tampering
fritap -m --anti_root com.example.app

# Use gentler hooking (no LSASS equivalent on Android)
fritap -m --enable_default_fd com.example.app
```

**Common causes:**
- Certificate pinning resistance
- Debugger detection
- Integrity checks
- Root detection

**Sources:** General troubleshooting based on architecture understanding.

### Multi-Process Applications

**Problem:** Chrome, WebView, or multi-process apps not fully captured

**Solutions:**
```bash
# Enable spawn gating to catch all processes
fritap -m --enable_spawn_gating com.android.chrome

# Spawn gating for all processes
fritap -m --spawn_gating_all com.android.chrome

# Enable child gating for fork/clone
fritap -m --enable_child_gating com.example.app
```

**Sources:** Command-line flag documentation inferred from system architecture.

### Memory/Performance Issues

**Problem:** Device slowdown or friTap crashes

**Solutions:**
```bash
# Monitor device memory
adb shell "cat /proc/meminfo"

# Reduce hooking scope with targeted patterns
fritap -m --patterns minimal.json com.example.app

# Use timeout
fritap -m --timeout 60 com.example.app

# Close background apps
adb shell "am force-stop <package>"
```

**Sources:** General Android performance considerations.

## Related Documentation

- **Platform Overview:** See [Platform Support](#4) for feature comparison across platforms
- **Linux Platform:** See [Linux Platform](#4.1) for shared native library concepts
- **Pattern-Based Hooking:** See [Pattern-Based Hooking](#6.1) for detailed pattern creation and usage
- **Multi-Process Support:** See [Multi-Process Support](#6.2) for spawn/child gating details
- **SSL Library Details:** See [SSL/TLS Library Support](#5) for library-specific documentation

---

# Page: iOS and macOS Platforms

# iOS and macOS Platforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/ios/ios_agent.ts](agent/ios/ios_agent.ts)
- [agent/linux/linux_agent.ts](agent/linux/linux_agent.ts)
- [agent/macos/macos_agent.ts](agent/macos/macos_agent.ts)
- [agent/windows/windows_agent.ts](agent/windows/windows_agent.ts)
- [docs/libraries/index.md](docs/libraries/index.md)
- [docs/platforms/index.md](docs/platforms/index.md)
- [docs/platforms/ios.md](docs/platforms/ios.md)
- [docs/platforms/macos.md](docs/platforms/macos.md)
- [docs/platforms/windows.md](docs/platforms/windows.md)

</details>



## Purpose and Scope

This page documents friTap's implementation for Apple platforms (iOS and macOS). Both platforms share significant architectural similarities in friTap's implementation, including the use of the "darwin" platform identifier and common dynamic loader hooking mechanisms. This page covers:

- Shared darwin platform architecture and code structure
- Dynamic loader hooking implementation via `dlopen` in `libSystem.B.dylib`
- Platform-specific agent loading and SSL library support
- Limitations and constraints specific to Apple platforms
- Platform detection mechanisms that distinguish iOS from macOS

For platform-specific setup instructions and usage examples, see the platform guides in the documentation. For detailed information about specific SSL/TLS libraries supported on these platforms, see [SSL/TLS Library Support](#5).

**Important Limitation**: Both iOS and macOS support in friTap is currently **limited to TLS key extraction only**. Full plaintext traffic interception is not implemented. Additionally, Apple's native **SecureTransport** and **Network.framework** are **not supported**. Only BoringSSL-based applications and specific third-party libraries can be analyzed.

## Platform Architecture Overview

### iOS and macOS Shared Darwin Foundation

```mermaid
graph TB
    subgraph "Platform Detection Layer"
        PlatformInfo["getDetailedPlatformInfo()<br/>Process.platform === 'darwin'"]
        FrameworkCheck{"Framework Detection"}
        
        PlatformInfo --> FrameworkCheck
    end
    
    subgraph "iOS Platform"
        iOSAgent["load_ios_hooking_agent()<br/>agent/ios/ios_agent.ts"]
        iOSLoader["hook_iOS_Dynamic_Loader()"]
        iOSStaticLoad["hook_iOS_SSL_Libs()"]
        iOSMapping["module_library_mapping['darwin']"]
        
        iOSBoringSSL["boring_execute<br/>openssl_boringssl_ios.js"]
        iOSCronet["cronet_execute<br/>cronet_ios.js"]
        iOSFlutter["flutter_execute<br/>flutter_ios.js"]
        
        iOSAgent --> iOSMapping
        iOSAgent --> iOSLoader
        iOSAgent --> iOSStaticLoad
        
        iOSMapping --> iOSBoringSSL
        iOSMapping --> iOSCronet
        iOSMapping --> iOSFlutter
    end
    
    subgraph "macOS Platform"
        macOSAgent["load_macos_hooking_agent()<br/>agent/macos/macos_agent.ts"]
        macOSLoader["hook_macOS_Dynamic_Loader()"]
        macOSStaticLoad["hook_macOS_SSL_Libs()"]
        macOSMapping["module_library_mapping['darwin']"]
        
        macOSBoringSSL["boring_execute<br/>openssl_boringssl_macos.js"]
        macOSPython["ssl_python_execute<br/>+ path filter: 'python'"]
        macOSCronet["cronet_execute<br/>cronet_macos.js"]
        
        macOSAgent --> macOSMapping
        macOSAgent --> macOSLoader
        macOSAgent --> macOSStaticLoad
        
        macOSMapping --> macOSBoringSSL
        macOSMapping --> macOSPython
        macOSMapping --> macOSCronet
    end
    
    subgraph "Shared Darwin Infrastructure"
        DarwinSocket["socket_library:<br/>libSystem.B.dylib"]
        DarwinDLOpen["dlopen hook target:<br/>libSystem.B.dylib::dlopen"]
        SharedPlatform["platform_name: 'darwin'"]
        SharedLoader["ssl_library_loader()<br/>shared_functions.ts"]
    end
    
    FrameworkCheck -->|"UIKit detected"| iOSAgent
    FrameworkCheck -->|"AppKit detected"| macOSAgent
    
    iOSLoader --> DarwinDLOpen
    macOSLoader --> DarwinDLOpen
    
    iOSStaticLoad --> SharedLoader
    macOSStaticLoad --> SharedLoader
    
    iOSAgent --> SharedPlatform
    macOSAgent --> SharedPlatform
    
    iOSAgent --> DarwinSocket
    macOSAgent --> DarwinSocket
```

**Sources:** [agent/ios/ios_agent.ts:1-73](), [agent/macos/macos_agent.ts:1-90](), [agent/shared/shared_structures.js]()

### Key Architectural Components

| Component | iOS Value | macOS Value | Location |
|-----------|-----------|-------------|----------|
| **Platform Name** | `"darwin"` | `"darwin"` | [ios_agent.ts:9](), [macos_agent.ts:9]() |
| **Socket Library** | `"libSystem.B.dylib"` | `"libSystem.B.dylib"` | [ios_agent.ts:12](), [macos_agent.ts:12]() |
| **Dynamic Loader Target** | `dlopen` in libSystem.B.dylib | `dlopen` in libSystem.B.dylib | [ios_agent.ts:23-25](), [macos_agent.ts:23-25]() |
| **Main Agent Function** | `load_ios_hooking_agent()` | `load_macos_hooking_agent()` | [ios_agent.ts:65](), [macos_agent.ts:80]() |
| **Library Mapping Key** | `module_library_mapping["darwin"]` | `module_library_mapping["darwin"]` | Both use same key |

**Sources:** [agent/ios/ios_agent.ts:9-12](), [agent/macos/macos_agent.ts:9-12]()

## Agent Implementation Structure

### iOS Agent Code Organization

```mermaid
graph LR
    subgraph "iOS Entry Point"
        iOSEntry["load_ios_hooking_agent()"]
    end
    
    subgraph "Library Registration"
        iOSMap["module_library_mapping['darwin']"]
        Regex1["/.*libboringssl\.dylib/"]
        Regex2["/.*cronet.*\.dylib/"]
        Regex3["/.*flutter.*\.dylib/"]
        
        iOSMap --> Regex1
        iOSMap --> Regex2
        iOSMap --> Regex3
    end
    
    subgraph "Hook Executors"
        Boring["invokeHookingFunction(<br/>boring_execute)"]
        Cronet["invokeHookingFunction(<br/>cronet_execute)"]
        Flutter["invokeHookingFunction(<br/>flutter_execute)"]
        
        Regex1 --> Boring
        Regex2 --> Cronet
        Regex3 --> Flutter
    end
    
    subgraph "Initialization Sequence"
        Step1["1. hook_iOS_SSL_Libs()<br/>is_base_hook: true"]
        Step2["2. hook_iOS_Dynamic_Loader()<br/>is_base_hook: false"]
        
        Step1 -->|"Static enumeration"| Step2
    end
    
    iOSEntry --> iOSMap
    iOSEntry --> Step1
```

**Sources:** [agent/ios/ios_agent.ts:65-73]()

The iOS agent follows a two-phase initialization:

1. **Static Library Loading** [ios_agent.ts:71](): `hook_iOS_SSL_Libs()` is called with `is_base_hook: true`, which performs immediate enumeration of already-loaded modules via `ssl_library_loader()`

2. **Dynamic Loader Hooking** [ios_agent.ts:72](): `hook_iOS_Dynamic_Loader()` is called with `is_base_hook: false`, which installs hooks on `dlopen` to catch libraries loaded after friTap initialization

### macOS Agent Code Organization

```mermaid
graph LR
    subgraph "macOS Entry Point"
        macOSEntry["load_macos_hooking_agent()"]
    end
    
    subgraph "Library Registration"
        macOSMap["module_library_mapping['darwin']"]
        RegexM1["/.*libboringssl\.dylib/"]
        RegexM2["/.*libssl.*\.dylib/<br/>+ path: 'python'"]
        RegexM3["/.*libssl.*\.dylib/<br/>no path filter"]
        RegexM4["/.*cronet.*\.dylib/"]
        
        macOSMap --> RegexM1
        macOSMap --> RegexM2
        macOSMap --> RegexM3
        macOSMap --> RegexM4
    end
    
    subgraph "Hook Executors"
        BoringM["invokeHookingFunction(<br/>boring_execute)"]
        PythonM["invokeHookingFunction(<br/>ssl_python_execute)"]
        CronetM["invokeHookingFunction(<br/>cronet_execute)"]
        
        RegexM1 --> BoringM
        RegexM2 --> PythonM
        RegexM3 --> BoringM
        RegexM4 --> CronetM
    end
    
    subgraph "Initialization Sequence"
        StepM1["1. hook_macOS_SSL_Libs()<br/>is_base_hook: true"]
        StepM2["2. hook_macOS_Dynamic_Loader()<br/>is_base_hook: false"]
        
        StepM1 -->|"Static enumeration"| StepM2
    end
    
    macOSEntry --> macOSMap
    macOSEntry --> StepM1
```

**Sources:** [agent/macos/macos_agent.ts:80-90]()

The macOS agent includes **Python-specific OpenSSL handling** not present in iOS. The registration at [macos_agent.ts:83]() includes a third parameter `"python"` for path-based filtering, allowing macOS to distinguish between system OpenSSL libraries and Python's bundled OpenSSL.

## Dynamic Loader Hooking Implementation

### dlopen Interception Mechanism

Both iOS and macOS hook the `dlopen` function in `libSystem.B.dylib` to intercept dynamically loaded libraries. The implementation is nearly identical between platforms.

```mermaid
sequenceDiagram
    participant App as "Target Application"
    participant LibSystem as "libSystem.B.dylib"
    participant DLOpen as "dlopen hook"
    participant Mapper as "module_library_mapping['darwin']"
    participant Executor as "Library-specific<br/>hook executor"
    
    App->>LibSystem: dlopen("libssl.dylib")
    LibSystem->>DLOpen: onEnter(args)
    Note over DLOpen: Store args[0].readCString()<br/>as this.moduleName
    
    LibSystem-->>DLOpen: onLeave(retval)
    
    DLOpen->>Mapper: Iterate mapping entries
    
    loop For each [regex, func, optionalPath] in mapping
        Mapper->>Mapper: Test regex against moduleName
        
        alt Regex matches
            alt optionalPath exists
                Mapper->>Mapper: Get module by name
                Mapper->>Mapper: Check if path contains optionalPath
                
                alt Path check fails
                    Mapper-->>Mapper: continue to next entry
                end
            end
            
            Mapper->>Executor: func(moduleName, is_base_hook)
            Note over Executor: Install SSL/TLS hooks<br/>for this library
        end
    end
    
    DLOpen-->>App: Return from dlopen
```

**Sources:** [agent/ios/ios_agent.ts:15-56](), [agent/macos/macos_agent.ts:15-71]()

### iOS dlopen Hook Implementation

The iOS implementation at [ios_agent.ts:25-49]() follows this pattern:

1. **Find Dynamic Loader** [ios_agent.ts:17-21](): Searches for `libSystem.B.dylib` in loaded modules using regex `/libSystem.B.dylib/`

2. **Attach Interceptor** [ios_agent.ts:25](): Uses `Interceptor.attach()` on the `dlopen` export

3. **Capture Module Name** [ios_agent.ts:26-28](): In `onEnter`, reads the first argument (library path) as a C string and stores it in `this.moduleName`

4. **Match and Hook** [ios_agent.ts:29-46](): In `onLeave`, iterates through `module_library_mapping["darwin"]` entries:
   - Tests module name against regex patterns
   - Executes matching hook functions with `func(moduleName, is_base_hook)`
   - Catches and logs errors via `devlog()`

5. **Log Completion** [ios_agent.ts:51](): Logs successful hook installation

**Sources:** [agent/ios/ios_agent.ts:15-56]()

### macOS dlopen Hook Implementation with Path Filtering

The macOS implementation at [macos_agent.ts:25-64]() includes additional **path-based filtering logic**:

```mermaid
graph TB
    onLeave["onLeave callback"]
    checkModule{"moduleName<br/>defined?"}
    iterateMap["Iterate module_library_mapping['darwin']"]
    testRegex{"Regex test<br/>moduleName?"}
    checkPath{"optionalPath<br/>exists?"}
    getModule["Process.getModuleByName(<br/>moduleName)"]
    pathContains{"mod.path includes<br/>optionalPath?"}
    executeHook["func(moduleName,<br/>is_base_hook)"]
    continueLoop["continue"]
    logSuccess["log('was loaded & will be hooked')"]
    catchError["devlog('dynamic loader error')"]
    
    onLeave --> checkModule
    checkModule -->|"No"| continueLoop
    checkModule -->|"Yes"| iterateMap
    iterateMap --> testRegex
    testRegex -->|"No match"| continueLoop
    testRegex -->|"Match"| checkPath
    checkPath -->|"No"| logSuccess
    checkPath -->|"Yes"| getModule
    getModule --> pathContains
    pathContains -->|"No"| continueLoop
    pathContains -->|"Yes"| logSuccess
    logSuccess --> executeHook
    executeHook -->|"Success"| continueLoop
    executeHook -->|"Error"| catchError
    catchError --> continueLoop
```

**Sources:** [agent/macos/macos_agent.ts:29-61]()

The path filtering at [macos_agent.ts:39-48]() allows macOS to differentiate Python's OpenSSL from other OpenSSL libraries. When an entry includes an optional third parameter (e.g., `"python"` at [macos_agent.ts:83]()), the code:

1. Attempts to retrieve the module using `Process.getModuleByName()`
2. Checks if `mod.path.toLowerCase()` contains the `optionalPath.toLowerCase()`
3. Skips the hook if the path check fails
4. Continues to the next mapping entry if module retrieval fails

## Supported SSL/TLS Libraries

### Library Support Matrix

| Library | iOS Support | macOS Support | Implementation |
|---------|-------------|---------------|----------------|
| **BoringSSL** | Keys only (keylog) | Keys only (keylog) | Callback hooking |
| **Cronet** | Keys only (keylog) | Keys only (keylog) | Pattern-based or callback |
| **Flutter** | Keys only (keylog) | Not registered | Pattern-based |
| **Python OpenSSL** | Not applicable | Keys only (keylog) | Path-filtered at [macos_agent.ts:83]() |
| **SecureTransport** | ❌ Not supported | ❌ Not supported | Apple native TLS |
| **Network.framework** | ❌ Not supported | ❌ Not supported | Modern Apple TLS |

**Sources:** [agent/ios/ios_agent.ts:66-69](), [agent/macos/macos_agent.ts:81-86](), [docs/libraries/index.md:7-24]()

### iOS Library Registration

The iOS library mapping at [ios_agent.ts:66-69]() registers three libraries:

```typescript
module_library_mapping[plattform_name] = [
    [/.*libboringssl\.dylib/, invokeHookingFunction(boring_execute)],
    [/.*cronet.*\.dylib/, invokeHookingFunction(cronet_execute)],
    [/.*flutter.*\.dylib/, invokeHookingFunction(flutter_execute)]
]
```

**Pattern Analysis:**

- `/.*libboringssl\.dylib/`: Matches any dylib with "libboringssl" in the name
- `/.*cronet.*\.dylib/`: Matches dylibs containing "cronet" anywhere in the name
- `/.*flutter.*\.dylib/`: Matches dylibs containing "flutter" anywhere in the name

**Sources:** [agent/ios/ios_agent.ts:66-69]()

### macOS Library Registration

The macOS library mapping at [macos_agent.ts:81-86]() includes Python-specific handling:

```typescript
module_library_mapping[plattform_name] = [
    [/.*libboringssl\.dylib/, invokeHookingFunction(boring_execute)],
    [/.*libssl.*\.dylib/, invokeHookingFunction(ssl_python_execute), "python"],
    [/.*libssl.*\.dylib/, invokeHookingFunction(boring_execute)],
    [/.*cronet.*\.dylib/, invokeHookingFunction(cronet_execute)]
]
```

**Order-Dependent Processing:**

1. **Line 82**: BoringSSL-specific libraries (highest priority)
2. **Line 83**: Python's OpenSSL (`ssl_python_execute`) - **requires path to contain "python"**
3. **Line 84**: Generic OpenSSL/BoringSSL libraries (fallback)
4. **Line 85**: Cronet libraries

The ordering is significant because the path filtering at line 83 prevents Python-specific hooks from being applied to system OpenSSL libraries. If line 83's path check fails, the module name continues to line 84's pattern, which matches the same regex but uses `boring_execute` instead.

**Sources:** [agent/macos/macos_agent.ts:81-86]()

### Comparison with Other Platforms

```mermaid
graph TB
    subgraph "Linux Platform"
        LinuxLibs["10+ libraries:<br/>OpenSSL, GnuTLS, NSS,<br/>WolfSSL, mbedTLS,<br/>MatrixSSL, S2N, Rustls,<br/>Go TLS, Cronet"]
        LinuxSupport["Full Support:<br/>Keys + Traffic"]
    end
    
    subgraph "Windows Platform"
        WinLibs["8+ libraries:<br/>Schannel/SSPI, OpenSSL,<br/>WolfSSL, GnuTLS,<br/>NSS, mbedTLS, Cronet"]
        WinSupport["Full Support:<br/>Keys + Traffic<br/>+ LSASS hooking"]
    end
    
    subgraph "iOS Platform"
        iOSLibs["3 libraries:<br/>BoringSSL, Cronet,<br/>Flutter"]
        iOSSupport["Keys Only<br/>No traffic interception"]
    end
    
    subgraph "macOS Platform"
        macOSLibs["4 libraries:<br/>BoringSSL, Python OpenSSL,<br/>Cronet"]
        macOSSupport["Keys Only<br/>No traffic interception"]
    end
    
    LinuxLibs --> LinuxSupport
    WinLibs --> WinSupport
    iOSLibs --> iOSSupport
    macOSLibs --> macOSSupport
```

**Sources:** [agent/linux/linux_agent.ts:86-100](), [agent/windows/windows_agent.ts:80-90](), [agent/ios/ios_agent.ts:66-69](), [agent/macos/macos_agent.ts:81-86]()

iOS and macOS have significantly **fewer supported libraries** than Linux or Windows due to:

1. **Key extraction only**: Full read/write traffic hooks are not implemented
2. **Apple ecosystem constraints**: SecureTransport and Network.framework are proprietary and not supported
3. **Limited third-party library adoption**: Most native Apple apps use Apple's TLS implementations

## Platform Detection and Differentiation

### Framework-Based Detection

While both iOS and macOS share the `"darwin"` platform identifier at the agent level, the system distinguishes them at the Python host level by detecting framework presence.

```mermaid
graph TB
    Detection["getDetailedPlatformInfo()"]
    BasePlatform{"Process.platform"}
    DarwinCheck["Platform: 'darwin'"]
    FrameworkDetect["Check for frameworks"]
    UIKit{"ObjC.classes.UIKit<br/>exists?"}
    AppKit{"ObjC.classes.NSAppKit<br/>exists?"}
    iOSIdentified["Platform: iOS"]
    macOSIdentified["Platform: macOS"]
    GenericDarwin["Platform: darwin<br/>(generic)"]
    
    Detection --> BasePlatform
    BasePlatform -->|"'darwin'"| DarwinCheck
    DarwinCheck --> FrameworkDetect
    FrameworkDetect --> UIKit
    UIKit -->|"Yes"| iOSIdentified
    UIKit -->|"No"| AppKit
    AppKit -->|"Yes"| macOSIdentified
    AppKit -->|"No"| GenericDarwin
```

**Sources:** Documentation references indicate framework detection, though implementation is in Python host code

### Shared Platform Characteristics

Despite framework differences, iOS and macOS agents share:

| Characteristic | Shared Implementation |
|----------------|----------------------|
| **Platform identifier** | `"darwin"` used in `module_library_mapping` key |
| **Socket library** | `libSystem.B.dylib` for both platforms |
| **Dynamic loader** | Both hook `dlopen` in `libSystem.B.dylib` |
| **Agent loader pattern** | Both call `ssl_library_loader()` with platform name |
| **Error handling** | Both use `devlog()` for loader errors |
| **Module enumeration** | Both use `getModuleNames()` from shared functions |

**Sources:** [agent/ios/ios_agent.ts:9-12](), [agent/macos/macos_agent.ts:9-12](), [agent/shared/shared_functions.js]()

## Limitations and Constraints

### Key Extraction Only

Both platforms are limited to **TLS key extraction** (keylog output) without plaintext traffic interception. This limitation exists because:

1. **No SSL_read/SSL_write hooks**: The platform-specific implementations do not install read/write interceptors
2. **No socket tracking**: File descriptor information is not extracted from SSL structures
3. **Callback-based approach**: Only key material callbacks are hooked (e.g., `SSL_CTX_set_keylog_callback` in BoringSSL)

**Impact on Output:**

| Output Type | iOS/macOS Support | Notes |
|-------------|-------------------|-------|
| **Keylog (NSS Key Log format)** | ✅ Fully supported | Master secrets, client randoms |
| **PCAP with decrypted traffic** | ❌ Not available | Would require read/write hooks |
| **Socket metadata (IP:port)** | ❌ Not available | FD tracking not implemented |
| **JSON metadata** | ⚠️ Partial | Only library detection info |

**Sources:** [docs/platforms/ios.md:1-7](), [docs/platforms/macos.md:1-7]()

### Unsupported Apple Native Libraries

```mermaid
graph LR
    subgraph "Unsupported Apple TLS Stack"
        SecureTransport["SecureTransport<br/>(Legacy)"]
        NetworkFramework["Network.framework<br/>(Modern)"]
        SecKeychain["Security.framework"]
        
        SecureTransport --> AppleProblems["Why Not Supported:<br/>- Proprietary implementation<br/>- No symbol exports<br/>- Closed-source<br/>- Dynamic key handling"]
        NetworkFramework --> AppleProblems
        SecKeychain --> AppleProblems
    end
    
    subgraph "Supported Alternative Stack"
        BoringSSL["BoringSSL<br/>(Chrome, Flutter)"]
        Cronet["Cronet<br/>(Chromium network)"]
        OpenSSL["OpenSSL<br/>(macOS Python only)"]
        
        BoringSSL --> Workarounds["Available Hooks:<br/>- SSL_CTX_set_keylog_callback<br/>- Pattern-based detection<br/>- Open-source visibility"]
        Cronet --> Workarounds
        OpenSSL --> Workarounds
    end
```

**Sources:** [docs/platforms/ios.md:195-203](), [docs/platforms/macos.md:199-211]()

### Applications Affected by Limitations

**Cannot Be Analyzed:**

- **iOS**: Safari, Mail, Messages, FaceTime, most App Store apps using native TLS
- **macOS**: Safari, Mail, Messages, FaceTime, System Preferences, App Store apps using SecureTransport

**Can Be Analyzed:**

- **iOS**: Chrome, Flutter apps, apps using embedded BoringSSL
- **macOS**: Chrome, Edge, Brave, Python applications, Flutter apps, apps using BoringSSL

**Sources:** [docs/platforms/ios.md:157-189](), [docs/platforms/macos.md:241-308]()

### Technical Reasons for Limitations

The limitations stem from architectural differences in Apple's TLS implementation:

1. **Closed-Source**: SecureTransport source code is not publicly available, making pattern-based hooking infeasible
2. **Framework Integration**: Network.framework is tightly integrated with iOS/macOS system services
3. **No Symbol Exports**: Apple libraries don't export hookable TLS key functions
4. **Security Hardening**: Apple's code signing and runtime protections prevent easy instrumentation
5. **Keychain Integration**: Keys may be stored in Keychain, not in process memory

**Sources:** [docs/platforms/ios.md:195-241](), [docs/platforms/macos.md:199-261]()

## File Structure and Code Organization

### iOS Implementation Files

```mermaid
graph TB
    subgraph "iOS Agent Directory: agent/ios/"
        iOSMain["ios_agent.ts<br/>Main agent implementation"]
        iOSBoringSSL["openssl_boringssl_ios.js<br/>BoringSSL hooks"]
        iOSCronet["cronet_ios.js<br/>Cronet hooks"]
        iOSFlutter["flutter_ios.js<br/>Flutter hooks"]
        
        iOSMain -->|"imports"| iOSBoringSSL
        iOSMain -->|"imports"| iOSCronet
        iOSMain -->|"imports"| iOSFlutter
    end
    
    subgraph "Shared Infrastructure"
        SharedStructs["shared/shared_structures.js<br/>module_library_mapping,<br/>ModuleHookingType"]
        SharedFuncs["shared/shared_functions.js<br/>ssl_library_loader(),<br/>invokeHookingFunction()"]
        UtilLog["util/log.js<br/>log(), devlog()"]
        
        iOSMain -->|"imports"| SharedStructs
        iOSMain -->|"imports"| SharedFuncs
        iOSMain -->|"imports"| UtilLog
    end
    
    subgraph "Key Functions Exported"
        Export1["load_ios_hooking_agent()"]
        Export2["socket_library"]
        
        iOSMain -.->|"exports"| Export1
        iOSMain -.->|"exports"| Export2
    end
```

**Sources:** [agent/ios/ios_agent.ts:1-73]()

### macOS Implementation Files

```mermaid
graph TB
    subgraph "macOS Agent Directory: agent/macos/"
        macOSMain["macos_agent.ts<br/>Main agent implementation"]
        macOSBoringSSL["openssl_boringssl_macos.js<br/>BoringSSL hooks"]
        macOSCronet["cronet_macos.js<br/>Cronet hooks"]
        
        macOSMain -->|"imports"| macOSBoringSSL
        macOSMain -->|"imports"| macOSCronet
    end
    
    subgraph "Shared Infrastructure"
        SharedStructsM["shared/shared_structures.js<br/>module_library_mapping,<br/>ModuleHookingType"]
        SharedFuncsM["shared/shared_functions.js<br/>ssl_library_loader(),<br/>invokeHookingFunction()"]
        UtilLogM["util/log.js<br/>log(), devlog()"]
        
        macOSMain -->|"imports"| SharedStructsM
        macOSMain -->|"imports"| SharedFuncsM
        macOSMain -->|"imports"| UtilLogM
    end
    
    subgraph "Key Functions Exported"
        ExportM1["load_macos_hooking_agent()"]
        ExportM2["socket_library"]
        
        macOSMain -.->|"exports"| ExportM1
        macOSMain -.->|"exports"| ExportM2
    end
```

**Sources:** [agent/macos/macos_agent.ts:1-90]()

### Import Dependencies

**iOS Agent Imports** [ios_agent.ts:1-6]():

```typescript
import { module_library_mapping, ModuleHookingType } from "../shared/shared_structures.js";
import { log, devlog } from "../util/log.js";
import { getModuleNames, ssl_library_loader, invokeHookingFunction } from "../shared/shared_functions.js";
import { boring_execute } from "./openssl_boringssl_ios.js";
import { cronet_execute } from "./cronet_ios.js"
import { flutter_execute } from "./flutter_ios.js"
```

**macOS Agent Imports** [macos_agent.ts:1-6]():

```typescript
import { module_library_mapping, ModuleHookingType } from "../shared/shared_structures.js";
import { log, devlog } from "../util/log.js";
import { getModuleNames, ssl_library_loader, invokeHookingFunction } from "../shared/shared_functions.js";
import { boring_execute, ssl_python_execute } from "./openssl_boringssl_macos.js";
import { cronet_execute } from "./cronet_macos.js";
```

**Key Difference**: macOS imports `ssl_python_execute` from its BoringSSL module, which iOS does not have.

**Sources:** [agent/ios/ios_agent.ts:1-6](), [agent/macos/macos_agent.ts:1-6]()

### Shared Function Usage

Both platforms rely heavily on shared functions from `shared_functions.js`:

| Function | Purpose | Used At |
|----------|---------|---------|
| `getModuleNames()` | Enumerate loaded modules | [ios_agent.ts:16](), [macos_agent.ts:10]() |
| `ssl_library_loader()` | Static library enumeration | [ios_agent.ts:61](), [macos_agent.ts:75]() |
| `invokeHookingFunction()` | Wrapper for hook executors | [ios_agent.ts:67-69](), [macos_agent.ts:82-85]() |

The `invokeHookingFunction()` utility wraps library-specific hook functions and returns them in the correct format for `module_library_mapping`, ensuring consistent error handling and logging across all libraries.

**Sources:** [agent/ios/ios_agent.ts:59-73](), [agent/macos/macos_agent.ts:74-90](), [agent/shared/shared_functions.js]()

### Comparison with Other Platform Agents

```mermaid
graph TB
    subgraph "Platform Complexity Comparison"
        LinuxAgent["Linux Agent<br/>agent/linux/linux_agent.ts<br/>- 10 library imports<br/>- libc socket library<br/>- libdl*.so dynamic loader"]
        
        WindowsAgent["Windows Agent<br/>agent/windows/windows_agent.ts<br/>- 8 library imports<br/>- WS2_32.dll socket library<br/>- KERNELBASE.dll loader<br/>- LSASS agent variant"]
        
        AndroidAgent["Android Agent<br/>agent/android/android_agent.ts<br/>- Java + Native layers<br/>- android_dlopen_ext hook<br/>- Complex multi-layer hooking"]
        
        iOSAgentCmp["iOS Agent<br/>agent/ios/ios_agent.ts<br/>- 3 library imports<br/>- libSystem.B.dylib<br/>- Simplest implementation"]
        
        macOSAgentCmp["macOS Agent<br/>agent/macos/macos_agent.ts<br/>- 3 library imports<br/>- libSystem.B.dylib<br/>- Python path filtering"]
    end
    
    LinuxAgent -->|"Most libraries"| Complexity["Complexity Ranking"]
    WindowsAgent -->|"LSASS dual-hook"| Complexity
    AndroidAgent -->|"Dual-layer"| Complexity
    iOSAgentCmp -->|"Simplest"| Complexity
    macOSAgentCmp -->|"Simple + Python"| Complexity
```

**Sources:** [agent/linux/linux_agent.ts](), [agent/windows/windows_agent.ts](), [agent/android/android_agent.ts](), [agent/ios/ios_agent.ts](), [agent/macos/macos_agent.ts]()

iOS has the **simplest agent implementation** among all platforms, with only 73 lines of code and 3 supported libraries. macOS is slightly more complex due to Python-specific OpenSSL handling. This simplicity reflects the limited support scope (keylog only) and lack of native Apple TLS support.

---

# Page: SSL/TLS Library Support

# SSL/TLS Library Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/android/openssl_boringssl_android.ts](agent/android/openssl_boringssl_android.ts)
- [agent/ios/openssl_boringssl_ios.ts](agent/ios/openssl_boringssl_ios.ts)
- [agent/linux/openssl_boringssl_linux.ts](agent/linux/openssl_boringssl_linux.ts)
- [agent/macos/openssl_boringssl_macos.ts](agent/macos/openssl_boringssl_macos.ts)
- [agent/shared/shared_functions.ts](agent/shared/shared_functions.ts)
- [agent/ssl_lib/openssl_boringssl.ts](agent/ssl_lib/openssl_boringssl.ts)
- [agent/windows/openssl_boringssl_windows.ts](agent/windows/openssl_boringssl_windows.ts)
- [docs/libraries/index.md](docs/libraries/index.md)
- [docs/platforms/index.md](docs/platforms/index.md)
- [docs/platforms/ios.md](docs/platforms/ios.md)
- [docs/platforms/macos.md](docs/platforms/macos.md)
- [docs/platforms/windows.md](docs/platforms/windows.md)

</details>



This page provides a comprehensive overview of friTap's SSL/TLS library support architecture, detection mechanisms, and platform-specific implementations. friTap supports a wide range of SSL/TLS libraries through a flexible multi-strategy hooking system that adapts to different platforms, library implementations, and code obfuscation techniques.

For detailed information about specific libraries, see:
- [OpenSSL and BoringSSL](#5.1) - Most widely used SSL/TLS libraries
- [Platform-Specific Libraries](#5.2) - Native platform implementations (Schannel, Conscrypt, SecureTransport)
- [Modern TLS Libraries](#5.3) - Rust, AWS, and specialized implementations
- [Cronet and Flutter](#5.4) - Mobile framework-specific handling

For platform-specific considerations, see [Platform Support](#4).

---

## Library Support Matrix

friTap's support varies by platform and library. The following table shows the current support status:

| Library | Linux | Windows | macOS | Android | iOS | Implementation Strategy |
|---------|-------|---------|-------|---------|-----|------------------------|
| **OpenSSL** | Full | R/W | Keys | Full | Keys | Symbol + Pattern |
| **BoringSSL** | Full | R/W | Keys | Full | Keys | Symbol + Callback |
| **NSS** | Full | R/W | TBI | Full | TBI | Symbol-based |
| **GnuTLS** | Full | R/W | TBI | Full | TBI | Symbol-based |
| **WolfSSL** | Full | R/W | TBI | Full | TBI | Symbol-based |
| **mbedTLS** | R/W | R/W | TBI | R/W | TBI | Symbol-based |
| **Schannel** | ✗ | Full | ✗ | ✗ | ✗ | LSASS hooking |
| **Conscrypt** | TBA | TBA | TBA | Full | TBA | Java + Native |
| **S2N-TLS** | Full | ✗ | TBA | Full | ✗ | Symbol-based |
| **Rustls** | Keys | TBI | TBI | Keys | TBI | Pattern-based |
| **Go TLS** | Full | Full | Full | Full | Full | Pattern-based |
| **Cronet** | Full | Full | Full | Full | Full | Pattern-based |
| **Flutter** | TBI | TBI | TBI | Full | Full | Pattern-based |

**Legend:**
- **Full** = Key extraction + plaintext traffic interception
- **R/W** = Read/Write hooks only (plaintext traffic without keys)
- **Keys** = Key extraction only (keylog)
- **TBI** = To Be Implemented
- **TBA** = To Be Analyzed
- **✗** = Not applicable/supported on platform

Sources: [docs/libraries/index.md:1-52]()

---

## Library Detection and Loading Architecture

### Overview

friTap uses a multi-stage detection and loading system implemented in the Frida agent that runs inside the target process. The system identifies loaded SSL/TLS libraries, matches them to appropriate hooking handlers, and installs hooks using the optimal strategy for each library.

### Library Loader Architecture

```mermaid
graph TB
    subgraph "Platform Agent Entry"
        PlatformLoader["Platform-specific agent<br/>(e.g., linux_agent.ts)"]
        ModuleList["Process.enumerateModules()"]
    end
    
    subgraph "Module Detection"
        SSLLoader["ssl_library_loader()<br/>shared_functions.ts"]
        ModuleMapping["module_library_mapping<br/>{regex: [handler, type]}"]
        RegexMatch["Pattern matching<br/>new RegExp(pattern).test(name)"]
    end
    
    subgraph "Library Handlers"
        OpenSSLHandler["OpenSSL_BoringSSL_*<br/>Platform-specific class"]
        NSSHandler["NSS_*<br/>Handler"]
        GnuTLSHandler["GnuTLS_*<br/>Handler"]
        SchannelHandler["Schannel_Windows<br/>LSASS hooking"]
        ConscryptHandler["Conscrypt_Android<br/>Java + Native"]
        PatternHandler["PatternBasedHooking<br/>Memory scanning"]
    end
    
    subgraph "Hooking Execution"
        SymbolHook["Symbol-based<br/>Module.getExportByName()"]
        PatternHook["Pattern-based<br/>Memory.scan()"]
        OffsetHook["Offset-based<br/>Base + offset"]
        ReadAddresses["readAddresses()<br/>Resolve function pointers"]
    end
    
    PlatformLoader --> ModuleList
    ModuleList --> SSLLoader
    SSLLoader --> ModuleMapping
    ModuleMapping --> RegexMatch
    
    RegexMatch --> OpenSSLHandler
    RegexMatch --> NSSHandler
    RegexMatch --> GnuTLSHandler
    RegexMatch --> SchannelHandler
    RegexMatch --> ConscryptHandler
    RegexMatch --> PatternHandler
    
    OpenSSLHandler --> ReadAddresses
    NSSHandler --> ReadAddresses
    GnuTLSHandler --> ReadAddresses
    
    ReadAddresses --> SymbolHook
    OpenSSLHandler --> PatternHook
    PatternHandler --> PatternHook
    SchannelHandler --> OffsetHook
    
    SymbolHook --> Execute["install_plaintext_read_hook()<br/>install_plaintext_write_hook()<br/>install_tls_keys_callback_hook()"]
    PatternHook --> Execute
    OffsetHook --> Execute
```

Sources: [agent/shared/shared_functions.ts:21-64]()

### Core Loader Function

The `ssl_library_loader()` function is the central dispatcher for library hooking:

```typescript
// agent/shared/shared_functions.ts:21-64
ssl_library_loader(
    plattform_name: string,                      // "Linux" | "Windows" | "Android" | "iOS" | "macOS"
    module_library_mapping: { [key: string]: Array<[any, ModuleHookingType, string?]> },
    moduleNames: Array<string>,                  // List of loaded module names
    plattform_os: string,
    is_base_hook: boolean                        // true = startup, false = dynamic load
)
```

**Execution Flow:**
1. Iterate through `module_library_mapping[platform_name]` patterns
2. For each module name, test against regex patterns
3. If match found, invoke associated hooking function
4. Optional path filter for module disambiguation

Sources: [agent/shared/shared_functions.ts:21-64]()

---

## Module Library Mapping

Each platform agent defines a `module_library_mapping` dictionary that maps library name patterns (regex) to hooking functions. This mapping drives the library detection system.

### Mapping Structure

```mermaid
graph LR
    subgraph "module_library_mapping Data Structure"
        Platform["Platform key<br/>'Linux' | 'Windows' | 'Android'"]
        ArrayEntry["Array of tuples:<br/>[regex, handler_func, path_filter?]"]
    end
    
    subgraph "Tuple Components"
        Regex["regex: RegExp pattern<br/>e.g., /libssl.*\.so/"]
        Handler["handler_func: Function<br/>e.g., boring_execute"]
        PathFilter["path_filter?: string<br/>Optional module path filter"]
    end
    
    subgraph "Handler Functions"
        BoringExec["boring_execute(moduleName, is_base_hook)"]
        NSSExec["nss_execute(moduleName, is_base_hook)"]
        GnuTLSExec["gnutls_execute(moduleName, is_base_hook)"]
        ConscryptExec["conscrypt_execute(moduleName, is_base_hook)"]
    end
    
    Platform --> ArrayEntry
    ArrayEntry --> Regex
    ArrayEntry --> Handler
    ArrayEntry --> PathFilter
    
    Handler --> BoringExec
    Handler --> NSSExec
    Handler --> GnuTLSExec
    Handler --> ConscryptExec
    
    BoringExec --> InstallHooks["Install hooks:<br/>read/write/keylog"]
    NSSExec --> InstallHooks
    GnuTLSExec --> InstallHooks
    ConscryptExec --> InstallHooks
```

Sources: [agent/shared/shared_functions.ts:21-64]()

### Example: Linux Module Mapping

Linux platforms use pattern matching to identify OpenSSL/BoringSSL variants, NSS, GnuTLS, and other libraries:

```
module_library_mapping["Linux"] = [
    [/libssl\.so.*/, boring_execute],                    // Standard OpenSSL
    [/libssl\..*/, boring_execute],                      // OpenSSL variants
    [/libboringssl\.so/, boring_execute],                // Explicit BoringSSL
    [/.*libssl.*\.so/, boring_execute],                  // Catch-all SSL
    [/.*libnspr.*\.so/, nss_execute],                    // NSS (via NSPR)
    [/.*libgnutls.*\.so/, gnutls_execute],               // GnuTLS
    [/.*libwolfssl.*\.so/, wolfssl_execute],             // WolfSSL
    [/_ssl.*\.so/, ssl_python_execute, "/lib/python"]    // Python SSL (with path filter)
]
```

The path filter in the last entry ensures Python's bundled OpenSSL is handled separately from system OpenSSL.

Sources: [agent/shared/shared_functions.ts:21-64]()

---

## Three Interception Points

friTap hooks SSL/TLS libraries at three critical points to capture both plaintext traffic and cryptographic key material:

### Interception Architecture

| Hook Type | Purpose | Functions Hooked | Data Captured |
|-----------|---------|-----------------|---------------|
| **Read Hooks** | Incoming traffic | `SSL_read`, `SSL_read_ex`, `PR_Read` | Plaintext received data |
| **Write Hooks** | Outgoing traffic | `SSL_write`, `SSL_write_ex`, `PR_Write` | Plaintext transmitted data |
| **Key Hooks** | TLS secrets | `SSL_CTX_set_keylog_callback`, `ssl_log_secret` | Master secrets, client/server randoms |

### OpenSSL/BoringSSL Hook Implementation

```mermaid
graph TB
    subgraph "OpenSSL_BoringSSL Base Class"
        Constructor["constructor(moduleName, socket_library,<br/>is_base_hook, library_method_mapping)"]
        ReadAddressesFunc["readAddresses()<br/>Resolve function pointers"]
        KeylogCallback["keylog_callback: NativeCallback<br/>Sends keylog messages"]
    end
    
    subgraph "Hook Installation Methods"
        InstallRead["install_plaintext_read_hook()<br/>Interceptor.attach(SSL_read)"]
        InstallWrite["install_plaintext_write_hook()<br/>Interceptor.attach(SSL_write)"]
        InstallKeylog["install_tls_keys_callback_hook()<br/>Interceptor.attach(SSL_new)"]
        InstallOpenSSLKey["install_openssl_key_extraction_hook()<br/>Pattern-based ssl_log_secret hook"]
    end
    
    subgraph "Runtime Execution"
        OnEnterRead["onEnter: Extract fd, socket info"]
        OnLeaveRead["onLeave: Capture plaintext buffer"]
        OnEnterWrite["onEnter: Capture plaintext buffer"]
        SendMessage["send(message, data)<br/>to Python host"]
    end
    
    subgraph "Helper Functions"
        GetFD["SSL_get_fd(ssl_ptr)<br/>Extract socket file descriptor"]
        GetSession["SSL_get_session(ssl_ptr)"]
        GetSessionID["getSslSessionId(ssl_ptr)<br/>Extract session identifier"]
        GetPortsAddr["getPortsAndAddresses(fd)<br/>src/dst IP:port via getsockname/getpeername"]
    end
    
    Constructor --> ReadAddressesFunc
    ReadAddressesFunc --> InstallRead
    ReadAddressesFunc --> InstallWrite
    ReadAddressesFunc --> InstallKeylog
    
    InstallRead --> OnEnterRead
    OnEnterRead --> GetFD
    GetFD --> GetPortsAddr
    OnEnterRead --> GetSessionID
    OnLeaveRead --> SendMessage
    
    InstallWrite --> OnEnterWrite
    OnEnterWrite --> GetFD
    GetFD --> GetPortsAddr
    OnEnterWrite --> GetSessionID
    OnEnterWrite --> SendMessage
    
    InstallKeylog --> KeylogCallback
    KeylogCallback --> SendMessage
```

Sources: [agent/ssl_lib/openssl_boringssl.ts:64-568]()

### Read Hook Implementation Details

The `install_plaintext_read_hook()` method intercepts `SSL_read` to capture incoming plaintext data:

**Function Signature:** `SSL_read(SSL *ssl, void *buf, int num)`

**Hook Behavior:**
1. **onEnter:** Extract file descriptor via `SSL_get_fd(ssl)`, obtain socket metadata via `getPortsAndAddresses(fd)`, extract session ID
2. **onLeave:** Read plaintext data from buffer using `buf.readByteArray(retval)`, send to Python host with metadata

Sources: [agent/ssl_lib/openssl_boringssl.ts:190-258]()

### Write Hook Implementation Details

The `install_plaintext_write_hook()` method intercepts `SSL_write` to capture outgoing plaintext data:

**Function Signature:** `SSL_write(SSL *ssl, const void *buf, int num)`

**Hook Behavior:**
1. **onEnter:** Extract file descriptor, obtain socket metadata, extract session ID, capture plaintext data from buffer before encryption, send immediately

Sources: [agent/ssl_lib/openssl_boringssl.ts:262-330]()

### Key Extraction via Callback

The `install_tls_keys_callback_hook()` method injects a keylog callback to capture TLS master secrets:

**Mechanism:**
1. Intercept `SSL_new(SSL_CTX *ctx)` to capture new SSL object creation
2. Call `SSL_CTX_set_keylog_callback(ctx, keylog_callback)` to install custom callback
3. Custom callback invoked by OpenSSL/BoringSSL during key derivation
4. Callback reads keylog line (format: `CLIENT_RANDOM <random> <secret>`) and sends to Python host

**Alternative Hook:** For applications that set their own keylog callback, friTap also intercepts `SSL_CTX_set_keylog_callback()` and attaches to the application's callback.

Sources: [agent/ssl_lib/openssl_boringssl.ts:332-343](), [agent/android/openssl_boringssl_android.ts:12-66]()

---

## Address Resolution Strategies

friTap uses multiple strategies to resolve function addresses, adapting to different binary configurations:

### Resolution Hierarchy

```mermaid
graph TD
    Start["Function address resolution"]
    
    CheckOffsets{"Manual offsets<br/>provided?"}
    LoadOffsets["Load from offsets.json<br/>Base address + offset"]
    
    CheckSymbols{"Symbols<br/>available?"}
    SymbolResolve["Module.getExportByName()<br/>Symbol-based resolution"]
    
    CheckPatterns{"Patterns<br/>provided?"}
    PatternResolve["Memory.scan()<br/>Pattern-based scanning"]
    
    Fallback["Use default patterns<br/>or fail gracefully"]
    
    Execute["Install hooks using<br/>resolved addresses"]
    
    Start --> CheckOffsets
    CheckOffsets -->|Yes| LoadOffsets
    CheckOffsets -->|No| CheckSymbols
    
    LoadOffsets --> Execute
    
    CheckSymbols -->|Yes| SymbolResolve
    CheckSymbols -->|No| CheckPatterns
    
    SymbolResolve --> Execute
    
    CheckPatterns -->|Yes| PatternResolve
    CheckPatterns -->|No| Fallback
    
    PatternResolve --> Execute
    Fallback --> Execute
```

### Symbol-Based Resolution

The primary address resolution method uses `readAddresses()` to look up exported symbols:

```typescript
// agent/shared/shared_functions.ts:132-176
readAddresses(moduleName: string, library_method_mapping: { [key: string]: Array<string> }):
    { [library_name: string]: { [functionName: string]: NativePointer } }
```

**Process:**
1. Use `ApiResolver("module")` to query module exports
2. For each function in mapping, execute query: `"exports:" + library_name + "!" + method`
3. Handle multiple matches by selecting exact name match
4. Return dictionary of `{functionName: NativePointer}`

**Example Query:** `"exports:*libssl.so*!SSL_read"` resolves to the address of `SSL_read` in any module matching `libssl.so`.

Sources: [agent/shared/shared_functions.ts:132-176]()

### Offset-Based Resolution

When symbols are stripped or unavailable, friTap can use manual offset configuration:

```typescript
// Check if offsets are provided
if (offsets != "{OFFSETS}" && offsets.openssl != null) {
    const libraryBaseAddress = getBaseAddress(moduleName)
    for (const method of Object.keys(offsets.openssl)) {
        this.addresses[this.moduleName][method] = 
            offsets.openssl[method].absolute ? 
                ptr(offsets.openssl[method].address) : 
                libraryBaseAddress.add(ptr(offsets.openssl[method].address));
    }
}
```

**Offset Configuration Format:**
```json
{
  "openssl": {
    "SSL_read": {
      "address": "0x12340",
      "absolute": false
    },
    "SSL_write": {
      "address": "0x12450",
      "absolute": false
    }
  }
}
```

Sources: [agent/ssl_lib/openssl_boringssl.ts:136-160]()

### Pattern-Based Resolution

For stripped binaries, friTap uses byte pattern scanning to locate functions. See [Pattern-Based Hooking](#6.1) for detailed documentation.

Sources: [agent/linux/openssl_boringssl_linux.ts:95-120]()

---

## Platform-Specific Implementations

friTap provides platform-specific subclasses of the base `OpenSSL_BoringSSL` class to handle platform differences:

### Class Hierarchy

| Base Class | Platform Subclasses | Key Differences |
|------------|---------------------|-----------------|
| `OpenSSL_BoringSSL` | `OpenSSL_BoringSSL_Linux` | Pattern-based `ssl_log_secret` hooking |
| | `OpenSSL_BoringSSL_Windows` | No keylog callback support (R/W only) |
| | `OpenSSL_BoringSSL_Android` | Conscrypt support, additional Java hooks |
| | `OpenSSL_BoringSSL_iOS` | Keylog only via offset-based callback injection |
| | `OpenSSL_BoringSSL_MacOS` | Keylog only via offset-based callback injection |
| | `OpenSSL_From_Python_*` | Specialized handling for Python's `_ssl` module |

### Linux Implementation

**File:** [agent/linux/openssl_boringssl_linux.ts:1-265]()

**Key Features:**
- Full plaintext traffic interception (R/W)
- Pattern-based `ssl_log_secret` hooking for OpenSSL key extraction
- Support for `SSL_read_ex` / `SSL_write_ex` (OpenSSL 1.1.1+)
- Default byte patterns for x64, x86, arm64, arm architectures

**Unique Method:** `install_openssl_key_extraction_hook()` uses `PatternBasedHooking` class to locate and hook the internal `ssl_log_secret()` function.

Sources: [agent/linux/openssl_boringssl_linux.ts:8-135]()

### Windows Implementation

**File:** [agent/windows/openssl_boringssl_windows.ts:1-156]()

**Key Features:**
- Plaintext traffic interception (R/W)
- **No keylog callback support** - `SSL_CTX_set_keylog_callback` not exported by default on Windows OpenSSL builds
- For native Windows TLS, see Schannel/LSASS hooking in [Platform-Specific Libraries](#5.2)

**Limitation:** Windows OpenSSL builds often don't export `SSL_CTX_set_keylog_callback`, limiting friTap to traffic capture without key extraction.

Sources: [agent/windows/openssl_boringssl_windows.ts:6-143]()

### Android Implementation

**File:** [agent/android/openssl_boringssl_android.ts:1-121]()

**Key Features:**
- Full support (keys + traffic)
- Standard keylog callback installation via `SSL_new` and `SSL_CTX_new`
- Separate `install_conscrypt_tls_keys_callback_hook()` for Conscrypt-specific handling
- Hooks application-provided keylog callbacks for compatibility

**Execution Methods:**
- `execute_hooks()` - Full OpenSSL/BoringSSL support
- `execute_conscrypt_hooks()` - Conscrypt-only keylog extraction

Sources: [agent/android/openssl_boringssl_android.ts:6-121]()

### iOS/macOS Implementation

**Files:** 
- [agent/ios/openssl_boringssl_ios.ts:1-84]()
- [agent/macos/openssl_boringssl_macos.ts:1-194]()

**Key Features:**
- **Keylog extraction only** - No plaintext traffic interception
- Offset-based keylog callback injection using `SSL_CTX_set_info_callback` hook
- Dynamic offset calculation based on `kCFCoreFoundationVersionNumber`
- Separate `OpenSSL_From_Python_*` classes for Python applications

**Limitation:** Cannot extract socket file descriptors from SSL objects on Darwin platforms, preventing traffic interception.

**Callback Offset Table (iOS/macOS):**

| Foundation Version | iOS Version | Callback Offset |
|-------------------|-------------|-----------------|
| < 1751.108 | < 14 | 0x2A8 |
| 1751.108 - 1854 | 14.x | 0x2B8 |
| 1854 - 1946.102 | 15.x | 0x2F8 |
| 1946.102 - 1979.1 | 16.x | 0x300 |
| > 1979.1 | 17.x | 0x308 (iOS), 0x2F8 (macOS) |

Sources: [agent/ios/openssl_boringssl_ios.ts:9-69](), [agent/macos/openssl_boringssl_macos.ts:9-167]()

---

## Socket Metadata Extraction

friTap extracts socket connection information to correlate TLS traffic with network endpoints. This metadata is critical for PCAP reconstruction and traffic analysis.

### Socket Information Flow

```mermaid
graph LR
    subgraph "SSL Object"
        SSLPtr["SSL *ssl pointer"]
        GetFD["SSL_get_fd(ssl)<br/>Returns file descriptor"]
    end
    
    subgraph "Socket Library Functions"
        GetPeerName["getpeername(fd, addr, addrlen)<br/>Remote endpoint"]
        GetSockName["getsockname(fd, addr, addrlen)<br/>Local endpoint"]
        Ntohs["ntohs(port)<br/>Network to host byte order"]
        Ntohl["ntohl(addr)<br/>Network to host byte order"]
    end
    
    subgraph "Extracted Metadata"
        SrcAddr["src_addr: IP address"]
        SrcPort["src_port: Port number"]
        DstAddr["dst_addr: IP address"]
        DstPort["dst_port: Port number"]
        Family["ss_family: AF_INET | AF_INET6"]
    end
    
    subgraph "Message Structure"
        Message["message = {<br/>  src_addr, src_port,<br/>  dst_addr, dst_port,<br/>  ss_family,<br/>  ssl_session_id,<br/>  function: 'SSL_read' | 'SSL_write',<br/>  contentType: 'datalog'<br/>}"]
    end
    
    SSLPtr --> GetFD
    GetFD --> GetPeerName
    GetFD --> GetSockName
    
    GetPeerName --> Ntohs
    GetPeerName --> Ntohl
    GetSockName --> Ntohs
    GetSockName --> Ntohl
    
    Ntohs --> SrcPort
    Ntohs --> DstPort
    Ntohl --> SrcAddr
    Ntohl --> DstAddr
    GetPeerName --> Family
    
    SrcAddr --> Message
    SrcPort --> Message
    DstAddr --> Message
    DstPort --> Message
    Family --> Message
```

### getPortsAndAddresses Function

The core socket metadata extraction function:

```typescript
// agent/shared/shared_functions.ts:260-335
getPortsAndAddresses(
    sockfd: number,
    isRead: boolean,
    methodAddresses: { [key: string]: NativePointer },
    enable_default_fd: boolean
): { [key: string]: string | number }
```

**Process:**
1. Check if `sockfd` is in `unwantedFDs` set (non-IP sockets)
2. Call `getsockname()` for local endpoint
3. Call `getpeername()` for remote endpoint
4. Parse `sockaddr` structure based on address family (AF_INET or AF_INET6)
5. Convert network byte order to host byte order
6. Handle IPv6-mapped IPv4 addresses
7. Return metadata dictionary or null for unsupported address families

**Default Socket Fallback:** When `enable_default_fd` is true and socket extraction fails, friTap uses dummy values (`127.0.0.1:1234` ↔ `127.0.0.1:2345`) to maintain functionality.

Sources: [agent/shared/shared_functions.ts:260-335]()

---

## Library Method Mapping

Each platform-specific `OpenSSL_BoringSSL` subclass defines a `library_method_mapping` that specifies which functions to resolve from which modules:

### Linux Example

```typescript
// agent/ssl_lib/openssl_boringssl.ts:84-95
library_method_mapping[`*${moduleName}*`] = [
    "SSL_read", "SSL_write",              // Traffic interception
    "SSL_get_fd",                         // Socket extraction
    "SSL_get_session", "SSL_SESSION_get_id",  // Session tracking
    "SSL_new",                            // Context creation hook
    "SSL_CTX_set_keylog_callback"        // Keylog installation
]
library_method_mapping[`*${socket_library}*`] = [
    "getpeername", "getsockname",         // Socket metadata
    "ntohs", "ntohl"                      // Byte order conversion
]
```

**Extended Functions (OpenSSL 1.1.1+):**
- `SSL_read_ex` / `SSL_write_ex` - Added if symbol available
- `SSL_CTX_new` - Added if symbol available

Sources: [agent/ssl_lib/openssl_boringssl.ts:84-122]()

### iOS/macOS Example (Limited)

```typescript
// agent/ios/openssl_boringssl_ios.ts:46-50
library_method_mapping[`*${moduleName}*`] = [
    "SSL_CTX_set_info_callback"  // Only callback hooking for keylog
]
// No socket library functions - traffic interception not supported
```

Sources: [agent/ios/openssl_boringssl_ios.ts:44-54]()

---

## Session Tracking

friTap extracts SSL session IDs to correlate multiple connections that reuse the same TLS session:

### Session ID Extraction

The `getSslSessionId()` method extracts the session identifier:

```typescript
// agent/ssl_lib/openssl_boringssl.ts:541-564
getSslSessionId(ssl: NativePointer): string
```

**Process:**
1. Call `SSL_get_session(ssl)` to obtain `SSL_SESSION*` pointer
2. Call `SSL_SESSION_get_id(session, &len)` to obtain session ID buffer and length
3. Read bytes from buffer and convert to hexadecimal string
4. Return session ID as uppercase hex string (e.g., `"59FD71B7B90202F359D89E66AE4E61247954E28431F6C6AC46625D472FF76336"`)

**Fallback:** When `enable_default_fd` is true and session is null, returns dummy session ID.

Sources: [agent/ssl_lib/openssl_boringssl.ts:541-564]()

---

## Dynamic Library Loading Hooks

friTap intercepts dynamic library loading functions to detect SSL/TLS libraries loaded at runtime:

### Loader Function Hooks

| Platform | Function Hooked | Module |
|----------|----------------|--------|
| Linux | `dlopen` | `libdl*.so` |
| Windows | `LoadLibraryExW` | `KERNELBASE.dll` |
| Android | `android_dlopen_ext` | `libdl.so` |
| macOS/iOS | `dlopen` | `libSystem.B.dylib` |

When a new module is loaded, friTap re-runs the library detection logic to hook newly available SSL/TLS libraries.

### Two-Phase Hooking

**Phase 1: Base Hooks (`is_base_hook = true`)**
- Run at agent initialization
- Enumerate all currently loaded modules
- Install hooks on detected libraries
- Store resolved addresses in `globalThis.init_addresses`

**Phase 2: Dynamic Hooks (`is_base_hook = false`)**
- Triggered by loader function interception
- Re-run library detection on newly loaded modules
- Use stored addresses from Phase 1 as fallback if resolution fails

Sources: [agent/shared/shared_functions.ts:21-64]()

---

## Key Extraction Mechanisms

friTap uses different mechanisms for key extraction depending on the library and platform:

### Keylog Callback (Preferred)

**Supported:** OpenSSL, BoringSSL, modern libraries with callback support

**Mechanism:**
1. Hook `SSL_new()` or `SSL_CTX_new()` to intercept SSL context creation
2. Inject custom keylog callback via `SSL_CTX_set_keylog_callback(ctx, callback)`
3. Callback invoked during TLS handshake with keylog line
4. Parse and send keylog message to Python host

**Message Format:**
```
CLIENT_RANDOM <64-char-hex-random> <64/96-char-hex-secret>
```

Sources: [agent/android/openssl_boringssl_android.ts:12-66]()

### Pattern-Based ssl_log_secret Hooking

**Supported:** OpenSSL on Linux

**Mechanism:**
1. Use byte pattern scanning to locate internal `ssl_log_secret()` function
2. Hook function with `Interceptor.attach()`
3. Extract parameters: `label`, `ssl` (for client_random), `secret`, `secret_len`
4. Manually construct keylog line from parameters
5. Send keylog message

**Pattern Architecture:** See `install_openssl_key_extraction_hook()` in [agent/linux/openssl_boringssl_linux.ts:95-120]()

Sources: [agent/linux/openssl_boringssl_linux.ts:95-120]()

### Offset-Based Callback Injection

**Supported:** BoringSSL on iOS/macOS

**Mechanism:**
1. Hook `SSL_CTX_set_info_callback()` (exported function)
2. Calculate callback structure offset based on OS version
3. Write custom keylog callback pointer directly to SSL_CTX memory at calculated offset
4. Callback invoked during handshake

**Limitation:** Requires hardcoded offsets that change between iOS/macOS versions.

Sources: [agent/ios/openssl_boringssl_ios.ts:9-41](), [agent/macos/openssl_boringssl_macos.ts:9-42]()

### Manual Key Dumping

**Supported:** OpenSSL on Linux (via pattern hooking)

**Mechanism:**
1. Hook `ssl_log_secret(ssl, label, secret, secret_len)` directly
2. Read client_random from `ssl` structure at known offset (0x160 or 0x140)
3. Read secret bytes from `secret` buffer
4. Construct keylog line: `<label> <client_random_hex> <secret_hex>`

**Implementation:** See `dump_keys_openssl()` in [agent/ssl_lib/openssl_boringssl.ts:345-441]()

Sources: [agent/ssl_lib/openssl_boringssl.ts:345-441]()

---

## Message Passing to Python Host

All intercepted data and keys are sent to the Python host process via Frida's message passing system:

### Message Types

| contentType | Fields | Purpose |
|-------------|--------|---------|
| `"datalog"` | `src_addr`, `src_port`, `dst_addr`, `dst_port`, `ss_family`, `ssl_session_id`, `function` | Plaintext traffic data |
| `"keylog"` | `keylog` (string) | TLS key material in NSS Key Log format |

### Datalog Message Structure

```javascript
{
  "contentType": "datalog",
  "src_addr": "192.168.1.100",  // or hex string for IPv6
  "src_port": 54321,
  "dst_addr": "93.184.216.34",
  "dst_port": 443,
  "ss_family": "AF_INET",
  "ssl_session_id": "59FD71B7B90202F359D89E66AE4E61247954E28431F6C6AC46625D472FF76336",
  "function": "SSL_write"
}
// Followed by binary data as second argument to send()
```

### Keylog Message Structure

```javascript
{
  "contentType": "keylog",
  "keylog": "CLIENT_RANDOM 5AF1... 3D9E..."
}
```

The Python host's `on_fritap_message()` handler routes messages to appropriate processors (PCAP writer, keylog writer, JSON writer).

Sources: [agent/ssl_lib/openssl_boringssl.ts:110-116](), [agent/ssl_lib/openssl_boringssl.ts:247-252]()

---

## Module Exclusion and Filtering

friTap provides mechanisms to exclude specific modules from hooking:

### Path Filtering

Optional third parameter in `module_library_mapping` entries filters modules by path:

```typescript
[/_ssl.*\.so/, ssl_python_execute, "/lib/python"]  // Only hook if path contains "/lib/python"
```

**Use Case:** Distinguish between system OpenSSL and Python's bundled OpenSSL which requires different handling.

Sources: [agent/shared/shared_functions.ts:32-37]()

### Export Count Filtering

The `checkNumberOfExports()` function prevents hooking modules with too few exports (likely not real SSL libraries):

```typescript
// agent/shared/shared_functions.ts:89-108
checkNumberOfExports(moduleName: string): number
```

**Threshold:** Modules with ≤2 exports are typically skipped to avoid false positives.

Sources: [agent/shared/shared_functions.ts:89-108]()

---

## Next Steps

For detailed information about specific library implementations:

- **[OpenSSL and BoringSSL](#5.1)** - Deep dive into OpenSSL/BoringSSL architecture, callback mechanisms, pattern-based hooking
- **[Platform-Specific Libraries](#5.2)** - Schannel/LSASS hooking, Conscrypt Java/Native bridge, SecureTransport limitations
- **[Modern TLS Libraries](#5.3)** - Rustls, S2N-TLS, Go TLS, NSS, GnuTLS, WolfSSL implementations
- **[Cronet and Flutter](#5.4)** - Pattern-based hooking for statically-linked BoringSSL in mobile frameworks

For understanding hooking strategies:

- **[Hooking Strategies](#3.4)** - Symbol-based, pattern-based, and offset-based address resolution
- **[Pattern-Based Hooking](#6.1)** - BoringSecretHunter, pattern generation, memory scanning techniques

For platform-specific considerations:

- **[Linux Platform](#4.1)** - Linux-specific library handling
- **[Windows Platform](#4.2)** - Schannel/LSASS architecture, Windows-specific challenges
- **[Android Platform](#4.3)** - Android SSL ecosystem, Conscrypt, Java hooks
- **[iOS Platform](#4.4)** - iOS limitations, keylog-only support
- **[macOS Platform](#4.4)** - macOS limitations, Python OpenSSL support

---

# Page: OpenSSL and BoringSSL

# OpenSSL and BoringSSL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/android/openssl_boringssl_android.ts](agent/android/openssl_boringssl_android.ts)
- [agent/ios/openssl_boringssl_ios.ts](agent/ios/openssl_boringssl_ios.ts)
- [agent/linux/openssl_boringssl_linux.ts](agent/linux/openssl_boringssl_linux.ts)
- [agent/macos/openssl_boringssl_macos.ts](agent/macos/openssl_boringssl_macos.ts)
- [agent/shared/shared_functions.ts](agent/shared/shared_functions.ts)
- [agent/ssl_lib/openssl_boringssl.ts](agent/ssl_lib/openssl_boringssl.ts)
- [agent/windows/openssl_boringssl_windows.ts](agent/windows/openssl_boringssl_windows.ts)
- [docs/libraries/index.md](docs/libraries/index.md)
- [docs/platforms/index.md](docs/platforms/index.md)
- [docs/platforms/ios.md](docs/platforms/ios.md)
- [docs/platforms/macos.md](docs/platforms/macos.md)
- [docs/platforms/windows.md](docs/platforms/windows.md)

</details>



This document covers friTap's implementation for intercepting SSL/TLS traffic and extracting keys from OpenSSL and BoringSSL libraries across all supported platforms. OpenSSL and BoringSSL are the most widely supported TLS libraries in friTap, with full or partial support on Linux, Windows, Android, iOS, and macOS.

For platform-native SSL libraries (Schannel, Conscrypt, SecureTransport), see [Platform-Specific Libraries](#5.2). For modern implementations like Rustls and Go TLS, see [Modern TLS Libraries](#5.3). For statically-linked BoringSSL in Cronet and Flutter, see [Cronet and Flutter](#5.4).

## Overview

OpenSSL and BoringSSL share a similar API surface but differ in internal implementation details. friTap provides:

- **Full support** (keys + traffic) on Linux and Android
- **Traffic-only support** (read/write hooks) on Windows  
- **Keys-only support** (keylog extraction) on iOS and macOS
- **Special handling** for Python's bundled OpenSSL on Linux, macOS, and Windows

The implementation uses a base class architecture with platform-specific subclasses that adapt hooking strategies to each operating system's characteristics.

## Architecture

### Class Hierarchy

```mermaid
classDiagram
    class OpenSSL_BoringSSL {
        +module_name: string
        +socket_library: String
        +addresses: Dictionary
        +SSL_get_fd: NativeFunction
        +SSL_get_session: NativeFunction
        +SSL_SESSION_get_id: NativeFunction
        +SSL_CTX_set_keylog_callback: NativeFunction
        +keylog_callback: NativeCallback
        +do_read_write_hooks: boolean
        +is_openssl: boolean
        +install_plaintext_read_hook()
        +install_plaintext_write_hook()
        +install_tls_keys_callback_hook()
        +install_openssl_key_extraction_hook()
        +install_boringssl_key_extraction_hook()
        +install_extended_hooks()
        +getSslSessionId()
        +dump_keys_openssl()
    }
    
    class OpenSSL_BoringSSL_Linux {
        +default_pattern: Dictionary
        +install_tls_keys_callback_hook()
        +install_openssl_key_extraction_hook()
        +execute_hooks()
    }
    
    class OpenSSL_From_Python_Linux {
        +install_openssl_keys_callback_hook()
        +execute_hooks()
    }
    
    class OpenSSL_BoringSSL_Android {
        +install_tls_keys_callback_hook()
        +install_conscrypt_tls_keys_callback_hook()
        +execute_hooks()
        +execute_conscrypt_hooks()
    }
    
    class OpenSSL_BoringSSL_Windows {
        +install_tls_keys_callback_hook()
        +execute_hooks()
    }
    
    class OpenSSL_From_Python_Windows {
        +install_openssl_keys_callback_hook()
        +execute_hooks()
    }
    
    class OpenSSL_BoringSSL_iOS {
        +install_tls_keys_callback_hook()
        +execute_hooks()
    }
    
    class OpenSSL_BoringSSL_MacOS {
        +install_tls_keys_callback_hook()
        +execute_hooks()
    }
    
    class OpenSSL_From_Python_MacOS {
        +install_openssl_keys_callback_hook()
        +execute_hooks()
    }
    
    OpenSSL_BoringSSL <|-- OpenSSL_BoringSSL_Linux
    OpenSSL_BoringSSL <|-- OpenSSL_From_Python_Linux
    OpenSSL_BoringSSL <|-- OpenSSL_BoringSSL_Android
    OpenSSL_BoringSSL <|-- OpenSSL_BoringSSL_Windows
    OpenSSL_BoringSSL <|-- OpenSSL_From_Python_Windows
    OpenSSL_BoringSSL <|-- OpenSSL_BoringSSL_iOS
    OpenSSL_BoringSSL <|-- OpenSSL_BoringSSL_MacOS
    OpenSSL_BoringSSL <|-- OpenSSL_From_Python_MacOS
```

Sources: [agent/ssl_lib/openssl_boringssl.ts:64-568](), [agent/linux/openssl_boringssl_linux.ts:8-135](), [agent/linux/openssl_boringssl_linux.ts:138-234](), [agent/android/openssl_boringssl_android.ts:6-99](), [agent/windows/openssl_boringssl_windows.ts:6-129](), [agent/ios/openssl_boringssl_ios.ts:7-69](), [agent/macos/openssl_boringssl_macos.ts:7-167]()

### Platform Support Matrix

| Platform | Class | Traffic Hooks | Key Extraction | Notes |
|----------|-------|---------------|----------------|-------|
| Linux | `OpenSSL_BoringSSL_Linux` | ✓ SSL_read/SSL_write | Pattern-based + Callback | Full support |
| Linux (Python) | `OpenSSL_From_Python_Linux` | ✗ | Callback only | Keys-only via SSL_new hook |
| Android | `OpenSSL_BoringSSL_Android` | ✓ SSL_read/SSL_write | Callback | Full support |
| Android (Conscrypt) | `OpenSSL_BoringSSL_Android` | ✓ SSL_read/SSL_write | Callback | Specialized Conscrypt handling |
| Windows | `OpenSSL_BoringSSL_Windows` | ✓ SSL_read/SSL_write | Not implemented | Traffic-only |
| Windows (Python) | `OpenSSL_From_Python_Windows` | ✗ | Callback only | Keys-only via SSL_new hook |
| iOS | `OpenSSL_BoringSSL_iOS` | ✗ | Offset-based callback | Keys-only, version-specific offsets |
| macOS | `OpenSSL_BoringSSL_MacOS` | ✗ | Offset-based callback | Keys-only, version-specific offsets |
| macOS (Python) | `OpenSSL_From_Python_MacOS` | ✗ | Callback only | Keys-only via SSL_new hook |

Sources: [agent/linux/openssl_boringssl_linux.ts:1-265](), [agent/android/openssl_boringssl_android.ts:1-121](), [agent/windows/openssl_boringssl_windows.ts:1-156](), [agent/ios/openssl_boringssl_ios.ts:1-84](), [agent/macos/openssl_boringssl_macos.ts:1-194]()

## Base Class: OpenSSL_BoringSSL

The `OpenSSL_BoringSSL` class provides common functionality shared across all platforms. It manages function address resolution, socket information extraction, and basic hook installation.

### Constructor and Initialization

```mermaid
graph TB
    Constructor["OpenSSL_BoringSSL constructor"]
    
    CheckSymbols["Check for SSL_read_ex/SSL_write_ex<br/>(OpenSSL-specific)"]
    SetFlag["Set is_openssl flag"]
    
    CreateCallback["Create keylog_callback<br/>NativeCallback"]
    
    CheckConscrypt["Check if libconscrypt_jni"]
    SetConscrypt["Set is_openssl=false"]
    
    ReadAddr["readAddresses()<br/>Resolve function pointers"]
    
    CheckOffsets["Check if offsets.json provided"]
    ApplyOffsets["Apply manual offsets"]
    
    InitFunctions["Initialize NativeFunctions:<br/>SSL_SESSION_get_id<br/>SSL_get_fd<br/>SSL_get_session"]
    
    CheckExports["checkNumberOfExports() > 2?"]
    SetDoHooks["Set do_read_write_hooks"]
    
    Constructor --> CheckSymbols
    CheckSymbols --> SetFlag
    Constructor --> CreateCallback
    Constructor --> CheckConscrypt
    CheckConscrypt --> SetConscrypt
    Constructor --> ReadAddr
    ReadAddr --> CheckOffsets
    CheckOffsets -->|Yes| ApplyOffsets
    ApplyOffsets --> InitFunctions
    CheckOffsets -->|No| InitFunctions
    InitFunctions --> CheckExports
    CheckExports -->|Yes| SetDoHooks
    CheckExports -->|No| SetDoHooks
```

The constructor performs several detection steps:

1. **OpenSSL vs BoringSSL detection**: Checks for `SSL_read_ex`/`SSL_write_ex` symbols (OpenSSL-only)
2. **Conscrypt detection**: Special handling for Android's Conscrypt library
3. **Address resolution**: Uses `readAddresses()` to resolve function pointers via Frida's ApiResolver
4. **Manual offset support**: Applies user-provided offsets from `offsets.json` if available
5. **Function initialization**: Creates `NativeFunction` wrappers for SSL functions
6. **Hook capability check**: Determines if read/write hooks are possible based on export count

Sources: [agent/ssl_lib/openssl_boringssl.ts:84-187]()

### Library Method Mapping

The base class defines which functions to hook based on the library:

```mermaid
graph LR
    subgraph "SSL Library Functions"
        SSL_read["SSL_read"]
        SSL_write["SSL_write"]
        SSL_get_fd["SSL_get_fd"]
        SSL_get_session["SSL_get_session"]
        SSL_SESSION_get_id["SSL_SESSION_get_id"]
        SSL_new["SSL_new"]
        SSL_CTX_set_keylog_callback["SSL_CTX_set_keylog_callback"]
        SSL_CTX_new["SSL_CTX_new"]
        SSL_read_ex["SSL_read_ex"]
        SSL_write_ex["SSL_write_ex"]
    end
    
    subgraph "Socket Library Functions"
        getpeername["getpeername"]
        getsockname["getsockname"]
        ntohs["ntohs"]
        ntohl["ntohl"]
    end
    
    library_method_mapping["library_method_mapping<br/>Dictionary"]
    
    library_method_mapping --> SSL_read
    library_method_mapping --> SSL_write
    library_method_mapping --> SSL_get_fd
    library_method_mapping --> SSL_get_session
    library_method_mapping --> SSL_SESSION_get_id
    library_method_mapping --> SSL_new
    library_method_mapping --> SSL_CTX_set_keylog_callback
    library_method_mapping --> SSL_CTX_new
    library_method_mapping --> SSL_read_ex
    library_method_mapping --> SSL_write_ex
    
    library_method_mapping --> getpeername
    library_method_mapping --> getsockname
    library_method_mapping --> ntohs
    library_method_mapping --> ntohl
```

The mapping is built dynamically:
- Core SSL functions are always included
- `SSL_CTX_new` is added if available via `isSymbolAvailable()`
- `SSL_read_ex`/`SSL_write_ex` are added if available (OpenSSL indicator)
- Socket functions are resolved from the platform's socket library (libc/WS2_32/libSystem)

Sources: [agent/ssl_lib/openssl_boringssl.ts:88-95](), [agent/ssl_lib/openssl_boringssl.ts:97-122](), [agent/shared/shared_functions.ts:68-81]()

### Address Resolution Flow

```mermaid
sequenceDiagram
    participant Constructor
    participant readAddresses
    participant ApiResolver
    participant Module
    
    Constructor->>readAddresses: library_method_mapping
    
    loop For each library
        loop For each method
            readAddresses->>ApiResolver: enumerateMatches("exports:library!method")
            ApiResolver->>Module: Check module exports
            Module-->>ApiResolver: Match results
            ApiResolver-->>readAddresses: Array of matches
            
            alt Single match
                readAddresses->>readAddresses: Use matches[0].address
            else Multiple matches
                readAddresses->>readAddresses: Find exact name match
            else No matches
                readAddresses->>readAddresses: Throw error
            end
        end
    end
    
    readAddresses-->>Constructor: addresses dictionary
```

The `readAddresses()` function uses Frida's `ApiResolver` to locate function addresses:
- Queries module exports using pattern `"exports:library!method"`
- Handles duplicate results by finding exact name matches
- Supports wildcard matching for method names ending with `*` (iOS workaround)
- Returns dictionary mapping module names to function addresses

Sources: [agent/shared/shared_functions.ts:132-176]()

## Traffic Interception

### SSL_read Hook Implementation

The `SSL_read` hook captures inbound plaintext data after TLS decryption:

```mermaid
sequenceDiagram
    participant App as Application
    participant SSL_read as SSL_read Hook
    participant SSL_get_fd
    participant getPortsAndAddresses
    participant getSslSessionId
    participant Frida as Frida Bridge
    
    App->>SSL_read: SSL_read(ssl, buf, len)
    
    activate SSL_read
    Note over SSL_read: onEnter
    SSL_read->>SSL_read: Store bufLen = len
    SSL_read->>SSL_get_fd: Get file descriptor
    SSL_get_fd-->>SSL_read: fd
    
    alt fd < 0 and enable_default_fd == false
        SSL_read->>SSL_read: Return (skip)
    end
    
    SSL_read->>getPortsAndAddresses: Extract socket info(fd)
    getPortsAndAddresses-->>SSL_read: message{src_addr, src_port, dst_addr, dst_port}
    
    SSL_read->>getSslSessionId: Get session ID(ssl)
    getSslSessionId-->>SSL_read: session_id
    
    SSL_read->>SSL_read: Store message + buf pointer
    
    Note over SSL_read: onLeave
    SSL_read->>SSL_read: Check retval > 0
    
    opt Buffer modification enabled
        SSL_read->>SSL_read: Apply OpenSSL_BoringSSL.modReceiver.readmod
        SSL_read->>SSL_read: Write modified buffer
    end
    
    SSL_read->>SSL_read: message["contentType"] = "datalog"
    SSL_read->>Frida: send(message, buf.readByteArray(retval))
    deactivate SSL_read
    
    Frida-->>App: Return original retval
```

Key features:
- **File descriptor extraction**: Calls `SSL_get_fd()` to get underlying socket
- **Socket information**: Uses `getPortsAndAddresses()` to extract IP:port details
- **Session tracking**: Retrieves SSL session ID via `getSslSessionId()`
- **Buffer modification**: Supports runtime buffer modification via `ModifyReceiver`
- **Data forwarding**: Sends plaintext data to Python host with metadata

Sources: [agent/ssl_lib/openssl_boringssl.ts:190-258]()

### SSL_write Hook Implementation

The `SSL_write` hook captures outbound plaintext data before TLS encryption:

```mermaid
sequenceDiagram
    participant App as Application
    participant SSL_write as SSL_write Hook
    participant SSL_get_fd
    participant getPortsAndAddresses
    participant getSslSessionId
    participant Frida as Frida Bridge
    
    App->>SSL_write: SSL_write(ssl, buf, len)
    
    activate SSL_write
    Note over SSL_write: onEnter
    
    SSL_write->>SSL_get_fd: Get file descriptor
    SSL_get_fd-->>SSL_write: fd
    
    alt fd < 0 and enable_default_fd == false
        SSL_write->>SSL_write: Return (skip)
    end
    
    SSL_write->>getPortsAndAddresses: Extract socket info(fd)
    getPortsAndAddresses-->>SSL_write: message{src_addr, src_port, dst_addr, dst_port}
    
    SSL_write->>getSslSessionId: Get session ID(ssl)
    getSslSessionId-->>SSL_write: session_id
    
    SSL_write->>SSL_write: message["contentType"] = "datalog"
    
    opt Buffer modification enabled
        SSL_write->>SSL_write: Allocate new buffer
        SSL_write->>SSL_write: Write OpenSSL_BoringSSL.modReceiver.writemod
        SSL_write->>SSL_write: Update args[1] and args[2]
    end
    
    SSL_write->>Frida: send(message, args[1].readByteArray(len))
    deactivate SSL_write
    
    Note over SSL_write: onLeave (no action)
    Frida-->>App: Return
```

Key differences from `SSL_read`:
- **No return value checking**: Data is captured in `onEnter` before encryption
- **Buffer modification timing**: Applied before function execution
- **Fallback address handling**: Includes error recovery for dynamic library loading scenarios

Sources: [agent/ssl_lib/openssl_boringssl.ts:262-330]()

### Socket Information Extraction

The `getPortsAndAddresses()` function retrieves network endpoints:

| Function | Purpose | Platform Library |
|----------|---------|------------------|
| `getpeername(fd, addr, len)` | Remote endpoint (dst) | libc / WS2_32.dll / libSystem.B.dylib |
| `getsockname(fd, addr, len)` | Local endpoint (src) | libc / WS2_32.dll / libSystem.B.dylib |
| `ntohs(port)` | Network to host short (port conversion) | libc / WS2_32.dll / libSystem.B.dylib |
| `ntohl(addr)` | Network to host long (IPv4 address conversion) | libc / WS2_32.dll / libSystem.B.dylib |

The function handles both IPv4 (AF_INET) and IPv6 (AF_INET6) addresses, with special handling for IPv6-mapped IPv4 addresses.

Sources: [agent/shared/shared_functions.ts:260-335]()

### Extended Hooks: SSL_read_ex and SSL_write_ex

OpenSSL 1.1.1+ introduced `_ex` variants with different semantics:

```mermaid
graph TB
    CheckOpenSSL["is_openssl flag set?"]
    
    AttachReadEx["Interceptor.attach(SSL_read_ex)"]
    AttachWriteEx["Interceptor.attach(SSL_write_ex)"]
    
    ReadExOnEnter["onEnter:<br/>Store bufLen, get fd<br/>getPortsAndAddresses()<br/>getSslSessionId()"]
    ReadExOnLeave["onLeave:<br/>Check retval<br/>send(message, buf)"]
    
    WriteExOnEnter["onEnter:<br/>Get fd<br/>getPortsAndAddresses()<br/>getSslSessionId()<br/>send(message, args[1])"]
    WriteExOnLeave["onLeave:<br/>(no action)"]
    
    CheckOpenSSL -->|Yes| AttachReadEx
    CheckOpenSSL -->|Yes| AttachWriteEx
    CheckOpenSSL -->|No| Skip["Skip extended hooks"]
    
    AttachReadEx --> ReadExOnEnter
    ReadExOnEnter --> ReadExOnLeave
    
    AttachWriteEx --> WriteExOnEnter
    WriteExOnEnter --> WriteExOnLeave
```

The `_ex` functions differ from standard versions:
- Accept `size_t *readbytes` as output parameter
- Return 1 on success, 0 on failure (vs. bytes transferred)
- Only available in OpenSSL, not BoringSSL

Sources: [agent/ssl_lib/openssl_boringssl.ts:448-531]()

## Key Extraction

### Callback-Based Key Extraction

The primary method uses `SSL_CTX_set_keylog_callback()` to register a callback that receives key material:

```mermaid
sequenceDiagram
    participant App as Application
    participant SSL_new as SSL_new Hook
    participant SSL_CTX_set_keylog_callback
    participant keylog_callback
    participant Frida
    
    App->>SSL_new: SSL_new(ctx)
    
    activate SSL_new
    Note over SSL_new: onEnter
    SSL_new->>SSL_CTX_set_keylog_callback: (ctx, keylog_callback)
    SSL_CTX_set_keylog_callback-->>SSL_new: void
    deactivate SSL_new
    
    SSL_new-->>App: Return ssl
    
    Note over App: During TLS handshake...
    
    App->>keylog_callback: (ctx, line)
    activate keylog_callback
    keylog_callback->>keylog_callback: Parse line.readCString()
    keylog_callback->>keylog_callback: Convert to uppercase
    keylog_callback->>Frida: send({contentType: "keylog", keylog: line})
    deactivate keylog_callback
```

The `keylog_callback` is a `NativeCallback` created during initialization:
- Signature: `void callback(SSL_CTX *ctx, const char *line)`
- Automatically invoked during TLS handshake
- Receives NSS Key Log Format lines (e.g., `"CLIENT_RANDOM <random> <master_secret>"`)
- Forwards to Python host for PCAP decryption or keylog file writing

Sources: [agent/ssl_lib/openssl_boringssl.ts:110-116]()

### Pattern-Based Key Extraction (Linux)

On Linux, friTap can hook the internal `ssl_log_secret()` function using byte patterns:

```mermaid
graph TB
    DetectArch["Detect CPU architecture<br/>(x64, x86, arm64, arm)"]
    
    CheckPatterns["Check if patterns.json provided"]
    
    UseCustom["Use custom patterns<br/>from patterns.json"]
    UseDefault["Use default_pattern<br/>for architecture"]
    
    CreateHooker["new PatternBasedHooking(module)"]
    
    ScanMemory["Memory.scan() for pattern<br/>in module address range"]
    
    FoundMatch["Pattern match found"]
    InstallHook["Interceptor.attach(address)"]
    
    HookArgs["Hook receives:<br/>args[0]: SSL*<br/>args[1]: label<br/>args[2]: key<br/>args[3]: length"]
    
    DumpKeys["dump_keys_openssl():<br/>Extract client_random<br/>Read key material<br/>Format NSS keylog line"]
    
    DetectArch --> CheckPatterns
    CheckPatterns -->|Custom| UseCustom
    CheckPatterns -->|None| UseDefault
    
    UseCustom --> CreateHooker
    UseDefault --> CreateHooker
    
    CreateHooker --> ScanMemory
    ScanMemory --> FoundMatch
    FoundMatch --> InstallHook
    InstallHook --> HookArgs
    HookArgs --> DumpKeys
```

Pattern-based hooking is necessary because `ssl_log_secret()` is not exported. The implementation:
- Defines architecture-specific byte patterns for x64, x86, arm64, arm
- Supports primary, fallback, and second_fallback patterns
- Extracts client_random from SSL struct at offset 0x160 (with fallback to 0x140)
- Reads key material of specified length
- Formats output as NSS Key Log Format

Sources: [agent/linux/openssl_boringssl_linux.ts:14-32](), [agent/linux/openssl_boringssl_linux.ts:95-120](), [agent/ssl_lib/openssl_boringssl.ts:345-441]()

### iOS/macOS Offset-Based Key Extraction

On Apple platforms, friTap uses version-specific memory offsets to install the keylog callback:

```mermaid
graph TB
    GetVersion["Get CoreFoundation version:<br/>kCFCoreFoundationVersionNumber"]
    
    DetermineOffset["Determine CALLBACK_OFFSET<br/>based on OS version"]
    
    iOS14["iOS/macOS 14:<br/>CALLBACK_OFFSET = 0x2B8"]
    iOS15["iOS/macOS 15:<br/>CALLBACK_OFFSET = 0x2F8"]
    iOS16["iOS/macOS 16:<br/>CALLBACK_OFFSET = 0x300"]
    iOS17["iOS/macOS 17+:<br/>CALLBACK_OFFSET = 0x308 (iOS)<br/>0x2F8 (macOS)"]
    Default["< iOS 14:<br/>CALLBACK_OFFSET = 0x2A8"]
    
    HookSetInfo["Hook SSL_CTX_set_info_callback"]
    
    OnEnter["onEnter(args):<br/>ctx = args[0]"]
    
    WriteCallback["ptr(ctx).add(CALLBACK_OFFSET)<br/>.writePointer(keylog_callback)"]
    
    GetVersion --> DetermineOffset
    DetermineOffset --> iOS14
    DetermineOffset --> iOS15
    DetermineOffset --> iOS16
    DetermineOffset --> iOS17
    DetermineOffset --> Default
    
    iOS14 --> HookSetInfo
    iOS15 --> HookSetInfo
    iOS16 --> HookSetInfo
    iOS17 --> HookSetInfo
    Default --> HookSetInfo
    
    HookSetInfo --> OnEnter
    OnEnter --> WriteCallback
```

This approach is necessary because:
- `SSL_CTX_set_keylog_callback()` is not available on iOS/macOS BoringSSL
- The callback pointer is stored in the SSL_CTX struct at a version-dependent offset
- `SSL_CTX_set_info_callback()` is called early enough to inject the callback

Sources: [agent/ios/openssl_boringssl_ios.ts:9-41](), [agent/macos/openssl_boringssl_macos.ts:9-41]()

### Python OpenSSL Special Handling

Python applications use a bundled OpenSSL library that requires different hooking:

```mermaid
sequenceDiagram
    participant Constructor
    participant SSL_new as SSL_new Hook
    participant SSL_get_SSL_CTX
    participant SSL_CTX_set_keylog_callback
    participant keylog_callback
    
    Constructor->>Constructor: Map only keylog functions:<br/>SSL_CTX_set_keylog_callback<br/>SSL_CTX_new<br/>SSL_new<br/>SSL_get_SSL_CTX
    
    Constructor->>SSL_new: Interceptor.attach()
    
    Note over SSL_new: Application runs...
    
    SSL_new->>SSL_new: onLeave(retval)
    SSL_new->>SSL_new: Check retval.isNull()
    SSL_new->>SSL_get_SSL_CTX: Get ctx from ssl
    SSL_get_SSL_CTX-->>SSL_new: ctx_ptr
    SSL_new->>SSL_new: Check ctx_ptr.isNull()
    SSL_new->>SSL_CTX_set_keylog_callback: (ctx_ptr, keylog_callback)
    SSL_CTX_set_keylog_callback-->>SSL_new: void
    
    Note over keylog_callback: During handshake, callback invoked
```

Key differences:
- Uses `SSL_get_SSL_CTX()` to retrieve context from SSL object
- Installs callback in `onLeave` of `SSL_new` (after SSL object creation)
- Does NOT hook read/write functions (Python's OpenSSL implementation complexity)
- Provides keys-only support for Python applications

Sources: [agent/linux/openssl_boringssl_linux.ts:138-234](), [agent/macos/openssl_boringssl_macos.ts:71-167](), [agent/windows/openssl_boringssl_windows.ts:33-129]()

## Platform-Specific Implementations

### Linux: Full Support

Linux provides the most comprehensive support:

| Feature | Implementation | Status |
|---------|----------------|--------|
| Traffic interception | `SSL_read`, `SSL_write`, `SSL_read_ex`, `SSL_write_ex` | ✓ |
| Key extraction | Pattern-based (`ssl_log_secret`) + Callback | ✓ |
| Socket info | `getpeername`/`getsockname` from libc | ✓ |
| Python OpenSSL | Special class `OpenSSL_From_Python_Linux` | ✓ |

The `boring_execute()` function is the entry point:
```typescript
export function boring_execute(moduleName: string, is_base_hook: boolean)
```

It creates an instance of `OpenSSL_BoringSSL_Linux` and calls `execute_hooks()`, which installs:
- Plaintext read/write hooks
- Pattern-based key extraction (with primary/fallback patterns)
- Callback-based key extraction
- Extended hooks for OpenSSL 1.1.1+

Sources: [agent/linux/openssl_boringssl_linux.ts:240-252]()

### Android: Full Support with Conscrypt

Android support includes specialized handling for Conscrypt (Android's modified BoringSSL):

```mermaid
graph TB
    boring_execute["boring_execute(moduleName)"]
    
    CreateInstance["new OpenSSL_BoringSSL_Android()"]
    
    InstallRead["install_plaintext_read_hook()"]
    InstallWrite["install_plaintext_write_hook()"]
    InstallKeys["install_tls_keys_callback_hook()"]
    InstallConscrypt["install_conscrypt_tls_keys_callback_hook()"]
    InstallExtended["install_extended_hooks()"]
    
    StoreAddresses["Store addresses in globalThis.init_addresses"]
    
    boring_execute --> CreateInstance
    CreateInstance --> InstallRead
    InstallRead --> InstallWrite
    InstallWrite --> InstallKeys
    InstallKeys --> InstallConscrypt
    InstallConscrypt --> InstallExtended
    InstallExtended --> StoreAddresses
```

Conscrypt-specific handling:
- Detects `libconscrypt_jni` module name
- Attempts to hook `SSL_CTX_new` for callback installation
- Falls back gracefully if functions not available
- Supports both BoringSSL and Conscrypt APIs

Sources: [agent/android/openssl_boringssl_android.ts:87-99](), [agent/android/openssl_boringssl_android.ts:68-85]()

### Windows: Traffic-Only Support

Windows implementation provides traffic interception but not key extraction:

```mermaid
graph LR
    subgraph "Windows OpenSSL Support"
        SSL_read_hook["SSL_read hook"]
        SSL_write_hook["SSL_write hook"]
        WS2_32["WS2_32.dll<br/>(Socket functions)"]
    end
    
    subgraph "Limitations"
        NoKeylog["SSL_CTX_set_keylog_callback<br/>not exported"]
        Note["Key extraction<br/>not implemented"]
    end
    
    SSL_read_hook --> WS2_32
    SSL_write_hook --> WS2_32
    
    SSL_read_hook -.->|"Cannot install"| NoKeylog
    SSL_write_hook -.->|"Cannot install"| NoKeylog
```

Key limitations:
- `SSL_CTX_set_keylog_callback()` not exported by default on Windows OpenSSL builds
- No pattern-based hooking implemented
- Alternative approaches (SSL_export_keying_material, SSL_SESSION_get_master_key) noted but not implemented

Note: Windows native TLS (Schannel) is supported via LSASS hooking (see [Platform-Specific Libraries](#5.2)).

Sources: [agent/windows/openssl_boringssl_windows.ts:6-31]()

### iOS/macOS: Keys-Only Support

Apple platforms provide limited support due to architectural constraints:

| Feature | iOS | macOS | Implementation |
|---------|-----|-------|----------------|
| Traffic interception | ✗ | ✗ | Cannot hook read/write (BIO_get_fd unavailable) |
| Key extraction | ✓ | ✓ | Offset-based callback injection |
| Python OpenSSL | ✗ | ✓ | Special class for macOS only |

The limitation stems from:
- ObjC runtime availability prevents socket function hooking
- `BIO_get_fd()` not reliably available for extracting file descriptors
- Focus on keylog extraction for use with network packet captures

Sources: [agent/ios/openssl_boringssl_ios.ts:44-66](), [agent/macos/openssl_boringssl_macos.ts:43-67]()

## Key Extraction Methods Comparison

### Method 1: SSL_CTX_set_keylog_callback (Preferred)

```mermaid
graph LR
    Method1["SSL_CTX_set_keylog_callback<br/>(Standard API)"]
    
    Pros1["✓ Official API<br/>✓ Works for TLS 1.2 and 1.3<br/>✓ All key types<br/>✓ No version dependencies"]
    
    Cons1["✗ Not available on all platforms<br/>✗ Not exported on some builds"]
    
    Platforms1["✓ Linux<br/>✓ Android<br/>✗ Windows (not exported)<br/>✗ iOS (not available)<br/>✗ macOS (not available)"]
    
    Method1 --> Pros1
    Method1 --> Cons1
    Method1 --> Platforms1
```

Sources: [agent/linux/openssl_boringssl_linux.ts:35-93](), [agent/android/openssl_boringssl_android.ts:12-66]()

### Method 2: Pattern-Based ssl_log_secret Hook

```mermaid
graph LR
    Method2["Pattern-Based Hooking<br/>(Memory Scanning)"]
    
    Pros2["✓ Works on stripped binaries<br/>✓ Access to internal function<br/>✓ Reliable on known versions"]
    
    Cons2["✗ Architecture-specific patterns<br/>✗ Version-specific offsets<br/>✗ Requires pattern maintenance"]
    
    Platforms2["✓ Linux (implemented)<br/>✗ Other platforms (not implemented)"]
    
    Method2 --> Pros2
    Method2 --> Cons2
    Method2 --> Platforms2
```

Sources: [agent/linux/openssl_boringssl_linux.ts:95-120]()

### Method 3: Offset-Based Callback Injection

```mermaid
graph LR
    Method3["Offset-Based Injection<br/>(Direct Memory Write)"]
    
    Pros3["✓ Works without exported functions<br/>✓ Bypasses API restrictions"]
    
    Cons3["✗ Highly version-specific<br/>✗ Requires OS version detection<br/>✗ Fragile across updates"]
    
    Platforms3["✓ iOS (CoreFoundation version detection)<br/>✓ macOS (CoreFoundation version detection)"]
    
    Method3 --> Pros3
    Method3 --> Cons3
    Method3 --> Platforms3
```

Sources: [agent/ios/openssl_boringssl_ios.ts:9-41](), [agent/macos/openssl_boringssl_macos.ts:9-41]()

## Session Tracking

The `getSslSessionId()` function extracts session identifiers for correlating keys with traffic:

```mermaid
sequenceDiagram
    participant Hook
    participant SSL_get_session
    participant SSL_SESSION_get_id
    participant Memory
    
    Hook->>SSL_get_session: (ssl)
    SSL_get_session-->>Hook: session pointer
    
    alt session.isNull()
        alt enable_default_fd
            Hook->>Hook: Return dummy:<br/>"59FD71B7B90202F359D89E66AE4E61247954E28431F6C6AC46625D472FF76336"
        else
            Hook->>Hook: Return 0
        end
    end
    
    Hook->>Memory: Memory.alloc(4)
    Memory-->>Hook: len_pointer
    
    Hook->>SSL_SESSION_get_id: (session, len_pointer)
    SSL_SESSION_get_id-->>Hook: id_bytes pointer
    
    Hook->>Memory: len_pointer.readU32()
    Memory-->>Hook: length
    
    loop For each byte (i = 0 to length-1)
        Hook->>Memory: id_bytes.add(i).readU8()
        Memory-->>Hook: byte value
        Hook->>Hook: Convert to hex + append
    end
    
    Hook->>Hook: Return session_id string
```

Session IDs are used to:
- Correlate TLS keys with specific connections
- Track session resumption
- Associate multiple data packets with the same session

Sources: [agent/ssl_lib/openssl_boringssl.ts:541-564]()

## Buffer Modification Feature

The `ModifyReceiver` class enables runtime modification of SSL read/write buffers:

```mermaid
classDiagram
    class ModifyReceiver {
        +readModification: ArrayBuffer | null
        +writeModification: ArrayBuffer | null
        -listenForReadMod()
        -listenForWriteMod()
        +get readmod()
        +set readmod()
        +get writemod()
        +set writemod()
    }
    
    class OpenSSL_BoringSSL {
        +static modReceiver: ModifyReceiver
    }
    
    OpenSSL_BoringSSL --> ModifyReceiver
```

Workflow:
1. Python host sends `"readmod"` or `"writemod"` message with hex-encoded buffer
2. `ModifyReceiver` parses hex string to `ArrayBuffer`
3. Hook checks `OpenSSL_BoringSSL.modReceiver.readmod` / `writemod`
4. If non-null, overwrites buffer with modification
5. For read: applied in `onLeave` after data received
6. For write: applied in `onEnter` before encryption

Sources: [agent/ssl_lib/openssl_boringssl.ts:6-53](), [agent/ssl_lib/openssl_boringssl.ts:239-245](), [agent/ssl_lib/openssl_boringssl.ts:315-320]()

## Known Limitations

### Limitation Summary Table

| Platform | Traffic Interception | Key Extraction | Primary Limitation |
|----------|---------------------|----------------|-------------------|
| Linux | ✓ | ✓ | None (full support) |
| Android | ✓ | ✓ | None (full support) |
| Windows | ✓ | ✗ | SSL_CTX_set_keylog_callback not exported |
| iOS | ✗ | ✓ | Cannot get socket fd (ObjC runtime) |
| macOS | ✗ | ✓ | Cannot get socket fd (ObjC runtime) |
| Windows (Python) | ✗ | ✓ | Keys only |
| Linux (Python) | ✗ | ✓ | Keys only |
| macOS (Python) | ✗ | ✓ | Keys only |

Sources: [agent/ssl_lib/openssl_boringssl.ts:168-181](), [agent/ios/openssl_boringssl_ios.ts:48-50](), [agent/macos/openssl_boringssl_macos.ts:47-49]()

### File Descriptor Issues

Some Android applications return `fd < 0` from `SSL_get_fd()`:
- Workaround: Use `--enable_default_fd` flag
- Generates dummy socket information: `127.0.0.1:1234 -> 127.0.0.1:2345`
- Allows key extraction to continue even without valid fd

Sources: [agent/ssl_lib/openssl_boringssl.ts:217-219](), [agent/ssl_lib/openssl_boringssl.ts:260-272](), [agent/ssl_lib/openssl_boringssl.ts:545-548]()

### Offset Maintenance

iOS/macOS implementations require periodic updates:
- CoreFoundation version numbers change with OS updates
- Callback offsets shift between iOS/macOS versions
- Current offsets support iOS 12-17+, macOS 10.14-14+
- Future OS versions may break offset-based injection

Sources: [agent/ios/openssl_boringssl_ios.ts:13-32](), [agent/macos/openssl_boringssl_macos.ts:13-32]()

## Usage Examples

### Standard Usage (Linux/Android)

```bash
# Full traffic + keys
fritap -k keys.log --pcap traffic.pcap target_app

# Keys only
fritap -k keys.log target_app
```

### Windows OpenSSL Application

```bash
# Traffic only (no keys)
fritap --pcap traffic.pcap application.exe

# For Python apps: keys only
fritap -k keys.log python.exe script.py
```

### iOS/macOS BoringSSL Application

```bash
# Keys only (use with network capture)
fritap -k keys.log Chrome

# Combine with system packet capture
sudo tcpdump -i any -w traffic.pcap &
fritap -k keys.log application
```

### Custom Patterns (Linux)

```bash
# Use custom patterns for stripped binary
fritap --patterns openssl_patterns.json -k keys.log target_app
```

## Integration Points

The OpenSSL/BoringSSL implementation integrates with other friTap components:

```mermaid
graph TB
    subgraph "OpenSSL/BoringSSL Module"
        Base["OpenSSL_BoringSSL<br/>Base Class"]
        Linux["Linux Implementation"]
        Android["Android Implementation"]
        Windows["Windows Implementation"]
        iOS["iOS Implementation"]
        macOS["macOS Implementation"]
    end
    
    subgraph "Platform Agents"
        LinuxAgent["linux_agent.ts"]
        AndroidAgent["android_agent.ts"]
        WindowsAgent["windows_agent.ts"]
        iOSAgent["ios_agent.ts"]
        macOSAgent["macos_agent.ts"]
    end
    
    subgraph "Shared Components"
        Shared["shared_functions.ts:<br/>readAddresses()<br/>getPortsAndAddresses()<br/>isSymbolAvailable()"]
        Pattern["pattern_based_hooking.ts:<br/>PatternBasedHooking"]
        Log["log.ts:<br/>devlog(), log()"]
    end
    
    subgraph "Python Host"
        SSLLogger["SSL_Logger<br/>on_fritap_message()"]
        PCAP["PCAP Writer"]
        Keylog["Keylog Writer"]
    end
    
    LinuxAgent --> Linux
    AndroidAgent --> Android
    WindowsAgent --> Windows
    iOSAgent --> iOS
    macOSAgent --> macOS
    
    Base --> Linux
    Base --> Android
    Base --> Windows
    Base --> iOS
    Base --> macOS
    
    Linux --> Shared
    Android --> Shared
    Windows --> Shared
    iOS --> Shared
    macOS --> Shared
    
    Linux --> Pattern
    
    Base --> Log
    Linux --> Log
    Android --> Log
    Windows --> Log
    iOS --> Log
    macOS --> Log
    
    Base -.->|"send(message)"| SSLLogger
    SSLLogger --> PCAP
    SSLLogger --> Keylog
```

Sources: [agent/linux/openssl_boringssl_linux.ts:1-7](), [agent/android/openssl_boringssl_android.ts:1-5](), [agent/windows/openssl_boringssl_windows.ts:1-5](), [agent/ios/openssl_boringssl_ios.ts:1-6](), [agent/macos/openssl_boringssl_macos.ts:1-6]()

---

# Page: Platform-Specific Libraries

# Platform-Specific Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/android/android_agent.ts](agent/android/android_agent.ts)
- [agent/android/conscrypt.ts](agent/android/conscrypt.ts)
- [agent/android/cronet_android.ts](agent/android/cronet_android.ts)
- [agent/shared/pattern_based_hooking.ts](agent/shared/pattern_based_hooking.ts)
- [agent/ssl_lib/cronet.ts](agent/ssl_lib/cronet.ts)
- [agent/windows/sspi.ts](agent/windows/sspi.ts)
- [create_legacy_agent/package.json](create_legacy_agent/package.json)
- [create_standalone_release/__init__.py](create_standalone_release/__init__.py)
- [create_standalone_release/android.py](create_standalone_release/android.py)
- [create_standalone_release/createRelease.py](create_standalone_release/createRelease.py)
- [create_standalone_release/friTap_release_template.py](create_standalone_release/friTap_release_template.py)
- [create_standalone_release/pcap.py](create_standalone_release/pcap.py)
- [docs/libraries/index.md](docs/libraries/index.md)
- [docs/platforms/index.md](docs/platforms/index.md)
- [docs/platforms/ios.md](docs/platforms/ios.md)
- [docs/platforms/macos.md](docs/platforms/macos.md)
- [docs/platforms/windows.md](docs/platforms/windows.md)
- [friTap/__init__.py](friTap/__init__.py)
- [friTap/_ssl_log_legacy.js](friTap/_ssl_log_legacy.js)
- [pattern.json](pattern.json)

</details>



This page documents friTap's support for platform-native SSL/TLS libraries that are tightly integrated with their respective operating systems. These libraries require specialized hooking strategies due to their unique architectures and system-level integration.

For cross-platform libraries like OpenSSL and BoringSSL, see [5.1](#5.1). For modern TLS implementations like Rustls and S2N-TLS, see [5.3](#5.3). For application-bundled libraries like Cronet and Flutter, see [5.4](#5.4).

## Overview

Platform-specific libraries present unique challenges:

| Library | Platform | Architecture | Support Status |
|---------|----------|--------------|----------------|
| **Schannel/SSPI** | Windows | Key isolation in LSASS process | ✓ Full (via LSASS hooking) |
| **Conscrypt** | Android | Java + Native BoringSSL bridge | ✓ Full |
| **SecureTransport** | macOS/iOS | Apple native framework | ✗ Not implemented |
| **Network.framework** | macOS/iOS | Modern Apple TLS | ✗ Not implemented |

---

## Windows: Schannel and SSPI

### Architecture and Key Isolation

Windows implements TLS through the **Security Support Provider Interface (SSPI)**, with the actual TLS implementation provided by **Schannel** (Secure Channel). Unlike other platforms, Windows uses a centralized security architecture where TLS secrets are isolated in the **LSASS.EXE** (Local Security Authority Subsystem Service) process.

#### Windows TLS Architecture

```mermaid
graph TB
    subgraph "Application Process"
        App["Application<br/>(Edge, curl, .NET apps)"]
        Secur32["secur32.dll / sspicli.dll<br/>User-mode SSPI API"]
    end
    
    subgraph "LSASS.EXE Process"
        Schannel["schannel.dll<br/>TLS Protocol Implementation"]
        Ncrypt["ncrypt.dll / bcrypt.dll<br/>CNG Cryptographic Functions"]
        
        subgraph "TLS Secret Storage"
            TLS12Secrets["TLS 1.2 Secrets:<br/>- Master keys<br/>- Client/Server randoms"]
            TLS13Secrets["TLS 1.3 Secrets:<br/>- Handshake traffic secrets<br/>- Application traffic secrets<br/>- Exporter secrets"]
        end
    end
    
    subgraph "friTap Hooking Points"
        AppHooks["Application Hooks:<br/>- DecryptMessage<br/>- EncryptMessage"]
        LsassHooks["LSASS Hooks:<br/>- SslHashHandshake<br/>- SslGenerateMasterKey<br/>- SslImportMasterKey<br/>- SslGenerateSessionKeys<br/>- SslExpandTrafficKeys<br/>- SslExpandExporterMasterKey"]
    end
    
    App -->|"SSPI API calls"| Secur32
    Secur32 -->|"ALPC (IPC)"| Schannel
    Schannel --> Ncrypt
    Ncrypt --> TLS12Secrets
    Ncrypt --> TLS13Secrets
    
    App -.->|"friTap hooks"| AppHooks
    Schannel -.->|"friTap hooks"| LsassHooks
    Ncrypt -.->|"friTap hooks"| LsassHooks
```

**Sources:** [agent/windows/sspi.ts:1-339](), [docs/platforms/windows.md:155-191]()

### Dual-Hooking Strategy

friTap employs a **dual-hooking strategy** for Schannel:

1. **Application Process Hooks**: Intercept `DecryptMessage` and `EncryptMessage` to capture plaintext traffic
2. **LSASS Process Hooks**: Intercept ncrypt.dll functions to extract TLS secrets

This is necessary because TLS secrets never leave the LSASS process in Windows' key isolation architecture.

#### Dual-Hooking Workflow

```mermaid
graph LR
    subgraph "friTap Host (Python)"
        Session["SSL_Logger.start_fritap_session()"]
        Output["Output Processors"]
    end
    
    subgraph "Target Application"
        Agent1["Frida Agent<br/>load_windows_hooking_agent()"]
        AppHook["DecryptMessage Hook<br/>EncryptMessage Hook"]
        Plaintext["Plaintext Traffic"]
    end
    
    subgraph "LSASS.EXE"
        Agent2["Frida Agent<br/>load_windows_lsass_agent()"]
        KeyHooks["ncrypt.dll Hooks:<br/>SslHashHandshake<br/>SslGenerateMasterKey<br/>SslExpandTrafficKeys"]
        Secrets["TLS Secrets"]
    end
    
    Session -->|"Attach & Inject"| Agent1
    Session -->|"Attach & Inject"| Agent2
    
    Agent1 --> AppHook
    AppHook --> Plaintext
    
    Agent2 --> KeyHooks
    KeyHooks --> Secrets
    
    Plaintext -->|"datalog messages"| Output
    Secrets -->|"keylog messages"| Output
```

**Sources:** [agent/windows/sspi.ts:28-338](), [agent/windows/windows_agent.ts:1-150]()

### Implementation: SSPI_Windows Class

The `SSPI_Windows` class in `agent/windows/sspi.ts` implements Schannel hooking:

**Key Methods:**

| Method | Purpose | Hooked Functions |
|--------|---------|------------------|
| `install_plaintext_read_hook()` | Capture decrypted traffic | `DecryptMessage` |
| `install_plaintext_write_hook()` | Capture encrypted traffic | `EncryptMessage` |
| `install_tls_keys_hook()` | Extract TLS secrets | ncrypt.dll functions |

#### TLS 1.2 Key Extraction

```mermaid
graph TB
    ClientHello["Client Hello with<br/>client_random"]
    
    SslHashHandshake["SslHashHandshake()<br/>Captures client_random"]
    
    SslGenerateMasterKey["SslGenerateMasterKey()<br/>or SslImportMasterKey()"]
    
    MasterKeyStruct["NcryptSslKey structure<br/>ssl5_ptr + offset 28"]
    
    ParseMasterKey["parse_h_master_key()<br/>Reads 48 bytes"]
    
    Keylog["Keylog Output:<br/>CLIENT_RANDOM {client_random} {master_key}"]
    
    ClientHello --> SslHashHandshake
    SslHashHandshake -->|"Store client_random"| SslGenerateMasterKey
    SslGenerateMasterKey --> MasterKeyStruct
    MasterKeyStruct --> ParseMasterKey
    ParseMasterKey --> Keylog
```

**Implementation Details:**

- `SslHashHandshake` (hooked at [agent/windows/sspi.ts:217-234]()): Extracts `client_random` from ClientHello messages
- `SslGenerateMasterKey` (hooked at [agent/windows/sspi.ts:236-250]()): Captures master key generation
- `SslImportMasterKey` (hooked at [agent/windows/sspi.ts:252-266]()): Captures imported master keys
- `parse_h_master_key()` ([agent/windows/sspi.ts:178-183]()): Parses NcryptSslKey structure to extract 48-byte master secret

**Sources:** [agent/windows/sspi.ts:165-283]()

#### TLS 1.3 Key Extraction

```mermaid
graph TB
    Handshake["TLS 1.3 Handshake"]
    
    ExpandTraffic["SslExpandTrafficKeys()<br/>Called twice per connection"]
    
    FirstCall["First Call:<br/>Handshake Traffic Secrets"]
    SecondCall["Second Call:<br/>Application Traffic Secrets"]
    
    ExtractSecrets["get_secret_from_BDDD()<br/>Parses nested structures"]
    
    KeylogHandshake["CLIENT_HANDSHAKE_TRAFFIC_SECRET<br/>SERVER_HANDSHAKE_TRAFFIC_SECRET"]
    KeylogApp["CLIENT_TRAFFIC_SECRET_0<br/>SERVER_TRAFFIC_SECRET_0"]
    
    ExpandExporter["SslExpandExporterMasterKey()"]
    KeylogExporter["EXPORTER_SECRET"]
    
    Handshake --> ExpandTraffic
    ExpandTraffic --> FirstCall
    ExpandTraffic --> SecondCall
    
    FirstCall --> ExtractSecrets
    SecondCall --> ExtractSecrets
    
    ExtractSecrets --> KeylogHandshake
    ExtractSecrets --> KeylogApp
    
    Handshake --> ExpandExporter
    ExpandExporter --> KeylogExporter
```

**Implementation Details:**

- `SslExpandTrafficKeys` (hooked at [agent/windows/sspi.ts:296-316]()): Extracts handshake and application traffic secrets
- `SslExpandExporterMasterKey` (hooked at [agent/windows/sspi.ts:318-328]()): Extracts exporter master secret
- `get_secret_from_BDDD()` ([agent/windows/sspi.ts:287-294]()): Navigates nested structure pointers to extract secret data

**Sources:** [agent/windows/sspi.ts:284-328]()

### Traffic Interception: SecBuffer Structure

Schannel uses `SecBufferDesc` structures containing arrays of `SecBuffer` entries:

```mermaid
graph TB
    SecBufferDesc["SecBufferDesc<br/>pMessage (arg)"]
    
    cBuffers["cBuffers (offset +4)<br/>unsigned long<br/>Count of buffers"]
    
    pBuffers["pBuffers (offset +8)<br/>pointer<br/>Array of SecBuffer"]
    
    SecBuffer1["SecBuffer[0]<br/>16 bytes"]
    SecBuffer2["SecBuffer[1]<br/>16 bytes"]
    SecBufferN["SecBuffer[n]<br/>16 bytes"]
    
    Buffer1Fields["cbBuffer (size)<br/>BufferType<br/>pvBuffer (pointer)"]
    
    PlaintextData["Plaintext Data<br/>(if BufferType == 1)"]
    
    SecBufferDesc --> cBuffers
    SecBufferDesc --> pBuffers
    
    pBuffers --> SecBuffer1
    pBuffers --> SecBuffer2
    pBuffers --> SecBufferN
    
    SecBuffer1 --> Buffer1Fields
    Buffer1Fields -->|"pvBuffer.readByteArray(cbBuffer)"| PlaintextData
```

**Parsing Logic** ([agent/windows/sspi.ts:84-115]()):
- Read `cBuffers` at offset +4 (number of buffers)
- Read `pBuffers` at offset +8 (pointer to buffer array)
- Iterate through buffers (16 bytes each)
- Extract plaintext when `BufferType == 1` (SECBUFFER_DATA)

**Sources:** [agent/windows/sspi.ts:78-161]()

### Usage and Configuration

#### Enabling LSASS Hooking

By default, friTap hooks both the target application and LSASS:

```bash
# Standard Schannel analysis
fritap -k keys.log --pcap traffic.pcap application.exe
```

#### Disabling LSASS Hooking

Use `--no-lsass` to hook only the application process (keys will not be extracted):

```bash
# Application-only hooking (no TLS keys)
fritap --no-lsass --pcap traffic.pcap application.exe
```

#### Experimental ncrypt Hooking

Enable experimental ncrypt.dll hooking with `--experimental`:

```bash
# Enable experimental features
fritap --experimental -k keys.log application.exe
```

This is controlled by the `experimental` flag in [agent/ssl_log.ts:148]() and checked in [agent/windows/sspi.ts:38-42]().

**Sources:** [agent/windows/sspi.ts:1-352](), [docs/platforms/windows.md:1-400]()

---

## Android: Conscrypt

### Architecture: Java and Native Bridge

**Conscrypt** is Android's system SSL/TLS provider, implemented as a bridge between Java SSL APIs and a native BoringSSL implementation. It provides the default TLS implementation for Android applications using Java SSL/TLS APIs.

#### Conscrypt Architecture

```mermaid
graph TB
    subgraph "Android Application"
        JavaCode["Java/Kotlin Application Code"]
        JavaSSL["javax.net.ssl APIs<br/>SSLContext, SSLSocket"]
    end
    
    subgraph "Conscrypt Provider (Java)"
        ProviderInstaller["ProviderInstaller /<br/>ProviderInstallerImpl"]
        ConscryptEngine["ConscryptEngine<br/>(Java SSLEngine impl)"]
        NativeRef["NativeRef<br/>(JNI references)"]
    end
    
    subgraph "Conscrypt Native (JNI)"
        ConscryptJNI["libconscrypt_jni.so /<br/>libconscrypt_gmscore_jni.so"]
        BoringSSL["BoringSSL (statically linked)<br/>SSL_CTX_new, SSL_CTX_set_keylog_callback"]
    end
    
    subgraph "friTap Hooks"
        JavaHooks["Java Hooks:<br/>Block ProviderInstaller"]
        NativeHooks["Native Hooks:<br/>SSL_CTX_new<br/>SSL_CTX_set_keylog_callback"]
    end
    
    JavaCode --> JavaSSL
    JavaSSL --> ProviderInstaller
    ProviderInstaller --> ConscryptEngine
    ConscryptEngine --> NativeRef
    NativeRef -->|"JNI"| ConscryptJNI
    ConscryptJNI --> BoringSSL
    
    ProviderInstaller -.->|"friTap blocks"| JavaHooks
    BoringSSL -.->|"friTap hooks"| NativeHooks
```

**Sources:** [agent/android/conscrypt.ts:1-242]()

### Two-Layer Hooking Strategy

Conscrypt requires hooking at **two layers**:

1. **Java Layer**: Block Google Play Services from updating Conscrypt
2. **Native Layer**: Hook BoringSSL functions in the Conscrypt JNI library

#### Why Block ProviderInstaller?

Google Play Services attempts to update Conscrypt at runtime via `ProviderInstaller.installIfNeeded()`. This would replace the hooked library with an updated version, breaking friTap's hooks. friTap blocks these updates to maintain hook stability.

```mermaid
graph LR
    subgraph "Normal Android App Startup"
        AppStart["App Starts"]
        PlayServices["Google Play Services"]
        ProviderUpdate["ProviderInstaller.installIfNeeded()"]
        NewConscrypt["Updated Conscrypt Loaded"]
        FriTapBroken["friTap Hooks Broken"]
    end
    
    subgraph "friTap Protection"
        FriTapHooks["friTap Java Hooks"]
        BlockInstaller["Block ProviderInstaller"]
        OriginalConscrypt["Original Conscrypt Remains"]
        HooksActive["friTap Hooks Active"]
    end
    
    AppStart --> PlayServices
    PlayServices --> ProviderUpdate
    ProviderUpdate --> NewConscrypt
    NewConscrypt --> FriTapBroken
    
    AppStart --> FriTapHooks
    FriTapHooks --> BlockInstaller
    BlockInstaller --> OriginalConscrypt
    OriginalConscrypt --> HooksActive
```

**Sources:** [agent/android/conscrypt.ts:136-241]()

### Implementation: Consycrypt_BoringSSL_Android Class

The `Consycrypt_BoringSSL_Android` class extends `OpenSSL_BoringSSL` with Conscrypt-specific logic:

**Class Hierarchy:**
```
OpenSSL_BoringSSL (base class)
    └── Consycrypt_BoringSSL_Android (extends)
```

**Key Components:**

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `install_conscrypt_tls_keys_callback_hook()` | Hook SSL_CTX_new to inject keylog callback | [agent/android/conscrypt.ts:20-37]() |
| `execute_conscrypt_hooks()` | Execute Conscrypt-specific hooks | [agent/android/conscrypt.ts:40-42]() |
| `execute()` (Java layer) | Block ProviderInstaller updates | [agent/android/conscrypt.ts:136-241]() |

#### Native Layer: Keylog Callback Injection

```mermaid
graph TB
    SSL_CTX_new["SSL_CTX_new()<br/>Called by Conscrypt"]
    
    OnLeave["Interceptor.onLeave<br/>Captures SSL_CTX pointer"]
    
    CheckNull["Check if SSL_CTX != NULL"]
    
    InjectCallback["SSL_CTX_set_keylog_callback()<br/>Install friTap callback"]
    
    KeylogCallback["keylog_callback<br/>NativeCallback function"]
    
    ExtractKeys["Read keylog line<br/>linePtr.readCString()"]
    
    SendMessage["send() keylog message<br/>contentType: 'keylog'"]
    
    SSL_CTX_new --> OnLeave
    OnLeave --> CheckNull
    CheckNull -->|"Valid pointer"| InjectCallback
    InjectCallback --> KeylogCallback
    KeylogCallback --> ExtractKeys
    ExtractKeys --> SendMessage
```

**Implementation** ([agent/android/conscrypt.ts:20-37]()):
- Hook `SSL_CTX_new` in `onLeave` to capture the SSL context pointer
- Call `SSL_CTX_set_keylog_callback` with friTap's callback function
- The callback extracts keylog lines and sends them to the Python host

**Sources:** [agent/android/conscrypt.ts:9-69]()

#### Java Layer: ProviderInstaller Blocking

friTap blocks Conscrypt updates using **multiple interception points**:

##### 1. ProviderInstallerImpl Blocking

```mermaid
graph TB
    ClassLoader["ClassLoader.loadClass()"]
    
    CheckClassName["className.endsWith()<br/>'ProviderInstallerImpl'?"]
    
    FindClass["findProviderInstallerImplFromClassloaders()"]
    
    HookInsertProvider["Hook insertProvider()<br/>Replace with empty function"]
    
    Blocked["Conscrypt update blocked"]
    
    ClassLoader --> CheckClassName
    CheckClassName -->|"Yes"| FindClass
    FindClass --> HookInsertProvider
    HookInsertProvider --> Blocked
```

**Implementation** ([agent/android/conscrypt.ts:144-164]()):
- Hook `ClassLoader.loadClass()` to detect when `ProviderInstallerImpl` is loaded
- Search all classloaders for the class using `findProviderInstallerImplFromClassloaders()`
- Replace `insertProvider()` with an empty implementation to block the update

##### 2. ProviderInstaller Blocking

```mermaid
graph TB
    TryDirect["Try Direct Hook:<br/>Java.use('ProviderInstaller')"]
    
    CheckFail{"Direct hook<br/>failed?"}
    
    SearchClassloaders["Search Classloaders:<br/>findProviderInstallerFromClassloaders()"]
    
    HookMethods["Hook Methods:<br/>installIfNeeded()<br/>installIfNeededAsync()"]
    
    BlockInstall["Replace with empty / callback only"]
    
    TryDirect --> CheckFail
    CheckFail -->|"Yes"| SearchClassloaders
    CheckFail -->|"No"| HookMethods
    SearchClassloaders --> HookMethods
    HookMethods --> BlockInstall
```

**Implementation** ([agent/android/conscrypt.ts:192-241]()):
- Try to hook `ProviderInstaller` directly
- If that fails (class not in main classloader), search all classloaders
- Hook `installIfNeeded()` and `installIfNeededAsync()` to block updates
- For async variant, call the success callback to prevent app errors

**Sources:** [agent/android/conscrypt.ts:136-241]()

### Library Detection and Loading

Conscrypt libraries are detected via regex patterns in the module library mapping:

```typescript
[/libconscrypt_gmscore_jni.so/, invokeHookingFunction(conscrypt_native_execute)],
[/libconscrypt_jni.so/, invokeHookingFunction(conscrypt_native_execute)]
```

**Execution Flow:**

```mermaid
graph TB
    ModuleDetection["Module Enumeration<br/>Process.enumerateModules()"]
    
    RegexMatch["Regex Match:<br/>/libconscrypt_.*_jni.so/"]
    
    InvokeHook["conscrypt_native_execute()"]
    
    CreateInstance["new Consycrypt_BoringSSL_Android()"]
    
    ExecJavaHooks["execute() - Java layer"]
    ExecNativeHooks["execute_conscrypt_hooks() - Native layer"]
    
    StoreAddresses["Store init_addresses<br/>if is_base_hook == true"]
    
    ModuleDetection --> RegexMatch
    RegexMatch -->|"Match found"| InvokeHook
    InvokeHook --> CreateInstance
    CreateInstance --> ExecJavaHooks
    CreateInstance --> ExecNativeHooks
    CreateInstance --> StoreAddresses
```

**Sources:** [agent/android/android_agent.ts:140-141](), [agent/android/conscrypt.ts:46-68]()

### Error Handling and Fallbacks

Conscrypt hooking includes comprehensive error handling:

**Fallback Strategy for ProviderInstallerImpl** ([agent/android/conscrypt.ts:162-190]()):
- Primary: Hook via `ClassLoader.loadClass()`
- Fallback: Enumerate all loaded classes and hook directly
- This handles different Android versions and classloader configurations

**Android Version Considerations** ([agent/android/conscrypt.ts:93-99](), [agent/android/conscrypt.ts:124-131]()):
- Android ≤ 12: Revert `loadClass` implementation to prevent infinite loops
- Android > 12: Keep hook active for dynamic class loading

**Sources:** [agent/android/conscrypt.ts:1-242]()

---

## Apple Platforms: SecureTransport Limitations

### Unsupported Libraries

friTap **does not support** Apple's native TLS frameworks:

| Framework | Platform | Status | Reason |
|-----------|----------|--------|--------|
| **SecureTransport** | macOS, iOS | ✗ Not implemented | Proprietary API, complex internal structure |
| **Network.framework** | macOS 10.14+, iOS 12+ | ✗ Not implemented | Modern replacement for SecureTransport |

#### Why SecureTransport Is Not Supported

```mermaid
graph TB
    subgraph "Native macOS/iOS Apps"
        Safari["Safari"]
        Mail["Mail"]
        Messages["Messages"]
        AppStore["App Store Apps"]
    end
    
    subgraph "Apple TLS Stack"
        SecureTransport["SecureTransport.framework<br/>(Deprecated but still used)"]
        NetworkFramework["Network.framework<br/>(Modern TLS API)"]
        InternalImpl["Internal TLS Implementation<br/>(Proprietary, undocumented)"]
    end
    
    subgraph "Challenges"
        NoSymbols["No public symbols"]
        Proprietary["Proprietary algorithms"]
        SIPProtection["SIP protection"]
        ComplexStruct["Complex internal structures"]
    end
    
    Safari --> SecureTransport
    Mail --> NetworkFramework
    Messages --> NetworkFramework
    AppStore --> SecureTransport
    AppStore --> NetworkFramework
    
    SecureTransport --> InternalImpl
    NetworkFramework --> InternalImpl
    
    InternalImpl --> NoSymbols
    InternalImpl --> Proprietary
    InternalImpl --> SIPProtection
    InternalImpl --> ComplexStruct
```

**Technical Reasons:**
- **No public symbols**: TLS functions are not exported with stable names
- **Proprietary implementation**: Internal structures are undocumented
- **SIP protection**: System Integrity Protection prevents hooking on macOS
- **Rapidly changing internals**: API changes between OS versions

**Sources:** [docs/platforms/ios.md:196-241](), [docs/platforms/macos.md:193-262]()

### Alternative Approaches for Apple Platforms

#### Supported: BoringSSL-based Applications

friTap **can** analyze applications that bundle their own BoringSSL:

```mermaid
graph TB
    subgraph "Supported on macOS/iOS"
        Chrome["Chrome / Chromium"]
        Edge["Microsoft Edge"]
        Electron["Electron Apps"]
        PythonSSL["Python OpenSSL"]
    end
    
    subgraph "TLS Implementation"
        BundledBoringSSL["Bundled BoringSSL<br/>(statically or dynamically linked)"]
        PythonOpenSSL["Python's OpenSSL<br/>(macOS special support)"]
    end
    
    subgraph "friTap Support"
        KeylogExtraction["Keylog Extraction<br/>SSL_CTX_set_keylog_callback"]
    end
    
    Chrome --> BundledBoringSSL
    Edge --> BundledBoringSSL
    Electron --> BundledBoringSSL
    PythonSSL --> PythonOpenSSL
    
    BundledBoringSSL --> KeylogExtraction
    PythonOpenSSL --> KeylogExtraction
```

**Workaround for Native Apps:**
- Capture network traffic with tcpdump/Wireshark
- Analyze BoringSSL-based apps to extract keys
- Decrypt captured traffic using extracted keys

**Sources:** [docs/platforms/macos.md:266-290](), [docs/platforms/ios.md:195-224]()

#### Detection of Unsupported Libraries

friTap attempts to detect Apple TLS frameworks but cannot hook them:

```bash
# Debug mode shows detection attempts
sudo fritap -do -v Safari
# Output: "SecureTransport detected but not supported"
```

The platform detection code in [agent/util/process_infos.ts]() identifies the platform but the actual hooking is skipped due to lack of implementation.

**Sources:** [docs/libraries/index.md:68-74](), [docs/platforms/index.md:40-50]()

---

## Platform-Specific Library Comparison

### Feature Comparison Matrix

| Feature | Schannel (Windows) | Conscrypt (Android) | SecureTransport (Apple) |
|---------|-------------------|---------------------|------------------------|
| **Architecture** | LSASS key isolation | Java + Native bridge | Proprietary framework |
| **Key Extraction** | ✓ Full (ncrypt hooks) | ✓ Full (callback injection) | ✗ Not implemented |
| **Traffic Interception** | ✓ Full (SecBuffer) | ✓ Full (via BoringSSL) | ✗ Not implemented |
| **TLS 1.2 Support** | ✓ Yes | ✓ Yes | N/A |
| **TLS 1.3 Support** | ✓ Yes | ✓ Yes | N/A |
| **Dual-Process Hooking** | ✓ Required (app + LSASS) | ✗ Single process | N/A |
| **Provider Blocking** | ✗ Not needed | ✓ Required (ProviderInstaller) | N/A |
| **Pattern-Based Fallback** | ✗ Not needed (symbols available) | ✗ Not needed (symbols available) | N/A |

### Implementation Complexity

```mermaid
graph TB
    subgraph "Schannel Implementation"
        WinDetect["Platform Detection<br/>isWindows()"]
        WinLoad["load_windows_hooking_agent()"]
        WinLsass["load_windows_lsass_agent()"]
        
        SSPIClass["SSPI_Windows class"]
        TrafficHooks["DecryptMessage/<br/>EncryptMessage hooks"]
        KeyHooks["ncrypt.dll hooks<br/>(6 functions)"]
    end
    
    subgraph "Conscrypt Implementation"
        AndDetect["Platform Detection<br/>isAndroid()"]
        AndLoad["load_android_hooking_agent()"]
        
        ConClass["Consycrypt_BoringSSL_Android<br/>extends OpenSSL_BoringSSL"]
        JavaBlock["Java ProviderInstaller<br/>blocking (2 classes)"]
        NativeHooks["SSL_CTX_new hook"]
    end
    
    subgraph "Complexity Factors"
        SchannelComplexity["Complexity: High<br/>- Dual-process architecture<br/>- Structure parsing<br/>- TLS 1.2 + 1.3 differences"]
        
        ConscryptComplexity["Complexity: Medium<br/>- Java + Native layers<br/>- Classloader search<br/>- Provider blocking"]
    end
    
    WinDetect --> WinLoad
    WinLoad --> SSPIClass
    WinLoad --> WinLsass
    SSPIClass --> TrafficHooks
    SSPIClass --> KeyHooks
    SSPIClass --> SchannelComplexity
    
    AndDetect --> AndLoad
    AndLoad --> ConClass
    ConClass --> JavaBlock
    ConClass --> NativeHooks
    ConClass --> ConscryptComplexity
```

**Sources:** [agent/windows/windows_agent.ts:1-150](), [agent/android/android_agent.ts:136-184]()

---

## Usage Examples

### Windows: Analyzing Schannel Applications

```bash
# Standard analysis (hooks app + LSASS)
fritap -k keys.log --pcap traffic.pcap edge.exe

# Application-only (no LSASS, no keys)
fritap --no-lsass --pcap traffic.pcap powershell.exe

# Experimental ncrypt hooking
fritap --experimental -k keys.log app.exe

# Verbose debug output
fritap -do -v -k keys.log chrome.exe
```

**Detection of Schannel:**
- Module name matches: `*schannel*.dll`, `*ncrypt*.dll`
- Exported functions: `DecryptMessage`, `EncryptMessage`
- Platform: `Process.platform == "windows"`

**Sources:** [agent/windows/windows_agent.ts:50-95](), [agent/windows/sspi.ts:341-352]()

### Android: Analyzing Conscrypt Applications

```bash
# Standard Conscrypt analysis
fritap -m -k keys.log --pcap traffic.pcap com.example.app

# Spawn mode (captures initialization)
fritap -m -s -k keys.log com.example.app

# Debug Conscrypt detection
fritap -m -do -v com.example.app | grep -i conscrypt

# JSON metadata output
fritap -m -k keys.log --json metadata.json com.example.app
```

**Detection of Conscrypt:**
- Module name matches: `/libconscrypt_gmscore_jni.so/`, `/libconscrypt_jni.so/`
- Java class detection: `com.google.android.gms.common.security.ProviderInstallerImpl`
- Platform: `isAndroid()` returns true

**Sources:** [agent/android/android_agent.ts:140-141](), [agent/android/conscrypt.ts:46-68]()

### Apple Platforms: Workaround for Unsupported Apps

```bash
# Attempt analysis (will fail for SecureTransport apps)
sudo fritap -k safari_keys.log Safari
# Output: "SecureTransport not supported"

# Alternative: Analyze BoringSSL-based apps
sudo fritap -k chrome_keys.log "Google Chrome"

# Capture network traffic separately
sudo tcpdump -i any -w traffic.pcap &

# Analyze BoringSSL app to get keys
sudo fritap -k keys.log "Google Chrome"

# Decrypt in Wireshark using keys.log
wireshark -o tls.keylog_file:keys.log traffic.pcap
```

**Sources:** [docs/platforms/macos.md:99-151](), [docs/platforms/ios.md:119-150]()

---

## Debugging Platform-Specific Libraries

### Windows: Verify LSASS Hooking

```bash
# Check if LSASS is hooked
fritap -do -v app.exe | grep -i lsass
# Expected: "Attached to LSASS process"

# List hooked ncrypt functions
fritap -do -v app.exe | grep -i "SslGenerate\|SslExpand\|SslHash"
```

### Android: Verify Conscrypt Blocking

```bash
# Check ProviderInstaller blocking
fritap -m -do -v com.example.app | grep -i "ProviderInstaller"
# Expected: "ProviderinstallerImpl redirection/blocking"

# Verify native hooks
fritap -m -do -v com.example.app | grep -i "SSL_CTX_new"
# Expected: "BoringSSL/Conscrypt SSL_CTX_new - setting keylog callback"
```

### Common Issues and Solutions

| Issue | Platform | Solution |
|-------|----------|----------|
| No keys extracted | Windows | Ensure LSASS hooking is enabled (no `--no-lsass`) |
| Conscrypt updated during analysis | Android | Check ProviderInstaller blocking in logs |
| Access denied to LSASS | Windows | Run as Administrator |
| SecureTransport detection | Apple | Use BoringSSL-based app instead |

**Sources:** [agent/windows/sspi.ts:1-352](), [agent/android/conscrypt.ts:1-242]()

---

**Key Takeaways:**

1. **Schannel/SSPI** requires dual-process hooking (application + LSASS) due to Windows' key isolation architecture
2. **Conscrypt** requires blocking Java-layer provider updates to maintain hook stability
3. **SecureTransport** and **Network.framework** are not supported; use BoringSSL-based apps on Apple platforms
4. Each platform-specific library has unique architectural challenges that necessitate specialized hooking strategies

---

# Page: Modern TLS Libraries

# Modern TLS Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/android/pattern_android.ts](agent/android/pattern_android.ts)
- [agent/android/rustls_android.ts](agent/android/rustls_android.ts)
- [agent/android/s2ntls_android.ts](agent/android/s2ntls_android.ts)
- [agent/linux/rustls_linux.ts](agent/linux/rustls_linux.ts)
- [agent/linux/s2ntls_linux.ts](agent/linux/s2ntls_linux.ts)
- [agent/ssl_lib/rustls.ts](agent/ssl_lib/rustls.ts)
- [agent/ssl_lib/s2ntls.ts](agent/ssl_lib/s2ntls.ts)
- [docs/libraries/index.md](docs/libraries/index.md)
- [docs/platforms/index.md](docs/platforms/index.md)
- [docs/platforms/ios.md](docs/platforms/ios.md)
- [docs/platforms/macos.md](docs/platforms/macos.md)
- [docs/platforms/windows.md](docs/platforms/windows.md)

</details>



This page documents friTap's support for modern TLS implementations including **Rustls** (Rust-based TLS), **S2N-TLS** (AWS's simple TLS), and specialized libraries like **NSS**, **GnuTLS**, **WolfSSL**, and **mbedTLS**. These libraries differ from traditional OpenSSL in their architecture, exported symbols, and hooking requirements.

For OpenSSL/BoringSSL implementations, see [OpenSSL and BoringSSL](#5.1). For platform-native libraries (Schannel, Conscrypt, SecureTransport), see [Platform-Specific Libraries](#5.2). For Cronet and Flutter-specific handling, see [Cronet and Flutter](#5.4).

## Architecture Overview

Modern TLS libraries present unique challenges compared to OpenSSL:

| Challenge | Traditional OpenSSL | Modern Libraries |
|-----------|---------------------|------------------|
| **Symbol Availability** | Well-defined exports (`SSL_read`, `SSL_write`) | Often stripped or minimal exports |
| **Hooking Strategy** | Symbol-based (primary) | Pattern-based or callback injection |
| **Key Extraction** | Standard keylog callback | Custom memory parsing or specialized callbacks |
| **Memory Layout** | Stable across versions | Architecture-specific variations |
| **Platform Support** | Universal | May be statically linked or architecture-dependent |

```mermaid
graph TB
    subgraph "Modern TLS Library Support"
        Detection["Library Detection"]
        
        subgraph "Rustls (Rust TLS)"
            RustlsBase["RusTLS base class<br/>agent/ssl_lib/rustls.ts"]
            RustlsLinux["Rustls_Linux<br/>agent/linux/rustls_linux.ts"]
            RustlsAndroid["Rustls_Android<br/>agent/android/rustls_android.ts"]
        end
        
        subgraph "S2N-TLS (AWS)"
            S2nBase["S2nTLS base class<br/>agent/ssl_lib/s2ntls.ts"]
            S2nLinux["S2nTLS_Linux<br/>agent/linux/s2ntls_linux.ts"]
            S2nAndroid["S2nTLS_Android<br/>agent/android/s2ntls_android.ts"]
        end
        
        subgraph "Hooking Strategies"
            SymbolHook["Symbol-Based Hooking<br/>hasMoreThanFiveExports()"]
            PatternHook["Pattern-Based Hooking<br/>PatternBasedHooking class"]
            CallbackHook["Callback Injection<br/>keyLogCB, keylog_callback"]
        end
        
        Detection --> SymbolHook
        Detection --> PatternHook
        
        SymbolHook --> RustlsBase
        SymbolHook --> S2nBase
        
        PatternHook --> RustlsLinux
        PatternHook --> RustlsAndroid
        
        CallbackHook --> RustlsBase
        CallbackHook --> S2nBase
        
        RustlsBase --> RustlsLinux
        RustlsBase --> RustlsAndroid
        
        S2nBase --> S2nLinux
        S2nBase --> S2nAndroid
    end
    
    style RustlsBase fill:#f9f9f9,stroke:#333,stroke-width:2px
    style S2nBase fill:#f9f9f9,stroke:#333,stroke-width:2px
    style PatternHook fill:#ffe6e6,stroke:#333,stroke-width:2px
```

**Sources:** [agent/ssl_lib/rustls.ts](), [agent/ssl_lib/s2ntls.ts](), [agent/linux/rustls_linux.ts](), [agent/android/rustls_android.ts]()

---

## Rustls: Rust-Based TLS Implementation

Rustls is a modern TLS library written in Rust that prioritizes memory safety. It is commonly found in Rust applications and is increasingly statically linked, requiring pattern-based hooking.

### Class Structure

```mermaid
graph TB
    subgraph "Rustls Class Hierarchy"
        Base["RusTLS<br/>agent/ssl_lib/rustls.ts"]
        
        Linux["Rustls_Linux<br/>extends RusTLS"]
        Android["Rustls_Android<br/>extends RusTLS"]
        
        Base --> Linux
        Base --> Android
        
        subgraph "Key Methods"
            DumpKeys["dumpKeysFromDeriveSecrets()<br/>TLS 1.3 key extraction"]
            DumpPRF["dumpKeysFromPRF()<br/>TLS 1.2 key extraction"]
            DumpLogged["dumpKeysFromDeriveLogged()<br/>Linux-specific TLS 1.3"]
            EnumMapping["enumMapping<br/>TLS 1.3 secret labels"]
        end
        
        Base --> DumpKeys
        Base --> DumpPRF
        Base --> DumpLogged
        Base --> EnumMapping
        
        subgraph "Callback Functions"
            KeyLogCB["RusTLS.keyLogCB<br/>NativeCallback for key logging"]
            ClientConfig["rustls_client_config_set_key_log"]
        end
        
        Base --> KeyLogCB
        Base --> ClientConfig
        
        subgraph "Hook Installation"
            SymbolExec["execute_hooks()<br/>Symbol-based hooking"]
            PatternExec["execute_pattern_hooks()<br/>Pattern-based hooking"]
        end
        
        Linux --> SymbolExec
        Linux --> PatternExec
        Android --> SymbolExec
        Android --> PatternExec
    end
    
    style Base fill:#e6f3ff,stroke:#333,stroke-width:3px
    style PatternExec fill:#ffe6e6,stroke:#333,stroke-width:2px
```

**Sources:** [agent/ssl_lib/rustls.ts:1-348](), [agent/linux/rustls_linux.ts:1-257](), [agent/android/rustls_android.ts:1-358]()

### Detection and Initialization

Rustls libraries are detected by module name pattern matching and export analysis:

```mermaid
graph LR
    ModuleLoad["Module Loaded<br/>librustls*.so"]
    
    ExportCheck["hasMoreThanFiveExports()<br/>Check symbol availability"]
    
    SymbolPath["Symbol-Based Path<br/>execute_hooks()"]
    PatternPath["Pattern-Based Path<br/>execute_pattern_hooks()"]
    
    ModuleLoad --> ExportCheck
    ExportCheck -->|">5 exports"| SymbolPath
    ExportCheck -->|"≤5 exports (stripped)"| PatternPath
    
    SymbolPath --> ReadWrite["Install plaintext hooks<br/>rustls_connection_read/write_tls"]
    SymbolPath --> CallbackInstall["Install callback hook<br/>rustls_client_config_builder_set_key_log"]
    
    PatternPath --> PatternScan["Memory pattern scanning<br/>install_key_extraction_hook()"]
    PatternPath --> TLS13Hook["TLS 1.3 pattern hook<br/>install_key_extraction_hook_tls13()"]
    PatternPath --> TLS12Hook["TLS 1.2 pattern hook<br/>install_key_extraction_hook_tls12()"]
```

**Sources:** [agent/android/rustls_android.ts:341-358](), [agent/linux/rustls_linux.ts:240-257](), [agent/shared/shared_functions.ts]()

### Symbol-Based Hooking

When Rustls has exported symbols, friTap uses standard symbol-based hooking:

**Target Functions:**
- `rustls_connection_read_tls` - Plaintext read operations
- `rustls_connection_write_tls` - Plaintext write operations
- `rustls_client_config_builder_new` - Client config creation
- `rustls_client_config_builder_new_custom` - Custom config creation
- `rustls_client_config_builder_set_key_log` - Keylog callback setter

**Callback Injection Implementation:**

The `RusTLS.keyLogCB` callback is injected during client configuration:

[agent/ssl_lib/rustls.ts:21-48]()
```typescript
static keyLogCB = new NativeCallback(function(
    label: [NativePointer, UInt64], 
    client_random: NativePointer, 
    client_random_len: UInt64, 
    secret: NativePointer, 
    secret_size: UInt64
) {
    // Construct keylog message in format:
    // LABEL CLIENT_RANDOM SECRET
    var message: { [key: string]: string | number | null } = {};
    message["contentType"] = "keylog";
    
    var labelStr = (label[1].toNumber() == 0) 
        ? "CLIENT_RANDOM " 
        : label[0].readUtf8String(label[1].toNumber());
    
    var clientRandomHex = Array.from(new Uint8Array(
        client_random.readByteArray(client_random_len.toNumber())
    )).map(b => b.toString(16).padStart(2, '0')).join('');
    
    var secretHex = Array.from(new Uint8Array(
        secret.readByteArray(secret_size.toNumber())
    )).map(b => b.toString(16).padStart(2, '0')).join('');
    
    message["keylog"] = `${labelStr} ${clientRandomHex} ${secretHex}`;
    send(message);
}, 'void', [['pointer', 'size_t'], 'pointer', 'size_t', 'pointer', 'size_t']);
```

**Hook Installation:**

[agent/linux/rustls_linux.ts:148-174]()

The callback is attached when `rustls_client_config_builder_new` or `rustls_client_config_builder_new_custom` returns a config builder.

**Sources:** [agent/ssl_lib/rustls.ts:21-48](), [agent/linux/rustls_linux.ts:148-236](), [agent/android/rustls_android.ts:249-338]()

### Pattern-Based Hooking

When Rustls is statically linked or stripped, friTap uses memory pattern scanning to locate key generation functions.

#### TLS 1.3 Key Extraction

**Target Function:** `derive_logged_secret()` (Linux) or `hkdf_expand_label()` (Android)

**Memory Layout (Android):**
```
Arguments:
  args[0] = key pointer
  args[3] = label_enum (SecretKind enumeration)
  args[5] = key_len
  args[9] = client_random pointer
```

**TLS 1.3 Secret Kind Enumeration:**

[agent/ssl_lib/rustls.ts:125-135]()
```typescript
private enumMapping: { [key: number]: string } = {
    0: "RESUMPTION_PSK_BINDER_KEY",
    1: "CLIENT_EARLY_TRAFFIC_SECRET",
    2: "CLIENT_HANDSHAKE_TRAFFIC_SECRET",
    3: "SERVER_HANDSHAKE_TRAFFIC_SECRET",
    4: "CLIENT_TRAFFIC_SECRET_0",
    5: "SERVER_TRAFFIC_SECRET_0",
    6: "EXPORTER_SECRET",
    7: "RESUMPTION_MASTER_SECRET",
    8: "DERIVED"
};
```

**Pattern Definitions (Android ARM64):**

[agent/android/rustls_android.ts:30-38]()
```typescript
"arm64": {
    primary:  "FF 83 04 D1 FD 7B 0C A9 FC 6F 0D A9 FA 67 0E A9 F8 5F 0F A9 F6 57 10 A9 F4 4F 11 A9 F6 03 03 2A ?8 0? 00 ?0 08 ?1 ?? 91 C9 1E 40",
    fallback: "FF 83 04 D1 FD 7B 0C A9 FC 6F 0D A9 FA 67 0E A9 F8 5F 0F A9 F6 57 10 A9 F4 4F 11 A9 F6 03 03 2A ?8 0? 00 ?0 08"
}
```

**Hook Implementation:**

[agent/android/rustls_android.ts:173-239]()

The hook is installed `onReturn` to capture the derived secret after the function completes.

**Sources:** [agent/android/rustls_android.ts:85-240](), [agent/ssl_lib/rustls.ts:170-219]()

#### TLS 1.2 Key Extraction

**Target Function:** `from_key_exchange()` - Derives master secret from pre-master secret

**Memory Layout (x64):**
```
Arguments:
  args[6] = client_random pointer
  
Return value:
  retval + 8  = header (8 bytes)
  retval + 8  = client_random (32 bytes)
  retval + 40 = server_random (32 bytes)
  retval + 72 = master_secret (48 bytes)
```

**Memory Layout (ARM64):**
```
Arguments:
  args[5] = client_random pointer

Structure at args[5]:
  +0   = client_random (32 bytes)
  +32  = server_random (32 bytes)
  +64  = padding (8 bytes)
  +72  = client_random (32 bytes again)
  +104 = server_random (32 bytes again)
  +136 = master_secret (48 bytes)
```

**Hook Implementation:**

[agent/android/rustls_android.ts:105-169]()

[agent/ssl_lib/rustls.ts:227-267]()
```typescript
dumpKeysFromPRF(
    client_random_ptr: NativePointer,
    key: NativePointer
): boolean {
    const KEY_LENGTH = 32;
    const MASTER_SECRET_LEN = 48;
    const labelStr = "CLIENT_RANDOM";
    
    // Read master secret (48 bytes)
    const keyData = key.readByteArray(MASTER_SECRET_LEN);
    const secret_key = Array.from(new Uint8Array(keyData))
        .map(byte => byte.toString(16).padStart(2, '0').toUpperCase())
        .join('');
    
    // Read client random (32 bytes)
    const randomData = client_random_ptr.readByteArray(KEY_LENGTH);
    const client_random = Array.from(new Uint8Array(randomData))
        .map(byte => byte.toString(16).padStart(2, '0').toUpperCase())
        .join('');
    
    var message: { [key: string]: string | number | null } = {}
    message["contentType"] = "keylog"
    message["keylog"] = labelStr+" "+client_random+" "+secret_key;
    send(message)
    return true;
}
```

**Sources:** [agent/android/rustls_android.ts:105-169](), [agent/linux/rustls_linux.ts:44-89](), [agent/ssl_lib/rustls.ts:227-267]()

### Platform-Specific Implementations

#### Linux-Specific: derive_logged_secrets()

On Linux, Rustls uses a different function for TLS 1.3 key logging:

[agent/linux/rustls_linux.ts:15-27]()
```typescript
this.default_pattern = {
    "x64": {
        primary:  "48 81 EC 18 01 00 00 4C 89 4C 24 40 48 89 7C 24 48 88 D0 48 89 7C 24 50 48 8B 94 24 28 01 00 00 48 89 54 24 58 48 8B 94 24 20 01 00 00 48 89",
        fallback: "48 81 EC 18 01 00 00 4C 89 4C 24 40 48 89 7C 24 48 88 D0 48 89 7C 24 50 48 8B 94 24 28 01 00 00 48 89 54 24 58 48 8B 94 24 20 01"
    }
};
```

**Memory Layout:**
```
Arguments:
  args[0] = key pointer with special structure:
            | key (length: key_size) | padding (64 - key_size bytes) | key_size (4 bytes at offset 64) |
  args[2] = label_enum
  args[7] = client_random pointer
```

[agent/ssl_lib/rustls.ts:274-323]()

**Sources:** [agent/linux/rustls_linux.ts:92-139](), [agent/ssl_lib/rustls.ts:274-323]()

#### Android-Specific: librustls_android_13 vs _ex

Android has two variants of Rustls with different callback behaviors:

| Variant | Return Value Check | Usage |
|---------|-------------------|-------|
| **librustls_android_13.so** | Hook when `retval.isNull()` | Standard Rustls builds |
| **librustls_android_13_ex.so** | Hook when `!retval.isNull()` | Extended/custom builds |

[agent/android/rustls_android.ts:173-238]()
```typescript
const isEx = this.module_name.includes("_ex");

if (isEx) {
    // _ex variant: process when retval is NOT null
    const exPatternCallback = (args: any[], retval?: NativePointer) => {
        if (!retval || retval.isNull()) return;
        doDumpKeysLogic(args, retval);
    };
} else {
    // Standard variant: process when retval IS null
    const normalPatternCallback = (args: any[], retval?: NativePointer) => {
        if (!retval || !retval.isNull()) return;
        doDumpKeysLogic(args, retval);
    };
}
```

**Sources:** [agent/android/rustls_android.ts:85-240]()

### Usage Examples

**Automatic Detection:**
```bash
# friTap automatically detects Rustls and chooses hooking strategy
fritap -k keys.log application_using_rustls

# Debug mode shows detection
fritap -do -v application_using_rustls | grep -i rustls
```

**Pattern-Based (Stripped Binary):**
```bash
# Use built-in patterns for stripped Rustls
fritap -k keys.log stripped_rustls_app

# Use custom patterns from BoringSecretHunter
fritap --patterns rustls_patterns.json -k keys.log app
```

**Manual Offset Configuration:**
```bash
# For unsupported versions, use manual offsets
fritap --offsets rustls_offsets.json -k keys.log app
```

---

## S2N-TLS: AWS Simple TLS

S2N-TLS is AWS's lightweight TLS implementation designed for simplicity and security. It provides a straightforward API with built-in keylog callback support.

### Class Structure

```mermaid
graph TB
    subgraph "S2N-TLS Class Hierarchy"
        Base["S2nTLS<br/>agent/ssl_lib/s2ntls.ts"]
        
        Linux["S2nTLS_Linux<br/>extends S2nTLS"]
        Android["S2nTLS_Android<br/>extends S2nTLS"]
        
        Base --> Linux
        Base --> Android
        
        subgraph "Static Methods"
            GetReadFD["S2nTLS.s2n_get_read_fd<br/>Extract read file descriptor"]
            GetWriteFD["S2nTLS.s2n_get_write_fd<br/>Extract write file descriptor"]
            SetKeyLogCB["S2nTLS.s2n_set_key_log_cb<br/>Set keylog callback"]
        end
        
        Base --> GetReadFD
        Base --> GetWriteFD
        Base --> SetKeyLogCB
        
        subgraph "Callback Function"
            KeylogCB["S2nTLS.keylog_callback<br/>NativeCallback for logging"]
        end
        
        Base --> KeylogCB
        
        subgraph "Hook Methods"
            PlaintextRead["install_plaintext_read_hook()<br/>s2n_recv"]
            PlaintextWrite["install_plaintext_write_hook()<br/>s2n_send"]
            KeysCallback["install_tls_keys_callback_hook()<br/>s2n_config_new"]
        end
        
        Base --> PlaintextRead
        Base --> PlaintextWrite
        Linux --> KeysCallback
        Android --> KeysCallback
    end
    
    style Base fill:#e6ffe6,stroke:#333,stroke-width:3px
```

**Sources:** [agent/ssl_lib/s2ntls.ts:1-164](), [agent/linux/s2ntls_linux.ts:1-62](), [agent/android/s2ntls_android.ts:1-64]()

### Target Functions and Library Mapping

S2N-TLS has a well-defined API with clear function exports:

[agent/ssl_lib/s2ntls.ts:26-33]()
```typescript
this.library_method_mapping[`*${moduleName}*`] = [
    "s2n_send",                           // Write encrypted data
    "s2n_recv",                           // Read encrypted data
    "s2n_connection_get_read_fd",         // Get read file descriptor
    "s2n_connection_get_write_fd",        // Get write file descriptor
    "s2n_connection_new",                 // Create new connection
    "s2n_config_set_key_log_cb",          // Set keylog callback
    "s2n_connection_set_config",          // Apply config to connection
    "s2n_config_new"                      // Create new config
];

this.library_method_mapping[`*${socket_library}*`] = [
    "getpeername", "getsockname", "ntohs", "ntohl"
];
```

### Keylog Callback Implementation

S2N-TLS provides native keylog callback support, making key extraction straightforward:

[agent/ssl_lib/s2ntls.ts:17-24]()
```typescript
static keylog_callback = new NativeCallback(
    function(ctxPtr, conn: NativePointer, logline: NativePointer, len: NativePointer) {
        var message: { [key: string]: string | number | null } = {};
        message["contentType"] = "keylog";
        message["keylog"] = logline.readCString(len.toInt32());
        send(message);
        return 1;
    }, 
    "int", 
    ["pointer", "pointer", "pointer", "pointer"]
);
```

**Callback Signature:**
```c
typedef int (*s2n_keylog_fn)(
    void *ctx,
    s2n_connection *conn,
    uint8_t *logline,
    size_t len
);
```

The callback receives pre-formatted keylog lines from S2N-TLS in NSS Key Log format.

**Sources:** [agent/ssl_lib/s2ntls.ts:17-24]()

### Hook Installation Strategy

```mermaid
graph LR
    ConfigNew["s2n_config_new<br/>called by application"]
    
    OnLeave["Interceptor.onLeave<br/>capture config pointer"]
    
    InjectCB["s2n_config_set_key_log_cb<br/>inject keylog_callback"]
    
    AppSetsCB["Application calls<br/>s2n_config_set_key_log_cb"]
    
    HookUserCB["Interceptor.attach<br/>to user's callback"]
    
    ConfigNew --> OnLeave
    OnLeave --> InjectCB
    
    InjectCB --> AppSetsCB
    AppSetsCB -->|"User overrides"| HookUserCB
    AppSetsCB -->|"No override"| KeylogActive["friTap callback active"]
    
    HookUserCB --> ParseUserLog["Parse user's logline"]
    ParseUserLog --> SendKeylog["send(keylog message)"]
```

**Implementation (Linux):**

[agent/linux/s2ntls_linux.ts:17-47]()
```typescript
install_tls_keys_callback_hook() {
    S2nTLS.s2n_set_key_log_cb = new NativeFunction(
        this.addresses[this.module_name]["s2n_config_set_key_log_cb"], 
        "int", 
        ["pointer", "pointer", "pointer"]
    );
    
    // Hook s2n_config_new to inject our callback
    Interceptor.attach(this.addresses[this.module_name]["s2n_config_new"], {
        onLeave: function(retval: any) {
            let emptyPointer = ptr("0");
            S2nTLS.s2n_set_key_log_cb(retval, S2nTLS.keylog_callback, emptyPointer);
        }
    })

    // If application sets its own callback, hook that instead
    Interceptor.attach(this.addresses[this.module_name]["s2n_config_set_key_log_cb"], {
        onEnter: function(args: any) {
            let user_callback = args[1];
            
            Interceptor.attach(user_callback, {
                onEnter: function(args: any) {
                    let logline = args[2];
                    let len = args[3];
                    var message: { [key: string]: string | number | null } = {};
                    message["contentType"] = "keylog";
                    message["keylog"] = logline.readCString(len.toInt32());
                    send(message);
                }
            })
        }
    })
}
```

**Sources:** [agent/linux/s2ntls_linux.ts:17-47](), [agent/android/s2ntls_android.ts:18-49]()

### Plaintext Traffic Interception

S2N-TLS uses separate read/write functions with connection-specific file descriptors:

**Read Hook (s2n_recv):**

[agent/ssl_lib/s2ntls.ts:91-128]()
```typescript
install_plaintext_read_hook() {
    Interceptor.attach(lib_addresses[this.moduleName]["s2n_recv"], {
        onEnter: function(args: any) {
            // args[0] = s2n_connection pointer
            // args[1] = buffer pointer
            
            // Get file descriptor for this connection
            var readfdPtr = Memory.alloc(Process.pointerSize) as NativePointer;
            S2nTLS.s2n_get_read_fd(args[0], readfdPtr);
            var readfd = readfdPtr.readInt();
            
            // Extract socket information (IP:port)
            var message = getPortsAndAddresses(
                readfd, 
                false,  // false = read direction
                lib_addresses[current_module_name], 
                enable_default_fd
            );
            
            message["function"] = "s2n_recv";
            message["ssl_session_id"] = "0";
            this.message = message;
            this.buf = args[1];
        },
        onLeave: function(retval: any) {
            retval = parseInt(retval);
            if (retval <= 0 || retval > 184332) return;
            
            this.message["contentType"] = "datalog";
            send(this.message, this.buf.readByteArray(retval));
        }
    })
}
```

**Write Hook (s2n_send):**

[agent/ssl_lib/s2ntls.ts:133-161]()
```typescript
install_plaintext_write_hook() {
    Interceptor.attach(lib_addresses[this.moduleName]["s2n_send"], {
        onEnter: function(args: any) {
            // args[0] = s2n_connection pointer
            // args[1] = buffer pointer
            
            var writefdPtr = Memory.alloc(Process.pointerSize) as NativePointer;
            S2nTLS.s2n_get_write_fd(args[0], writefdPtr);
            var writefd = writefdPtr.readInt();
            
            var message = getPortsAndAddresses(
                writefd, 
                true,  // true = write direction
                lib_addresses[current_module_name], 
                enable_default_fd
            );
            
            message["function"] = "s2n_send";
            message["ssl_session_id"] = "0";
            this.message = message;
            this.buf = args[1];
        },
        onLeave: function(retval: any) {
            retval = parseInt(retval);
            if (retval < 0) return;
            
            this.message["contentType"] = "datalog";
            send(this.message, this.buf.readByteArray(retval));
        }
    })
}
```

**Sources:** [agent/ssl_lib/s2ntls.ts:83-162]()

### File Descriptor Extraction

S2N-TLS provides dedicated functions to retrieve file descriptors from connection objects:

[agent/ssl_lib/s2ntls.ts:82-84]()
```typescript
// These return the file descriptor via output parameter
S2nTLS.s2n_get_read_fd = new NativeFunction(
    this.addresses[this.moduleName]["s2n_connection_get_read_fd"], 
    "int", 
    ["pointer", "pointer"]
);

S2nTLS.s2n_get_write_fd = new NativeFunction(
    this.addresses[this.moduleName]["s2n_connection_get_write_fd"], 
    "int", 
    ["pointer", "pointer"]
);
```

**Usage Pattern:**
```typescript
var fdPtr = Memory.alloc(Process.pointerSize) as NativePointer;
S2nTLS.s2n_get_read_fd(connection_ptr, fdPtr);
var fd = fdPtr.readInt();
```

**Sources:** [agent/ssl_lib/s2ntls.ts:82-84]()

### Platform Differences

The Android and Linux implementations are nearly identical, with the only difference being the execution context:

**Linux:**
```typescript
export class S2nTLS_Linux extends S2nTLS {
    constructor(public moduleName: string, public socket_library: String, is_base_hook: boolean) {
        super(moduleName, socket_library);
    }
    
    execute_hooks() {
        this.install_plaintext_read_hook();
        this.install_plaintext_write_hook();
        this.install_tls_keys_callback_hook();
    }
}
```

**Android:**
```typescript
export class S2nTLS_Android extends S2nTLS {
    constructor(public moduleName: string, public socket_library: String, is_base_hook: boolean) {
        super(moduleName, socket_library);
    }
    
    execute_hooks() {
        this.install_plaintext_read_hook();
        this.install_plaintext_write_hook();
        this.install_tls_keys_callback_hook();
    }
}
```

Both platforms use the same base implementation with no architectural differences.

**Sources:** [agent/linux/s2ntls_linux.ts:1-62](), [agent/android/s2ntls_android.ts:1-64]()

### Usage Examples

**Automatic S2N-TLS Detection:**
```bash
# friTap detects s2n-tls by module name
fritap -k keys.log application_using_s2n

# List detected libraries
fritap --list-libraries application_using_s2n
```

**With Custom Offsets:**
```bash
# For custom builds or unusual loading patterns
fritap --offsets s2n_offsets.json -k keys.log app
```

**Example offsets.json:**
```json
{
    "s2n": {
        "s2n_send": {
            "address": "0x1234",
            "absolute": false
        },
        "s2n_recv": {
            "address": "0x5678",
            "absolute": false
        },
        "s2n_config_set_key_log_cb": {
            "address": "0xABCD",
            "absolute": false
        }
    }
}
```

---

## Specialized Libraries

In addition to Rustls and S2N-TLS, friTap supports several specialized TLS libraries commonly found in specific environments.

### Supported Specialized Libraries

| Library | Platform Support | Hooking Method | Key Extraction | Traffic Interception |
|---------|-----------------|----------------|----------------|---------------------|
| **NSS** | Linux, Android | Symbol-based | ✓ Full | ✓ Full |
| **GnuTLS** | Linux, Android | Symbol-based | ✓ Full | ✓ Full |
| **WolfSSL** | Linux, Windows, Android | Symbol-based | ✓ Full | ✓ Full |
| **mbedTLS** | Linux, Android | Symbol-based | ✓ Full | ✓ Full |
| **Go TLS** | All platforms | Pattern-based | Keys only | Limited |
| **MatrixSSL** | Linux | Symbol-based | ✓ Full | ✓ Full |
| **BouncyCastle** | Android (Java) | Java hooks | ✓ Full | ✓ Full |
| **Mono BTLS** | Android | Symbol-based | ✓ Full | ✓ Full |

**Sources:** [docs/libraries/index.md:1-356]()

### NSS (Network Security Services)

NSS is Mozilla's cryptographic library used by Firefox and related applications.

**Detection Pattern:**
```typescript
module_library_mapping[`*libnspr*.so*`] = ["PR_Write", "PR_Read", "PR_FileDesc2NativeHandle"];
module_library_mapping[`*libnss*.so*`] = ["SSL_ImportFD", "SSL_get_session_id"];
```

**Key Functions:**
- `PR_Write` / `PR_Read` - Plaintext I/O operations
- `SSL_ImportFD` - TLS context creation
- `PR_FileDesc2NativeHandle` - File descriptor extraction

**Keylog Support:**
NSS has built-in keylog callback support similar to OpenSSL's `SSL_CTX_set_keylog_callback`.

**Sources:** Documentation references to NSS support across platforms

### GnuTLS

GNU TLS library commonly found in Linux applications.

**Detection Pattern:**
```typescript
module_library_mapping[`*libgnutls*.so*`] = [
    "gnutls_record_send",
    "gnutls_record_recv",
    "gnutls_session_get_desc"
];
```

**Key Functions:**
- `gnutls_record_send` - Send encrypted data
- `gnutls_record_recv` - Receive encrypted data  
- `gnutls_session_get_desc` - Get session descriptor for socket info
- `gnutls_session_get_data` - Extract session data for keys

**Sources:** Platform documentation references

### WolfSSL

Embedded TLS library optimized for resource-constrained environments.

**Detection Pattern:**
```typescript
module_library_mapping[`*libwolfssl*.so*`] = [
    "wolfSSL_write",
    "wolfSSL_read",
    "wolfSSL_get_fd"
];
```

**Key Functions:**
- `wolfSSL_write` / `wolfSSL_read` - Plaintext I/O
- `wolfSSL_get_fd` - File descriptor extraction
- `wolfSSL_get_session` - Session data for key extraction

**Sources:** Platform documentation references

### mbedTLS

Lightweight TLS implementation for embedded systems.

**Detection Pattern:**
```typescript
module_library_mapping[`*libmbedtls*.so*`] = [
    "mbedtls_ssl_write",
    "mbedtls_ssl_read",
    "mbedtls_ssl_get_session"
];
```

**Key Functions:**
- `mbedtls_ssl_write` / `mbedtls_ssl_read` - Data transfer
- `mbedtls_ssl_get_session` - Session extraction
- `mbedtls_ssl_conf_dbg` - Debug callback for key logging

**Sources:** Platform documentation references

### Go TLS

Go's standard library TLS implementation.

**Characteristics:**
- Statically linked into Go binaries
- No exported symbols (stripped)
- Requires pattern-based hooking or Go-specific techniques
- Limited to key extraction only (no plaintext interception)

**Detection:**
Go binaries are detected by their build metadata and symbol patterns.

**Hooking Strategy:**
Pattern-based hooking of key derivation functions in the Go runtime.

**Sources:** [docs/libraries/index.md:19]()

---

## Pattern-Based Hooking Deep Dive

Modern TLS libraries often lack symbols, requiring pattern-based hooking. This section details the general approach used across libraries.

### PatternBasedHooking Class

```mermaid
graph TB
    subgraph "Pattern Hooking Workflow"
        Pattern["Pattern Definition<br/>patterns.json or built-in"]
        
        Arch["Architecture Detection<br/>Process.arch"]
        
        Select["get_CPU_specific_pattern()<br/>Select pattern for current arch"]
        
        Scan["Memory.scan()<br/>Search module memory"]
        
        Match["Pattern Match Found"]
        
        Hook["Interceptor.attach()<br/>Install hook at matched address"]
        
        Callback["Execute Callback<br/>dumpKeys, etc."]
        
        Pattern --> Arch
        Arch --> Select
        Select --> Scan
        Scan --> Match
        Match --> Hook
        Hook --> Callback
        
        subgraph "Fallback Strategy"
            PrimaryFail["Primary pattern fails"]
            FallbackPattern["Try fallback pattern"]
            SecondFallback["Try second_fallback pattern"]
            
            Match -->|"No match"| PrimaryFail
            PrimaryFail --> FallbackPattern
            FallbackPattern --> SecondFallback
        end
    end
    
    style Match fill:#e6ffe6,stroke:#333,stroke-width:2px
    style PrimaryFail fill:#ffe6e6,stroke:#333,stroke-width:2px
```

**Sources:** [agent/shared/pattern_based_hooking.ts](), [agent/android/rustls_android.ts:85-102]()

### Pattern Format

Patterns are defined with wildcards (`??`) for variable bytes and exact matches for fixed bytes:

```typescript
{
    "x64": {
        // Primary pattern - most specific
        "primary": "48 81 EC 18 01 00 00 4C 89 4C 24 40 48 89 7C 24 48",
        
        // Fallback - shorter, more permissive
        "fallback": "48 81 EC 18 01 00 00 4C 89 4C 24 40",
        
        // Second fallback - minimal match
        "second_fallback": "48 81 EC ?? 01 00 00 4C 89 ?? 24"
    },
    "arm64": {
        "primary": "FF 83 04 D1 FD 7B 0C A9 FC 6F 0D A9 FA 67 0E A9",
        "fallback": "FF 83 04 D1 FD 7B 0C A9 FC 6F 0D A9"
    }
}
```

**Wildcard Usage:**
- `??` matches any byte value
- Fixed hex values must match exactly
- Patterns should be unique within the module

**Sources:** [agent/android/rustls_android.ts:20-80]()

### Pattern Generation with BoringSecretHunter

For unsupported library versions, use BoringSecretHunter to generate patterns:

```bash
# Generate patterns for a custom Rustls build
python BoringSecretHunter.py --target librustls_custom.so --output patterns.json

# Review generated patterns
cat patterns.json

# Use with friTap
fritap --patterns patterns.json -k keys.log application
```

**Sources:** Referenced in documentation files

### Hook Categories

Pattern hooks are categorized by their purpose:

```json
{
    "module_name": "librustls.so",
    "patterns": {
        "Dump-Keys": {
            "primary": "...",
            "description": "TLS 1.3 key derivation"
        },
        "Install-Key-Log-Callback": {
            "primary": "...",
            "description": "Config builder hook point"
        },
        "SSL_Read": {
            "primary": "...",
            "description": "Plaintext read operation"
        },
        "SSL_Write": {
            "primary": "...",
            "description": "Plaintext write operation"
        }
    }
}
```

**Sources:** [agent/shared/pattern_based_hooking.ts](), documentation references

---

## Troubleshooting Modern Libraries

### Library Not Detected

```bash
# Check loaded modules
fritap --list-libraries application

# Enable debug output
fritap -do -v application | grep -i "rustls\|s2n"

# Check for stripped symbols
nm -D librustls.so | wc -l  # Linux
# If count < 5, library is stripped
```

### Pattern Matching Failures

```bash
# Generate custom patterns
python BoringSecretHunter.py --target library.so --output patterns.json

# Test patterns
fritap --patterns patterns.json -do -v application

# Try with different architectures
fritap --patterns patterns_arm64.json -k keys.log application
```

### Key Extraction Issues

**Check TLS Version:**
- Rustls TLS 1.2 and TLS 1.3 use different functions
- S2N-TLS automatically handles both versions

**Verify Callback Installation:**
```bash
# Enable verbose output to see callback installation
fritap -v application 2>&1 | grep -i "callback\|keylog"
```

**Manual Offset Configuration:**
```bash
# For unsupported versions
fritap --offsets library_offsets.json -k keys.log app
```

**Sources:** [docs/troubleshooting/](), [agent/ssl_lib/rustls.ts](), [agent/ssl_lib/s2ntls.ts]()

### Platform-Specific Issues

**Android:**
- Check if library is loaded in Java or native layer
- Verify correct architecture (arm64 vs arm32)
- Ensure frida-server is running with appropriate permissions

**Linux:**
- Check for multiple library versions loaded
- Verify symbol availability with `nm -D`
- Consider using LD_PRELOAD for consistent loading

**Sources:** [docs/platforms/android.md](), [docs/platforms/linux.md]()

---

## Best Practices

### Library Selection Strategy

1. **Prefer symbol-based hooking** when exports are available (S2N-TLS, WolfSSL with symbols)
2. **Use pattern-based hooking** for stripped libraries (statically-linked Rustls)
3. **Leverage callback injection** when library supports it (Rustls, S2N-TLS)
4. **Fallback to manual offsets** for unique/custom builds

### Performance Considerations

**Pattern Scanning Overhead:**
- Pattern matching at module load time adds minimal overhead
- Once matched, performance is equivalent to symbol-based hooking
- Multiple fallback patterns increase load time slightly

**Memory Impact:**
- Rustls hooks allocate minimal memory for callbacks
- S2N-TLS file descriptor lookups are fast
- Pattern scanning doesn't persist after initial match

### Testing New Versions

```bash
# Test with known-good application first
fritap -k test.log known_working_app

# Enable full debug output for new versions
fritap -do -v new_version_app 2>&1 | tee debug.log

# Generate custom patterns if needed
python BoringSecretHunter.py --target new_library.so --output patterns.json
fritap --patterns patterns.json -k keys.log new_version_app
```

**Sources:** General best practices from implementation files

---

## Summary

Modern TLS libraries require specialized hooking techniques:

| Library | Primary Strategy | Key Extraction | Complexity |
|---------|-----------------|----------------|------------|
| **Rustls** | Pattern-based (stripped) or Symbol-based | Callback + Memory parsing | High |
| **S2N-TLS** | Symbol-based | Native keylog callback | Low |
| **NSS** | Symbol-based | PR_Write/PR_Read hooks | Medium |
| **GnuTLS** | Symbol-based | gnutls_record_* hooks | Medium |
| **WolfSSL** | Symbol-based | wolfSSL_* hooks | Medium |
| **Go TLS** | Pattern-based | Key derivation hooks | High |

For platform-specific library implementations, see:
- Linux: [Linux Platform Guide](#4.1)
- Android: [Android Platform Guide](#4.3)
- Windows: [Windows Platform Guide](#4.2)

For advanced pattern-based hooking techniques, see [Pattern-Based Hooking](#6.1).

**Sources:** [agent/ssl_lib/rustls.ts](), [agent/ssl_lib/s2ntls.ts](), [docs/libraries/index.md](), all platform implementation files

---

# Page: Cronet and Flutter

# Cronet and Flutter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [USAGE.md](USAGE.md)
- [agent/android/android_agent.ts](agent/android/android_agent.ts)
- [agent/android/conscrypt.ts](agent/android/conscrypt.ts)
- [agent/android/cronet_android.ts](agent/android/cronet_android.ts)
- [agent/shared/pattern_based_hooking.ts](agent/shared/pattern_based_hooking.ts)
- [agent/ssl_lib/cronet.ts](agent/ssl_lib/cronet.ts)
- [images/live_view.png](images/live_view.png)
- [offsets_example.json](offsets_example.json)
- [pattern.json](pattern.json)

</details>



## Purpose and Scope

This page documents friTap's support for **Cronet** and **Flutter** applications, which present unique challenges due to their use of statically-linked BoringSSL. Unlike traditional SSL libraries that export symbols, Cronet and Flutter embed BoringSSL directly into their binaries without symbolic information, requiring pattern-based memory scanning to locate and hook SSL/TLS functions.

For general information about pattern-based hooking mechanisms, see [Pattern-Based Hooking](#6.1). For other TLS libraries using standard symbol-based approaches, see [OpenSSL and BoringSSL](#5.1).

**Key Topics Covered:**
- Architecture of Cronet/Flutter hooking on Android
- Module exclusion mechanisms to avoid false positives
- Pattern set variants (default, stable_cronet, libsignal)
- Dual hooking strategy: pattern-based vs. callback injection
- Integration with BoringSecretHunter for pattern generation

---

## Why Pattern-Based Hooking is Required

### Statically-Linked BoringSSL Challenge

Cronet (Chrome's networking library) and Flutter both statically link BoringSSL into their shared libraries. This creates several problems for dynamic instrumentation:

| **Issue** | **Impact** | **friTap Solution** |
|-----------|-----------|---------------------|
| No exported symbols | Cannot use `Module.getExportByName()` | Memory pattern scanning |
| Stripped binaries | No function names in symbol table | Byte pattern matching |
| Version-specific offsets | Addresses change across builds | Multiple fallback patterns |
| Custom builds | Non-standard BoringSSL variants | Architecture-specific patterns |

**Example Modules:**
- `libcronet.so` - Cronet library
- `libflutter.so` - Flutter engine
- `libsignal_jni.so` - Signal's BoringSSL
- `libringrtc_rffi.so` - WebRTC with BoringSSL
- `monochrome.so` - Chrome browser

Sources: [agent/android/cronet_android.ts:1-10](), [agent/android/android_agent.ts:142-154]()

---

## Architecture Overview

### Class Hierarchy

```mermaid
graph TB
    subgraph "Base Layer"
        CronetBase["Cronet<br/>(agent/ssl_lib/cronet.ts)"]
    end
    
    subgraph "Platform-Specific Layer"
        CronetAndroid["Cronet_Android<br/>(agent/android/cronet_android.ts)"]
    end
    
    subgraph "Hooking Infrastructure"
        PatternHooking["PatternBasedHooking<br/>(shared/pattern_based_hooking.ts)"]
        SharedFunctions["shared_functions<br/>readAddresses, isSymbolAvailable"]
    end
    
    subgraph "Pattern Sources"
        DefaultPatterns["default_pattern<br/>x64, x86, arm64, arm"]
        StableCronet["STABLE_CRONET_PATTERNS<br/>arm64-specific"]
        LibsignalPatterns["LIBSIGNAL_PATTERNS<br/>arm64-specific"]
        JSONPatterns["patterns.json<br/>User-provided"]
    end
    
    CronetBase --> CronetAndroid
    CronetAndroid --> PatternHooking
    CronetAndroid --> SharedFunctions
    
    CronetAndroid --> DefaultPatterns
    CronetAndroid --> StableCronet
    CronetAndroid --> LibsignalPatterns
    PatternHooking --> JSONPatterns
    
    style CronetAndroid fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Cronet Architecture: Class Structure and Pattern Sources**

### Component Responsibilities

**`Cronet` Base Class** [agent/ssl_lib/cronet.ts:7-206]()
- Manages library method mappings for symbols (if available)
- Implements `dumpKeys()` for TLS key extraction
- Provides `get_client_random()` to extract SSL struct data
- Defines `keylog_callback` for callback-based key logging

**`Cronet_Android` Extended Class** [agent/android/cronet_android.ts:37-222]()
- Adds Android-specific pattern definitions
- Implements `install_key_extraction_pattern_hook()` for pattern-based hooking
- Provides `install_tls_keys_callback_hook()` for callback injection
- Contains logic for symbol-based fallback
- Manages module exclusion logic

Sources: [agent/ssl_lib/cronet.ts:7-50](), [agent/android/cronet_android.ts:37-70]()

---

## Module Detection and Exclusion

### Module Exclusion Lists

friTap excludes certain modules to prevent false positives and avoid hooking non-Cronet BoringSSL instances:

```typescript
const EXCLUDED_MODULE_SUFFIXES = [
    "_libpki.so", 
    "_libcrypto.so", 
    "libmainlinecronet.136.0.7091.2.so", 
    "libsignal_jni_testing.so"
];

const EXCLUDED_MODULE_PRAEFIXES = [
    "libmainlinecronet."
];
```

**Exclusion Logic Flow:**

```mermaid
graph LR
    ModuleLoad["Module Loaded<br/>dlopen/android_dlopen_ext"]
    CheckSuffix{"Matches<br/>EXCLUDED_MODULE_SUFFIXES?"}
    CheckPrefix{"Matches<br/>EXCLUDED_MODULE_PRAEFIXES?"}
    Skip["Skip Module<br/>devlog_debug: Skipping"]
    Determine["Determine Pattern Set"]
    Hook["Execute Hooking"]
    
    ModuleLoad --> CheckSuffix
    CheckSuffix -->|Yes| Skip
    CheckSuffix -->|No| CheckPrefix
    CheckPrefix -->|Yes| Skip
    CheckPrefix -->|No| Determine
    Determine --> Hook
    
    style Skip fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Module Exclusion Decision Flow**

### Module-to-Pattern Mapping

The `cronet_execute()` function determines which pattern set to use:

```mermaid
graph TD
    Entry["cronet_execute<br/>(moduleName, is_base_hook)"]
    CheckExclude{"Module in<br/>exclusion list?"}
    CheckStable{"moduleName starts with<br/>'stable_cronet'?"}
    CheckSignal{"moduleName contains<br/>'libsignal_jni' or 'libringrtc_rffi'?"}
    UseStable["Use STABLE_CRONET_PATTERNS"]
    UseSignal["Use LIBSIGNAL_PATTERNS"]
    UseDefault["Use default_pattern"]
    CreateInstance["new Cronet_Android"]
    ExecuteHooks["cronet.execute_hooks()"]
    
    Entry --> CheckExclude
    CheckExclude -->|Yes| Skip["Return early"]
    CheckExclude -->|No| CheckStable
    CheckStable -->|Yes| UseStable
    CheckStable -->|No| CheckSignal
    CheckSignal -->|Yes| UseSignal
    CheckSignal -->|No| UseDefault
    
    UseStable --> CreateInstance
    UseSignal --> CreateInstance
    UseDefault --> CreateInstance
    CreateInstance --> ExecuteHooks
    
    style CreateInstance fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Pattern Selection Logic**

Sources: [agent/android/cronet_android.ts:9-10](), [agent/android/cronet_android.ts:225-241]()

---

## Pattern Sets by Architecture

### Default Patterns

The `Cronet_Android` class defines architecture-specific patterns for standard Cronet builds:

| **Architecture** | **Pattern Type** | **Purpose** |
|-----------------|------------------|-------------|
| x64 | Primary + Fallback | Hook `ssl_log_secret()` in x86-64 code |
| x86 | Primary + Fallback | Hook `ssl_log_secret()` in 32-bit x86 code |
| arm64 | Primary + Fallback + Second Fallback | Hook `ssl_log_secret()` in ARM64 code |
| arm | Primary + Fallback | Hook `ssl_log_secret()` in 32-bit ARM code |

**Example ARM64 Pattern Structure:**
```typescript
"arm64": {
    primary: "3F 23 03 D5 FF ?3 01 D1 FD 7B 0? A9 F6 57 0? A9 F4 4F 0? A9 FD ?3 0? 91 08 34 40 F9 08 1? 41 F9 ?8 0? 00 B4",
    fallback: "3F 23 03 D5 FF ?3 02 D1 FD 7B 0? A9 F? ?? 0? ?9 F6 57 0? A9 F4 4F 0? A9 FD ?3 01 91 08 34 40 F9 08 ?? 41 F9 ?8 ?? 00 B4",
    second_fallback: "3F 23 03 D5 FF C3 05 D1 FD 7B 14 A9 FC 57 15 A9 F4 4F 16 A9 FD 03 05 91 54 D0 3B D5 88 16 40 F9 40 00 80 52 F3"
}
```

**Wildcard Characters:**
- `?` = Any nibble (4 bits)
- Patterns match function prologues and key memory accesses

Sources: [agent/android/cronet_android.ts:43-63]()

### Stable Cronet Patterns

Specific pattern set for `stable_cronet` module variants (currently ARM64 only):

```typescript
const STABLE_CRONET_PATTERNS = {
    "arm64": {
        primary:  "FF 83 02 D1 FD 7B 05 A9 F9 33 00 F9 F8 5F 07 A9 F6 57 08 A9 F4 4F 09 A9 FD 43 01 91 58 D0 3B D5 08 17 40 F9 A8 83 1F F8 08 34 40 F9 08 21 41 F9 28 11",
        fallback: "3F 23 03 D5 FF ?3 02 D1 FD 7B 0? A9 F? ?? 0? ?9 F6 57 0? A9 F4 4F 0? A9 FD ?3 01 91 08 34 40 F9 08 ?? 41 F9 ?8 ?? 00 B4"
    }
};
```

**Usage:** Automatically selected when module name starts with `"stable_cronet"`.

Sources: [agent/android/cronet_android.ts:22-27](), [agent/android/cronet_android.ts:234-235]()

### libsignal Patterns

Pattern set for Signal messenger and related WebRTC libraries:

```typescript
const LIBSIGNAL_PATTERNS = {
    "arm64": {
        primary:  "FF 43 02 D1 FD 7B 05 A9 F? ?? 0? ?9 F6 57 07 A9 F4 4F 08 A9 FD 43 01 91 5? D0 3B D5 ?8 1? 40 F9 A8 83 1F F8 08 34 40 F9 08 11 41 F9 ?8 0? 00 B4",
        fallback: "3F 23 03 D5 FF 43 02 D1 FD 7B 05 A9 F8 5F 06 A9 F6 57 07 A9 F4 4F 08 A9 FD 43 01 91 08 34 40 F9 08 21 41 F9 C8 11 00 B4"
    }
};
```

**Triggered by modules:**
- `libsignal_jni.so`
- `libringrtc_rffi.so`

Sources: [agent/android/cronet_android.ts:29-35](), [agent/android/cronet_android.ts:236-237]()

---

## Dual Hooking Strategy

### Strategy Selection Logic

```mermaid
graph TD
    ExecuteHooks["execute_hooks()"]
    CheckCallbacks{"are_callbacks_symbols_available()?"}
    InstallCallback["install_tls_keys_callback_hook()<br/>Hook SSL_CTX_new/SSL_new<br/>Inject keylog_callback"]
    InstallPattern["install_key_extraction_pattern_hook()<br/>Pattern scan for ssl_log_secret()"]
    CheckSuccess{"Pattern<br/>hooking<br/>success?"}
    SymbolFallback["execute_symbol_based_hooking()<br/>Try getExportByName('ssl_log')"]
    Done["Return success"]
    
    ExecuteHooks --> CheckCallbacks
    CheckCallbacks -->|Yes<br/>SSL_CTX_set_keylog_callback<br/>available| InstallCallback
    CheckCallbacks -->|No| InstallPattern
    InstallCallback --> Done
    
    InstallPattern --> CheckSuccess
    CheckSuccess -->|Yes| Done
    CheckSuccess -->|No| SymbolFallback
    SymbolFallback --> Done
    
    style InstallCallback fill:#f9f9f9,stroke:#333,stroke-width:2px
    style InstallPattern fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Hooking Strategy Decision Tree**

### Callback-Based Approach

**When Available:** If `SSL_CTX_set_keylog_callback` and `SSL_CTX_new` symbols are present (rare for Cronet).

**Implementation Flow:**
1. Hook `SSL_new` → inject keylog callback into SSL context
2. Hook `SSL_CTX_new` (fallback) → inject callback on context creation
3. Hook `SSL_CTX_set_keylog_callback` → intercept app's own callbacks

**Code Reference:** [agent/android/cronet_android.ts:145-199]()

```mermaid
sequenceDiagram
    participant App as "Application"
    participant SSL_new as "SSL_new(ctx)"
    participant Hook as "friTap Hook"
    participant Callback as "keylog_callback"
    
    App->>SSL_new: Create new SSL connection
    SSL_new->>Hook: onEnter(ctx)
    Hook->>Hook: SSL_CTX_set_keylog_callback(ctx, callback)
    Hook->>SSL_new: Continue execution
    SSL_new->>App: Return SSL*
    
    Note over App,Callback: Later, during TLS handshake...
    
    App->>Callback: TLS key material ready
    Callback->>Hook: Extract key line
    Hook->>Hook: send({contentType: "keylog", keylog: line})
```

**Callback-Based Key Extraction Flow**

Sources: [agent/android/cronet_android.ts:145-199](), [agent/android/cronet_android.ts:201-206]()

### Pattern-Based Approach

**Primary Method:** Used when symbols are unavailable (most common for Cronet/Flutter).

**Pattern Hooking Process:**

```mermaid
graph TD
    Start["install_key_extraction_pattern_hook()"]
    FindModule["Process.findModuleByName(module_name)"]
    CreateHooker["new PatternBasedHooking(cronetModule)"]
    CheckJSON{"isPatternReplaced()?<br/>User provided patterns.json?"}
    
    UseJSON["hooker.hook_DumpKeys()<br/>Use patterns from JSON"]
    UseDefault["hooker.hookModuleByPattern()<br/>Use default_pattern for arch"]
    
    ScanMemory["Memory.scan()<br/>Search for byte patterns"]
    MatchFound{"Pattern<br/>matched?"}
    InstallHook["Interceptor.attach(address)<br/>onEnter: dumpKeys()"]
    
    Fallback["Try fallback pattern"]
    SecondFallback["Try second_fallback pattern"]
    NoSuccess["no_hooking_success = true"]
    
    Start --> FindModule
    FindModule --> CreateHooker
    CreateHooker --> CheckJSON
    
    CheckJSON -->|Yes| UseJSON
    CheckJSON -->|No| UseDefault
    
    UseJSON --> ScanMemory
    UseDefault --> ScanMemory
    
    ScanMemory --> MatchFound
    MatchFound -->|Yes| InstallHook
    MatchFound -->|No Primary| Fallback
    Fallback -->|No Fallback| SecondFallback
    SecondFallback -->|No Match| NoSuccess
    
    style InstallHook fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Pattern Hooking Process Flow**

**Arguments to `dumpKeys()` from Pattern Match:**
```
args[0]: label pointer (e.g., "CLIENT_HANDSHAKE_TRAFFIC_SECRET")
args[1]: SSL struct pointer
args[2]: key data pointer
args[3]: key length (optional, may need heuristic)
```

Sources: [agent/android/cronet_android.ts:81-112](), [agent/android/cronet_android.ts:93-108]()

### Symbol-Based Fallback

If pattern matching fails, friTap attempts symbol-based hooking as a last resort:

```typescript
execute_symbol_based_hooking(hooker) {
    if (hooker.no_hooking_success) {
        let symbols = Process.getModuleByName(this.module_name)
            .enumerateSymbols()
            .filter(exports => exports.name.toLowerCase().includes("ssl_log"));
        
        if (symbols.length > 0) {
            Interceptor.attach(symbols[0].address, {
                onEnter: function(args) {
                    dumpKeysFunc(args[1], args[0], args[2]);
                }
            });
        }
    }
}
```

**Note:** For `libwarp_mobile.so`, there's a known issue where CLIENT_RANDOM extraction may not work correctly.

Sources: [agent/android/cronet_android.ts:115-143]()

---

## Key Extraction Implementation

### dumpKeys() Method

The `dumpKeys()` method handles TLS key material extraction from hooked function arguments:

```mermaid
graph TD
    Entry["dumpKeys(labelPtr, sslStructPtr, keyPtr, keyLen?)"]
    
    ReadLabel["Read label string<br/>labelPtr.readCString()"]
    ExtractRandom["get_client_random_from_ssl_struct()<br/>Extract 32-byte CLIENT_RANDOM"]
    DetermineKeyLen{"keyLen<br/>reasonable?"}
    UseProvided["Use provided keyLen<br/>Clamp to 32 or 48 bytes"]
    UseHeuristic["keyLenheuristic()<br/>Scan memory for key boundary"]
    
    ReadKey["keyPtr.readByteArray(KEY_LENGTH)<br/>Extract key material"]
    FormatHex["get_hex_string_from_byte_array()<br/>Convert to hex string"]
    SendMessage["send({<br/>contentType: 'keylog',<br/>keylog: 'LABEL CLIENT_RANDOM KEY'<br/>})"]
    
    Entry --> ReadLabel
    Entry --> ExtractRandom
    Entry --> DetermineKeyLen
    
    DetermineKeyLen -->|Yes| UseProvided
    DetermineKeyLen -->|No| UseHeuristic
    
    UseProvided --> ReadKey
    UseHeuristic --> ReadKey
    ReadKey --> FormatHex
    
    ReadLabel --> SendMessage
    ExtractRandom --> SendMessage
    FormatHex --> SendMessage
    
    style SendMessage fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Key Extraction Flow in dumpKeys()**

### Client Random Extraction

The `get_client_random_from_ssl_struct()` method extracts the 32-byte CLIENT_RANDOM from the SSL struct:

**Architecture-Specific Offsets:**

| **Architecture** | **s3 Pointer Offset** |
|-----------------|----------------------|
| x64, arm64 | `0x30` |
| ia32, arm | `0x2C` |

```typescript
get_client_random_from_ssl_struct(ssl_st_ptr: NativePointer): string {
    const SSL3_RANDOM_SIZE = 32;
    let offset_s3: number;
    
    switch (Process.arch) {
        case 'x64':
        case 'arm64':
            offset_s3 = 0x30;
            break;
        case 'ia32':
        case 'arm':
            offset_s3 = 0x2C;
            break;
    }
    
    const s3_ptr = ssl_st_ptr.add(offset_s3).readPointer();
    const client_random_ptr = s3_ptr.add(0x30); // client_random offset in s3
    return get_hex_string_from_byte_array(
        client_random_ptr.readByteArray(SSL3_RANDOM_SIZE)
    );
}
```

Sources: [agent/ssl_lib/cronet.ts:72-96](), [agent/ssl_lib/cronet.ts:56-70]()

### Key Length Heuristics

When key length is not provided or unreasonable, friTap uses heuristics:

**TLS 1.2:**
- `CLIENT_RANDOM` → Always 48 bytes (master secret)

**TLS 1.3:**
- Read bytes until encountering zeros or reaching max length
- Common lengths: 32 bytes (SHA-256), 48 bytes (SHA-384)
- Clamp calculated length to nearest valid size

```typescript
keyLenheuristic(label: string, keyPtr: NativePointer): number {
    if (label === "CLIENT_RANDOM") {
        return 48; // TLS 1.2 master secret
    }
    
    let calculatedKeyLength = 0;
    while (calculatedKeyLength < 64) {
        const byte = keyPtr.add(calculatedKeyLength).readU8();
        if (byte === 0 && calculatedKeyLength >= 20) break;
        calculatedKeyLength++;
    }
    
    if (calculatedKeyLength > 24 && calculatedKeyLength <= 42) return 32;
    if (calculatedKeyLength >= 46 && calculatedKeyLength <= 49) return 48;
    return 32; // fallback
}
```

Sources: [agent/ssl_lib/cronet.ts:107-146]()

---

## Integration with BoringSecretHunter

### Pattern Generation Tool

**BoringSecretHunter** is a companion tool for automatically extracting byte patterns from Cronet/Flutter libraries:

**GitHub:** [https://github.com/monkeywave/BoringSecretHunter](https://github.com/monkeywave/BoringSecretHunter)

**Purpose:**
- Analyze stripped BoringSSL binaries
- Identify `ssl_log_secret()` function signature
- Generate primary and fallback byte patterns
- Output patterns in friTap-compatible JSON format

**Typical Workflow:**

```mermaid
graph LR
    Binary["Target Binary<br/>libcronet.so / libflutter.so"]
    BSH["BoringSecretHunter<br/>Static Analysis"]
    Patterns["patterns.json<br/>Generated Patterns"]
    friTap["friTap Agent<br/>Pattern-Based Hooking"]
    Keys["Extracted TLS Keys<br/>NSS Key Log Format"]
    
    Binary --> BSH
    BSH --> Patterns
    Patterns --> friTap
    friTap --> Keys
    
    style BSH fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**BoringSecretHunter Integration Workflow**

### Pattern JSON Format

friTap accepts custom patterns via `--patterns` CLI flag or `patterns.json` file:

**Example Structure:**
```json
{
  "modules": {
    "libcronet.so": {
      "android": {
        "arm64": {
          "Dump-Keys": {
            "primary": "FF 43 02 D1 FD 7B 05 A9 ...",
            "fallback": "3F 23 03 D5 FF 43 02 D1 ..."
          }
        }
      }
    }
  }
}
```

**Pattern Categories for Cronet/Flutter:**
- `"Dump-Keys"`: Matches `ssl_log_secret()` function prologue
- `"Install-Key-Log-Callback"`: (Optional) Matches callback installation
- `"KeyLogCallback-Function"`: (Optional) Matches callback function
- `"SSL_Read"`: (Optional) Matches read operations
- `"SSL_Write"`: (Optional) Matches write operations

**Loading Logic:** [agent/android/cronet_android.ts:93-108]()

When `isPatternReplaced()` returns true (user provided patterns), friTap uses `hook_DumpKeys()` from the JSON instead of default patterns.

Sources: [USAGE.md:119-152](), [pattern.json:1-84](), [agent/android/cronet_android.ts:93-98]()

---

## Module Registration in Android Agent

### Dynamic Loader Integration

Cronet/Flutter modules are registered in the Android agent's module mapping:

```typescript
module_library_mapping[plattform_name] = [
    [/.*cronet.*\.so/, invokeHookingFunction(cronet_execute)],
    [/.*libringrtc_rffi.*\.so/, invokeHookingFunction(cronet_execute)],
    [/.*libsignal_jni.*\.so/, invokeHookingFunction(cronet_execute)],
    [/.*monochrome.*\.so/, invokeHookingFunction(cronet_execute)],
    [/.*libwarp_mobile.*\.so/, invokeHookingFunction(cronet_execute)],
    [/.*lib*quiche*.*\.so/, invokeHookingFunction(cronet_execute)],
    [/.*flutter.*\.so/, invokeHookingFunction(flutter_execute)],
    // ... other libraries
];
```

**Hooking Trigger:**
1. Static scan: All loaded modules matching regex patterns
2. Dynamic scan: `android_dlopen_ext` hook catches late-loaded modules

**Entry Point:** `cronet_execute(moduleName, is_base_hook)` from [agent/android/cronet_android.ts:225-276]()

Sources: [agent/android/android_agent.ts:149-154](), [agent/android/android_agent.ts:32-81]()

---

## Usage Examples

### Example 1: Default Pattern Hooking

**Command:**
```bash
python3 fritap.py -m com.example.app -k cronet.keys -v
```

**Behavior:**
- Detects Cronet modules via regex matching
- Uses default ARM64/x64 patterns from `Cronet_Android`
- Falls back through primary → fallback → second_fallback
- Logs keys to `cronet.keys` in NSS Key Log format

**Output:**
```
[*] libcronet.so was loaded & will be hooked on Android!
Pattern found at (primary_pattern) address: 0x7a3c4d8000 for module libcronet.so
Pattern-based hooks installed.
Installed ssl_log_secret() hooks using byte patterns for module libcronet.so.
```

### Example 2: Custom Patterns with JSON

**Command:**
```bash
python3 fritap.py -m com.signal -k signal.keys --patterns /path/to/patterns.json -v
```

**patterns.json:**
```json
{
  "modules": {
    "libsignal_jni.so": {
      "android": {
        "arm64": {
          "Dump-Keys": {
            "primary": "FF 43 02 D1 FD 7B 05 A9 F8 5F 06 A9 ...",
            "fallback": "3F 23 03 D5 FF 43 02 D1 ..."
          }
        }
      }
    }
  }
}
```

**Behavior:**
- Loads patterns from JSON via `isPatternReplaced()` check
- Uses `PatternBasedHooking.hook_DumpKeys()` with JSON patterns
- Supports module name with version numbers via regex matching

Sources: [USAGE.md:119-133](), [agent/android/cronet_android.ts:93-98]()

### Example 3: Generating Patterns with BoringSecretHunter

**Step 1: Extract library from device**
```bash
adb pull /data/app/~~hash/com.example.app-random/lib/arm64/libcronet.so
```

**Step 2: Run BoringSecretHunter**
```bash
python BoringSecretHunter.py --library libcronet.so --output patterns.json
```

**Step 3: Use generated patterns**
```bash
python3 fritap.py -m com.example.app -k keys.log --patterns patterns.json
```

Sources: [USAGE.md:152]()

---

## Troubleshooting

### Common Issues

| **Symptom** | **Possible Cause** | **Solution** |
|------------|-------------------|-------------|
| "None of the patterns worked" | Cronet version/build differs | Use BoringSecretHunter to generate new patterns |
| Module excluded automatically | Matches exclusion list | Check `EXCLUDED_MODULE_SUFFIXES/PRAEFIXES` |
| CLIENT_RANDOM incorrect | `libwarp_mobile.so` known issue | Use alternative TLS 1.3 labels (HANDSHAKE_TRAFFIC_SECRET) |
| No keys extracted | Symbols available, pattern skipped | Check `are_callbacks_symbols_available()` logic |
| Pattern found but no keys | Wrong pattern matched | Add second_fallback or adjust primary pattern |

### Debug Flags

**Enable debug output:**
```bash
python3 fritap.py -m com.example.app -do -v
```

**Key debug messages:**
- `"Using provided patterns for Cronet_Android"` - JSON patterns loaded
- `"Pattern found at (primary_pattern) address: 0x..."` - Pattern matched
- `"Trying Pattern: {json}"` - Current pattern being tested
- `"None of the patterns worked"` - All patterns failed

Sources: [agent/android/cronet_android.ts:66](), [agent/shared/pattern_based_hooking.ts:26]()

---

## Limitations and Known Issues

1. **libwarp_mobile.so CLIENT_RANDOM Issue**  
   The extracted CLIENT_RANDOM may not work correctly with this module (Cloudflare WARP).  
   Source: [agent/android/cronet_android.ts:121-122]()

2. **Architecture Coverage**  
   `STABLE_CRONET_PATTERNS` and `LIBSIGNAL_PATTERNS` only support ARM64 currently.  
   Source: [agent/android/cronet_android.ts:22-35]()

3. **Pattern Maintenance**  
   BoringSSL changes across Cronet versions require periodic pattern updates.

4. **No Traffic Decryption**  
   Unlike standard OpenSSL hooks, Cronet does not currently support SSL_read/SSL_write hooking (only key extraction).  
   Source: [agent/ssl_lib/cronet.ts:195-201]()

5. **Module Identification**  
   Module name matching is regex-based; unexpected module names may not be caught.  
   Source: [agent/android/android_agent.ts:149-154]()

---

## Summary

Cronet and Flutter support in friTap demonstrates advanced pattern-based hooking techniques necessary for statically-linked BoringSSL. The dual-strategy approach (callback injection when possible, pattern scanning when not) provides robust key extraction across diverse Android applications. Integration with BoringSecretHunter enables users to generate custom patterns for new Cronet/Flutter versions, making friTap extensible to future updates.

**Key Takeaways:**
- Pattern-based hooking is required due to stripped BoringSSL binaries
- Three pattern sets handle different Cronet variants (default, stable_cronet, libsignal)
- Module exclusion prevents false positives
- BoringSecretHunter automates pattern generation
- Fallback mechanisms (primary → fallback → second_fallback → symbols) ensure compatibility

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [USAGE.md](USAGE.md)
- [friTap/_ssl_log.js](friTap/_ssl_log.js)
- [friTap/about.py](friTap/about.py)
- [friTap/friTap.py](friTap/friTap.py)
- [friTap/ssl_logger.py](friTap/ssl_logger.py)
- [images/live_view.png](images/live_view.png)
- [offsets_example.json](offsets_example.json)
- [package.json](package.json)

</details>



This page documents friTap's advanced capabilities that extend beyond basic SSL/TLS interception. These features enable handling of complex applications, stripped binaries, multi-process architectures, and specialized analysis workflows.

For basic SSL/TLS library support details, see [SSL/TLS Library Support](#5). For platform-specific implementation details, see [Platform Support](#4). For standard usage patterns, see [Getting Started](#2).

---

## Overview of Advanced Capabilities

friTap provides several advanced feature categories to handle complex real-world scenarios:

| Feature Category | Primary Use Case | Key Flags |
|-----------------|------------------|-----------|
| Pattern-Based Hooking | Stripped binaries, statically-linked libraries | `--patterns` |
| Multi-Process Support | Chrome-like apps, Android services | `--enable_spawn_gating`, `--enable_child_gating` |
| Custom Extensions | User-defined instrumentation | `-c`, `--offsets` |
| Full Capture & Live Analysis | Complete network capture, real-time analysis | `--full_capture`, `-l` |
| Android-Specific | Root detection bypass, full packet capture | `--anti_root`, integrated tcpdump |
| Fallback Mechanisms | Socket info extraction failures | `--enable_default_fd` |
| Session Recording | Analysis automation | `-j` |

Sources: [README.md:20-72](), [friTap/friTap.py:235-287]()

---

## Advanced Feature Architecture

The following diagram shows how advanced features integrate with friTap's core architecture:

```mermaid
graph TB
    subgraph "CLI & Configuration"
        ArgParser["ArgParser<br/>friTap.py"]
        ConfigFlags["Configuration Flags<br/>--patterns, --offsets,<br/>--enable_spawn_gating, etc."]
    end
    
    subgraph "Python Host - SSL_Logger"
        SSLLogger["SSL_Logger<br/>ssl_logger.py:46-1227"]
        InitFriTap["init_fritap()<br/>Loads patterns/offsets"]
        Instrument["instrument()<br/>Creates Frida script"]
        SpawnHandler["on_spawn_added()<br/>Process gating"]
        ChildHandler["on_child_added()<br/>Child process hook"]
        LoadPatterns["load_patterns()<br/>Pattern file loading"]
    end
    
    subgraph "Frida Agent - JavaScript"
        AgentScript["agent/ssl_log.ts<br/>Compiled to _ssl_log.js"]
        PatternHooking["pattern_hooking message<br/>Receives pattern data"]
        OffsetHooking["offset_hooking message<br/>Receives offset data"]
        ModuleScanner["Memory.scan()<br/>Pattern matching"]
        DynamicLoader["dlopen/LoadLibrary hooks<br/>Dynamic detection"]
    end
    
    subgraph "Output & Analysis"
        LivePipe["Named Pipe<br/>/tmp/sharkfin"]
        FullCapture["Full Capture<br/>tcpdump integration"]
        JSONOutput["JSON Output<br/>session_data dict"]
    end
    
    ArgParser --> ConfigFlags
    ConfigFlags --> SSLLogger
    SSLLogger --> InitFriTap
    InitFriTap --> LoadPatterns
    SSLLogger --> Instrument
    SSLLogger --> SpawnHandler
    SSLLogger --> ChildHandler
    
    Instrument --> AgentScript
    LoadPatterns --> PatternHooking
    InitFriTap --> OffsetHooking
    
    AgentScript --> PatternHooking
    AgentScript --> OffsetHooking
    PatternHooking --> ModuleScanner
    OffsetHooking --> DynamicLoader
    
    SSLLogger --> LivePipe
    SSLLogger --> FullCapture
    SSLLogger --> JSONOutput
    
    style SSLLogger fill:#f9f9f9,stroke:#333,stroke-width:2px
    style AgentScript fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [friTap/ssl_logger.py:46-154](), [friTap/friTap.py:212-288]()

---

## Pattern-Based Hooking

Pattern-based hooking enables friTap to instrument stripped binaries or statically-linked SSL libraries where symbol-based hooking fails. This is critical for applications like Flutter (`libflutter.so`) and Cronet (`libcronet.so`) that statically link BoringSSL.

For comprehensive details on pattern-based hooking implementation, see [Pattern-Based Hooking](#6.1).

### Pattern File Format

Pattern files are JSON documents that define byte patterns for five hooking categories:

| Category | Purpose | Parsing Required |
|----------|---------|------------------|
| `Dump-Keys` | Direct key extraction from memory | Yes - friTap parses key structures |
| `Install-Key-Log-Callback` | Install keylog callback function | No - callback handles it |
| `KeyLogCallback-Function` | The callback function itself | No - direct key access |
| `SSL_Read` | Read function for decrypted data | N/A - data extraction |
| `SSL_Write` | Write function for decrypted data | N/A - data extraction |

Each category contains `primary` and `fallback` patterns to handle multiple binary variations.

Sources: [README.md:79-106](), [USAGE.md:119-208]()

### Pattern Scanning Flow

```mermaid
graph TB
    LoadPatterns["load_patterns()<br/>ssl_logger.py:703-721"]
    ParseJSON["JSON.parse()<br/>Validate pattern file"]
    SendToAgent["script.post()<br/>type: pattern_hooking"]
    
    AgentReceive["Agent receives<br/>pattern_hooking message"]
    MemoryScan["Memory.scan()<br/>Primary pattern search"]
    PrimaryMatch{Primary<br/>Match?}
    FallbackScan["Memory.scan()<br/>Fallback pattern"]
    FallbackMatch{Fallback<br/>Match?}
    SecondFallback["Memory.scan()<br/>second_fallback pattern"]
    
    InstallHook["Interceptor.attach()<br/>At matched address"]
    LogFailure["Log pattern failure"]
    
    LoadPatterns --> ParseJSON
    ParseJSON --> SendToAgent
    SendToAgent --> AgentReceive
    
    AgentReceive --> MemoryScan
    MemoryScan --> PrimaryMatch
    PrimaryMatch -->|Yes| InstallHook
    PrimaryMatch -->|No| FallbackScan
    FallbackScan --> FallbackMatch
    FallbackMatch -->|Yes| InstallHook
    FallbackMatch -->|No| SecondFallback
    SecondFallback --> LogFailure
    
    style MemoryScan fill:#f9f9f9,stroke:#333,stroke-width:2px
    style InstallHook fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [friTap/ssl_logger.py:703-721](), [friTap/ssl_logger.py:414-417]()

### Usage Example

```bash
# Using pre-generated patterns
fritap --patterns patterns.json -k keys.log com.example.app

# Generate patterns using BoringSecretHunter
docker run --rm -v "$(pwd)/binary":/usr/local/src/binaries \
  -v "$(pwd)/results":/host_output boringsecrethunter
fritap --patterns results/libflutter.so_patterns.json -k keys.log target_app
```

Sources: [README.md:93-104](), [USAGE.md:119-208]()

---

## Multi-Process Support

Modern applications frequently use multi-process architectures (Chrome renderer processes, Android services). friTap provides three mechanisms to handle these scenarios.

For detailed implementation and filtering logic, see [Multi-Process Support](#6.2).

### Multi-Process Mechanisms

```mermaid
graph TB
    subgraph "Process Detection"
        SpawnGating["--enable_spawn_gating<br/>Filtered spawns"]
        SpawnAll["--spawn_gating_all<br/>ALL spawns"]
        ChildGating["--enable_child_gating<br/>fork/clone children"]
    end
    
    subgraph "Frida Callbacks"
        OnSpawn["on_spawn_added()<br/>ssl_logger.py:588-598"]
        OnChild["on_child_added()<br/>ssl_logger.py:582-585"]
        ShouldInstrument["_should_instrument_spawn()<br/>ssl_logger.py:600-619"]
    end
    
    subgraph "Process Actions"
        Attach["device.attach(pid)"]
        Instrument["instrument(process)"]
        Resume["device.resume(pid)"]
        Skip["Resume immediately"]
    end
    
    SpawnGating --> OnSpawn
    SpawnAll --> OnSpawn
    ChildGating --> OnChild
    
    OnSpawn --> ShouldInstrument
    ShouldInstrument -->|Match| Attach
    ShouldInstrument -->|No Match| Skip
    OnChild --> Attach
    
    Attach --> Instrument
    Instrument --> Resume
    
    style ShouldInstrument fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Instrument fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [friTap/ssl_logger.py:582-619](), [friTap/friTap.py:264-269]()

### Process Filtering Logic

The `_should_instrument_spawn()` method implements intelligent filtering:

**For mobile applications:**
- Identifier format: `com.example.app` or `com.example.app:service`
- Matching: `identifier.startswith(target_app)`

**For desktop applications:**
- Extracts base executable name from paths
- Handles both forward slashes (`/`) and backslashes (`\`)
- Case-insensitive substring matching

Sources: [friTap/ssl_logger.py:600-619]()

### Usage Examples

```bash
# Spawn gating - filtered by target app name
fritap -m --enable_spawn_gating -p log.pcap com.example.app

# Spawn gating - ALL processes (use with caution)
fritap -m --spawn_gating_all -p log.pcap com.example.app

# Child gating - fork/clone only
fritap -m --enable_child_gating -p log.pcap com.example.app

# Combined approach
fritap -m --enable_spawn_gating --enable_child_gating \
  -p log.pcap -k keys.log com.example.app
```

Sources: [friTap/friTap.py:264-269](), [README.md:127-133]()

---

## Custom Extensions

friTap provides two extension mechanisms for custom instrumentation and manual address resolution.

For complete details on extensibility features, see [Custom Extensions](#6.3).

### Custom Frida Scripts

The `-c` flag allows injection of custom Frida scripts before friTap applies its hooks.

**Execution Order:**
1. Custom script loaded via `process.create_script()`
2. Custom script attached to message handler `on_custom_hook_message()`
3. Custom script executed with `.load()`
4. friTap agent script loaded and executed

**Message Protocol:**
Custom scripts must include a `"custom"` field in message payloads for friTap to display output:

```javascript
send({
    custom: "Your custom message here"
});
```

Sources: [friTap/ssl_logger.py:633-666](), [friTap/ssl_logger.py:564-578](), [USAGE.md:208-264]()

### Offset Configuration

The `--offsets` flag provides manual address resolution when symbol-based detection fails.

**Offset File Structure (`offsets_example.json`):**

```json
{
    "openssl": {
        "SSL_read": {
            "address": "0x15b4",
            "absolute": false
        },
        "SSL_write": {
            "address": "0x572115b4",
            "absolute": true
        }
    },
    "sockets": {
        "getpeername": {
            "address": "0x572115b4",
            "absolute": true
        }
    }
}
```

**Address Resolution Logic:**
- `"absolute": false` → `base_address + offset`
- `"absolute": true` → Use address directly
- Unspecified functions → Automatic detection

Sources: [offsets_example.json:1-55](), [USAGE.md:71-118](), [friTap/ssl_logger.py:184-194]()

### Custom Extension Integration

```mermaid
graph LR
    subgraph "Configuration Loading"
        OffsetsFile["offsets.json"]
        CustomScript["custom.js"]
        InitFriTap["init_fritap()<br/>ssl_logger.py:175-215"]
    end
    
    subgraph "Script Creation"
        CreateCustom["create_script()<br/>custom_script_string"]
        CreateFriTap["create_script()<br/>fritap_script_string"]
        CustomHandler["on_custom_hook_message<br/>ssl_logger.py:564-578"]
        MainHandler["on_fritap_message<br/>ssl_logger.py:381-560"]
    end
    
    subgraph "Message Passing"
        OffsetMessage["type: offset_hooking<br/>payload: offsets_data"]
        CustomMessage["custom field<br/>User-defined content"]
    end
    
    OffsetsFile --> InitFriTap
    CustomScript --> InitFriTap
    InitFriTap --> CreateCustom
    InitFriTap --> CreateFriTap
    
    CreateCustom --> CustomHandler
    CreateFriTap --> MainHandler
    
    CreateFriTap --> OffsetMessage
    CustomHandler --> CustomMessage
    
    style InitFriTap fill:#f9f9f9,stroke:#333,stroke-width:2px
    style CustomHandler fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [friTap/ssl_logger.py:175-215](), [friTap/ssl_logger.py:622-700]()

---

## Full Capture and Live Analysis

These features enable complete network capture and real-time traffic analysis beyond friTap's standard TLS-only capture.

For detailed implementation of full capture and live analysis, see [Full Capture and Live Analysis](#6.4).

### Full Capture Mode

Full capture mode (`--full_capture`) integrates tcpdump to capture all network traffic, not just decrypted TLS payloads. This is essential when:
- Libraries only support key extraction (not traffic interception)
- Complete network context is needed
- Post-analysis with Wireshark is required

**Key Implementation:**
- Requires `-k` flag for key material extraction
- On Android: Deploys platform-specific tcpdump binaries
- Builds BPF filters from traced socket information
- Generates Wireshark display filters

Sources: [README.md:135-143](), [friTap/friTap.py:247-248](), [friTap/friTap.py:356-364]()

### Live Analysis Mode

Live mode (`-l`) creates a named pipe for real-time Wireshark integration:

**Named Pipe Flow:**
1. friTap creates temporary directory and FIFO
2. Path printed: `/tmp/tmp<random>/fritap_sharkfin`
3. User opens pipe in Wireshark: `wireshark -k -i <pipe_path>`
4. Packets written in real-time
5. Cleanup on exit

**Important Limitation:** Cannot simultaneously write PCAP file and use live mode. Save captures using Wireshark's save functionality.

Sources: [friTap/ssl_logger.py:206-214](), [friTap/ssl_logger.py:371-378](), [USAGE.md:46-68]()

### Socket Tracing

The `-sot` flag enables comprehensive socket tracking without capturing data:

**Socket Tracing Features:**
- Tracks all socket operations (connect, bind, send, recv)
- Generates Wireshark display filters
- Generates Scapy BPF filters
- Optional file output for trace data

**Output Format:**
```
[socket_trace] 192.168.1.10:54321 --> 93.184.216.34:443
```

Display filter accumulated in `traced_Socket_Set`, BPF filter in `traced_scapy_socket_Set`.

Sources: [friTap/ssl_logger.py:115-117](), [friTap/ssl_logger.py:478-495](), [friTap/friTap.py:257-258]()

### Capture Mode Comparison

```mermaid
graph TB
    subgraph "Standard Mode"
        StandardPCAP["PCAP Writer<br/>Decrypted payloads only"]
        StandardData["SSL_read/SSL_write data"]
        StandardOutput["pcap_name file"]
    end
    
    subgraph "Full Capture Mode"
        FullFlag["--full_capture flag"]
        KeyLog["Key extraction<br/>-k required"]
        TCPDump["tcpdump integration<br/>Android binaries"]
        BPFFilter["BPF filter generation<br/>traced_scapy_socket_Set"]
        CompleteCapture["Complete network capture"]
    end
    
    subgraph "Live Mode"
        LiveFlag["-l flag"]
        TempFIFO["temp_fifo()<br/>ssl_logger.py:371-378"]
        NamedPipe["/tmp/tmp.../fritap_sharkfin"]
        Wireshark["wireshark -k -i pipe"]
        RealTime["Real-time analysis"]
    end
    
    subgraph "Socket Trace"
        SocketFlag["-sot flag"]
        SocketTracking["Socket operation hooks"]
        DisplayFilter["Display filter generation"]
        TraceFile["Optional trace file"]
    end
    
    StandardData --> StandardPCAP
    StandardPCAP --> StandardOutput
    
    FullFlag --> KeyLog
    FullFlag --> TCPDump
    KeyLog --> BPFFilter
    TCPDump --> CompleteCapture
    
    LiveFlag --> TempFIFO
    TempFIFO --> NamedPipe
    NamedPipe --> Wireshark
    Wireshark --> RealTime
    
    SocketFlag --> SocketTracking
    SocketTracking --> DisplayFilter
    SocketTracking --> TraceFile
    
    style TCPDump fill:#f9f9f9,stroke:#333,stroke-width:2px
    style NamedPipe fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [friTap/ssl_logger.py:206-214](), [friTap/ssl_logger.py:371-378](), [friTap/ssl_logger.py:478-495]()

---

## Android-Specific Advanced Features

### Anti-Root Detection Bypass

The `--anti_root` flag activates hooks to bypass common root detection mechanisms in Android applications.

**Implementation:**
- Enabled via message passing to agent: `{'type':'antiroot', 'payload': True}`
- Agent implements Java-layer and native-layer root detection bypasses
- Common bypasses: SafetyNet, RootBeer, custom checks

Sources: [friTap/friTap.py:245-246](), [friTap/ssl_logger.py:422-424]()

### TCPDump Integration

Full capture on Android requires platform-specific tcpdump binaries:

**Supported Architectures:**
- arm64-v8a
- armeabi-v7a
- x86
- x86_64

**Deployment Process:**
1. Detect device architecture
2. Push appropriate tcpdump binary via ADB
3. Configure capture filters based on traced sockets
4. Coordinate capture with friTap session

Sources: [README.md:135-143]()

---

## Fallback and Resilience Features

### Default File Descriptor Mode

The `--enable_default_fd` flag provides fallback socket information when FD-based resolution fails:

**Default Socket Information:**
- Source: `127.0.0.1:1234`
- Destination: `127.0.0.1:2345`

**Use Cases:**
- Applications with complex socket handling
- Custom networking libraries
- Scenarios where `getpeername`/`getsockname` fail

Sources: [README.md:119-125](), [friTap/friTap.py:246-247](), [friTap/ssl_logger.py:407-408]()

### Library Detection Mode

The `--list-libraries` flag performs library inspection without starting logging:

**Functionality:**
1. Creates minimal `SSL_Logger` instance
2. Enumerates loaded modules
3. Identifies SSL/TLS libraries
4. Reports findings and exits

**Output:** Library names, base addresses, detected SSL libraries

Sources: [friTap/friTap.py:282-284](), [friTap/friTap.py:329-354]()

---

## JSON Session Recording

The `-j` flag enables comprehensive session recording in JSON format for analysis automation:

### Session Data Structure

```python
self.session_data = {
    "friTap_version": __version__,
    "session_info": {
        "start_time": ISO8601_timestamp,
        "target_app": app_name,
        "mobile": boolean,
        "spawn": boolean,
        # ... configuration flags
    },
    "ssl_sessions": [],
    "connections": [],
    "key_extractions": [],
    "errors": [],
    "statistics": {
        "total_sessions": 0,
        "total_connections": 0,
        "total_bytes_captured": 0,
        "libraries_detected": []
    }
}
```

**Connection Entry:**
```python
{
    "timestamp": ISO8601,
    "function": "SSL_read",
    "ssl_session_id": session_id,
    "src_addr": "192.168.1.10",
    "src_port": 54321,
    "dst_addr": "93.184.216.34",
    "dst_port": 443,
    "ss_family": 2,
    "data_length": 1024
}
```

Sources: [friTap/ssl_logger.py:119-141](), [friTap/ssl_logger.py:503-518]()

---

## LSASS Hooking (Windows)

On Windows systems, friTap automatically hooks the Local Security Authority Subsystem Service (LSASS) process due to Schannel's key isolation architecture.

### LSASS Hook Architecture

```mermaid
graph TB
    subgraph "Windows Detection"
        IsWindows["are_we_running_on_windows()"]
        IsMobile{mobile flag?}
        NoLSASS{--no-lsass<br/>flag?}
    end
    
    subgraph "LSASS Hook Manager"
        Manager["LsassHookManager<br/>friTap.py:31-157"]
        StartHook["start_lsass_hook()<br/>Background thread"]
        WorkerThread["lsass_hook_worker()<br/>Thread function"]
        CreateLogger["SSL_Logger instance<br/>PID of LSASS"]
    end
    
    subgraph "Main friTap Session"
        MainLogger["Main SSL_Logger<br/>Target application"]
        TargetHooks["Target app hooks"]
    end
    
    subgraph "Cleanup"
        AtExit["atexit.register()<br/>cleanup_lsass_hook"]
        StopHook["stop_lsass_hook()<br/>Detach & cleanup"]
    end
    
    IsWindows --> IsMobile
    IsMobile -->|False| NoLSASS
    NoLSASS -->|False| Manager
    NoLSASS -->|True| MainLogger
    
    Manager --> StartHook
    StartHook --> WorkerThread
    WorkerThread --> CreateLogger
    
    CreateLogger -.Parallel.-> MainLogger
    MainLogger --> TargetHooks
    
    MainLogger --> AtExit
    AtExit --> StopHook
    
    style Manager fill:#f9f9f9,stroke:#333,stroke-width:2px
    style WorkerThread fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Key Implementation Details:**

1. **Automatic Detection:** Checks if running on Windows and not mobile
2. **Background Thread:** LSASS hook runs in daemon thread to avoid blocking main session
3. **Separate Logger:** Creates distinct `SSL_Logger` instance with PID of LSASS
4. **Cleanup Handler:** Registered with `atexit` to ensure proper detachment

**Disabling LSASS Hook:**
```bash
fritap --no-lsass -p capture.pcap target.exe
```

Sources: [friTap/friTap.py:31-188](), [friTap/friTap.py:313-327]()

---

## Timeout and Process Management

### Session Timeout

The `-t` flag sets automatic session termination after specified duration:

```bash
# Capture for 60 seconds then auto-resume
fritap -t 60 -p capture.pcap target_app
```

**Implementation:**
- Timeout stored in `SSL_Logger.timeout` attribute
- Process automatically resumed after timeout
- Useful for automated testing workflows

Sources: [friTap/friTap.py:286-287](), [friTap/ssl_logger.py:100-101]()

---

## Experimental Features

The `--experimental` flag activates all experimental features currently under development.

**Activation:**
- Message sent to agent: `{'type':'experimental', 'payload': True}`
- Agent enables experimental code paths
- May be unstable or incomplete

**Note:** See documentation for specific experimental feature details as they evolve.

Sources: [friTap/friTap.py:278-279](), [friTap/ssl_logger.py:404-405]()

---

## Summary of Advanced Feature Flags

| Flag | Purpose | Typical Use Case |
|------|---------|------------------|
| `--patterns <file.json>` | Pattern-based hooking | Flutter, Cronet, stripped binaries |
| `--offsets <file.json>` | Manual address resolution | Symbol-less libraries |
| `--enable_spawn_gating` | Instrument spawned processes | Chrome, multi-process apps |
| `--spawn_gating_all` | Instrument ALL spawns | Debugging, system-wide analysis |
| `--enable_child_gating` | Instrument child processes | fork/clone scenarios |
| `-c <script.js>` | Custom Frida script | Custom instrumentation |
| `--full_capture` | Complete packet capture | Libraries with key-only support |
| `-l` | Live Wireshark analysis | Real-time investigation |
| `-sot [file]` | Socket tracing | Network behavior analysis |
| `--anti_root` | Bypass root detection | Android security research |
| `--enable_default_fd` | Fallback socket info | Complex networking stacks |
| `-j <file.json>` | JSON session recording | Automation, analysis |
| `--no-lsass` | Disable LSASS hooking | Windows, LSASS conflicts |
| `-t <seconds>` | Session timeout | Automated workflows |
| `--list-libraries` | Library enumeration only | Debugging hook failures |
| `--experimental` | Enable experimental features | Bleeding-edge functionality |

Sources: [friTap/friTap.py:235-287]()

---

# Page: Pattern-Based Hooking

# Pattern-Based Hooking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [USAGE.md](USAGE.md)
- [agent/android/android_agent.ts](agent/android/android_agent.ts)
- [agent/android/conscrypt.ts](agent/android/conscrypt.ts)
- [agent/android/cronet_android.ts](agent/android/cronet_android.ts)
- [agent/android/pattern_android.ts](agent/android/pattern_android.ts)
- [agent/android/rustls_android.ts](agent/android/rustls_android.ts)
- [agent/linux/rustls_linux.ts](agent/linux/rustls_linux.ts)
- [agent/shared/pattern_based_hooking.ts](agent/shared/pattern_based_hooking.ts)
- [agent/ssl_lib/cronet.ts](agent/ssl_lib/cronet.ts)
- [agent/ssl_lib/rustls.ts](agent/ssl_lib/rustls.ts)
- [images/live_view.png](images/live_view.png)
- [offsets_example.json](offsets_example.json)
- [pattern.json](pattern.json)

</details>



## Purpose and Scope

This page documents friTap's pattern-based hooking system, which enables function interception in libraries that lack symbolic information or are statically linked into other modules. Pattern-based hooking uses byte sequences to locate target functions in memory when traditional symbol-based approaches fail.

For information about the overall hooking strategies in friTap, see [Hooking Strategies](#3.4). For library-specific implementations using patterns, see [Cronet and Flutter](#5.4) and [Modern TLS Libraries](#5.3).

## When Pattern-Based Hooking Is Needed

Pattern-based hooking addresses scenarios where symbol-based hooking is insufficient:

| Scenario | Example Libraries | Why Symbols Fail |
|----------|------------------|------------------|
| Statically linked libraries | Cronet, Flutter | BoringSSL compiled directly into binary |
| Stripped binaries | Release builds | Export symbols removed |
| Obfuscated code | Proprietary implementations | Function names mangled or hidden |
| Version-specific builds | libsignal_jni, stable_cronet | Different symbol conventions |

The system falls back to pattern-based hooking automatically when `Module.getExportByName()` fails to locate required functions.

**Sources:** [agent/android/cronet_android.ts:1-276](), [USAGE.md:119-152]()

## PatternBasedHooking Class Architecture

The `PatternBasedHooking` class provides the core pattern scanning and hooking functionality:

```mermaid
graph TB
    subgraph "PatternBasedHooking Class"
        Constructor["constructor(module: Module)"]
        HookByPattern["hookModuleByPattern()<br/>onEnter hooking"]
        HookByPatternReturn["hookModuleByPatternOnReturn()<br/>onLeave hooking"]
        LoadPatterns["loadPatternsFromJSON()"]
        GetPattern["get_action_specific_pattern()"]
        MemoryScan["Memory.scan()"]
    end
    
    subgraph "Public API Methods"
        HookDumpKeys["hook_DumpKeys()"]
        HookKeylogCB["hook_tls_keylog_callback()"]
        HookReadWrite["hook_ssl_read_and_write()"]
    end
    
    subgraph "Memory Scanning Strategies"
        ScanFull["hookByPattern()<br/>Full module scan"]
        ScanReadable["hookByPatternOnlyReadableParts()<br/>Permission-aware scan"]
        ScanModuleLocal["scanModuleLocal()<br/>module.enumerateRanges()"]
        ScanProcessWide["scanProcessWide()<br/>Process.enumerateRanges()"]
    end
    
    Constructor --> HookByPattern
    Constructor --> HookByPatternReturn
    
    HookDumpKeys --> LoadPatterns
    HookKeylogCB --> LoadPatterns
    HookReadWrite --> LoadPatterns
    
    LoadPatterns --> GetPattern
    GetPattern --> HookByPattern
    GetPattern --> HookByPatternReturn
    
    HookByPattern --> ScanFull
    ScanFull --> ScanReadable
    
    ScanReadable --> ScanModuleLocal
    ScanModuleLocal --> ScanProcessWide
    
    ScanFull --> MemoryScan
    ScanReadable --> MemoryScan
    
    MemoryScan --> Interceptor["Interceptor.attach()"]
```

**Diagram: PatternBasedHooking Class Structure**

**Sources:** [agent/shared/pattern_based_hooking.ts:35-753]()

### Key Methods

| Method | Purpose | Hook Type |
|--------|---------|-----------|
| `hookModuleByPattern()` | Hooks function with primary/fallback patterns | `onEnter` |
| `hookModuleByPatternOnReturn()` | Hooks with access to return value | `onLeave` |
| `hook_DumpKeys()` | Hook key extraction functions | Configurable |
| `hook_tls_keylog_callback()` | Hook keylog callback installation | `onEnter` |
| `hook_ssl_read_and_write()` | Hook SSL I/O functions | `onEnter` |
| `hookByPatternOnlyReadableParts()` | Scan with memory permissions | Both |

**Sources:** [agent/shared/pattern_based_hooking.ts:146-620](), [agent/shared/pattern_based_hooking.ts:678-710]()

## Hook Categories

friTap defines five hook categories, each targeting different SSL/TLS interception points:

```mermaid
graph LR
    subgraph "Hook Categories in ActionPatterns"
        DumpKeys["Dump-Keys"]
        InstallCB["Install-Key-Log-Callback"]
        KeylogFunc["KeyLogCallback-Function"]
        SSLRead["SSL_Read"]
        SSLWrite["SSL_Write"]
    end
    
    subgraph "Target Functions"
        ssl_log_secret["ssl_log_secret()<br/>BoringSSL"]
        derive_logged_secret["derive_logged_secret()<br/>Rustls TLS 1.3"]
        from_key_exchange["from_key_exchange()<br/>Rustls TLS 1.2"]
    end
    
    subgraph "Callback Installation"
        SSL_CTX_set_keylog["SSL_CTX_set_keylog_callback()"]
        SSL_CTX_new["SSL_CTX_new()"]
    end
    
    subgraph "Callback Functions"
        keylog_callback["Keylog callback function"]
    end
    
    subgraph "I/O Functions"
        ssl_read_internal["SSL_read() internal"]
        ssl_write_internal["SSL_write() internal"]
    end
    
    DumpKeys --> ssl_log_secret
    DumpKeys --> derive_logged_secret
    DumpKeys --> from_key_exchange
    
    InstallCB --> SSL_CTX_set_keylog
    InstallCB --> SSL_CTX_new
    
    KeylogFunc --> keylog_callback
    
    SSLRead --> ssl_read_internal
    SSLWrite --> ssl_write_internal
```

**Diagram: Hook Categories and Target Functions**

### Category Descriptions

**1. Dump-Keys**

Hooks functions that expose TLS key material directly. friTap provides parsing logic to extract:
- Client random (32 bytes)
- Master secret or derived secrets
- Label/type identifier

Pattern matches the function prologue where key derivation occurs.

**Sources:** [USAGE.md:139-152](), [agent/android/cronet_android.ts:81-112]()

**2. Install-Key-Log-Callback**

Hooks the function responsible for registering a keylog callback (e.g., `SSL_CTX_set_keylog_callback`). Must be used with `KeyLogCallback-Function`.

**Sources:** [USAGE.md:154-166](), [agent/android/cronet_android.ts:145-199]()

**3. KeyLogCallback-Function**

Hooks the actual callback function invoked when keys are ready. No additional parsing needed - keys arrive in NSS Key Log format.

**Sources:** [USAGE.md:167-179]()

**4. SSL_Read / SSL_Write**

Hooks internal SSL read/write functions for plaintext traffic interception. Used alongside key extraction patterns.

**Sources:** [USAGE.md:180-205](), [agent/shared/pattern_based_hooking.ts:707-710]()

## Pattern File Format

Patterns are defined in JSON files with a hierarchical structure:

```mermaid
graph TB
    Root["Pattern JSON Root"]
    Modules["modules: {...}"]
    ModuleName["Module Name<br/>e.g., 'libcronet.so'"]
    Platform["Platform<br/>android/linux/ios/macos"]
    Arch["Architecture<br/>x64/x86/arm64/arm"]
    Categories["Action Categories"]
    
    DumpKeys["Dump-Keys"]
    InstallCB["Install-Key-Log-Callback"]
    KeylogFunc["KeyLogCallback-Function"]
    SSLRead["SSL_Read"]
    SSLWrite["SSL_Write"]
    
    Patterns["primary: string<br/>fallback: string<br/>second_fallback?: string"]
    
    Root --> Modules
    Modules --> ModuleName
    ModuleName --> Platform
    Platform --> Arch
    Arch --> Categories
    
    Categories --> DumpKeys
    Categories --> InstallCB
    Categories --> KeylogFunc
    Categories --> SSLRead
    Categories --> SSLWrite
    
    DumpKeys --> Patterns
    InstallCB --> Patterns
    KeylogFunc --> Patterns
    SSLRead --> Patterns
    SSLWrite --> Patterns
```

**Diagram: Pattern File JSON Structure**

### Example Pattern Definition

```json
{
  "modules": {
    "libcronet.so": {
      "android": {
        "arm64": {
          "Dump-Keys": {
            "primary": "3F 23 03 D5 FF ?3 01 D1 FD 7B 0? A9 F6 57 0? A9",
            "fallback": "3F 23 03 D5 FF ?3 02 D1 FD 7B 0? A9 F? ?? 0? ?9"
          }
        }
      }
    }
  }
}
```

### Pattern Syntax

| Element | Meaning | Example |
|---------|---------|---------|
| `AA BB CC` | Exact byte match | `FF 83 02 D1` |
| `?` | Wildcard nibble | `F? 57` matches `F0 57` through `FF 57` |
| `??` | Wildcard byte | `48 ?? 44` matches any byte in middle |

**Sources:** [pattern.json:1-114](), [USAGE.md:119-206]()

### Loading Patterns at Runtime

Patterns are loaded via the `isPatternReplaced()` check and `patterns` global variable:

```mermaid
graph LR
    UserProvides["User provides<br/>pattern.json via CLI"]
    PythonHost["Python host embeds<br/>JSON into agent"]
    AgentLoads["Agent: isPatternReplaced()"]
    Decision{Has patterns?}
    UseJSON["Use JSON patterns"]
    UseDefault["Use hardcoded patterns"]
    
    UserProvides --> PythonHost
    PythonHost --> AgentLoads
    AgentLoads --> Decision
    Decision -->|Yes| UseJSON
    Decision -->|No| UseDefault
```

**Diagram: Pattern Loading Flow**

**Sources:** [agent/ssl_log.ts:5](), [agent/android/android_agent.ts:164-166](), [agent/android/cronet_android.ts:93-108]()

## Memory Scanning Strategy

The `PatternBasedHooking` class employs a multi-phase scanning strategy to handle memory permission restrictions:

```mermaid
graph TB
    Start["Start: Memory.scan()"]
    FullScan["Phase 1:<br/>Full Module Scan"]
    Error{onError?}
    PermScan["Phase 2:<br/>Permission-Aware Scan"]
    
    ModuleLocal["Phase 2a:<br/>Module-Local Ranges<br/>module.enumerateRanges()"]
    ProtLoop["For each protection:<br/>r-x, r--, rw-, rwx"]
    
    ProcessWide["Phase 2b:<br/>Process-Wide Ranges<br/>Process.enumerateRanges()"]
    Filter["Filter to module window"]
    
    Success["Pattern found:<br/>Interceptor.attach()"]
    Failure["All patterns failed"]
    
    Start --> FullScan
    FullScan --> Error
    Error -->|Yes| PermScan
    Error -->|No| Success
    
    PermScan --> ModuleLocal
    ModuleLocal --> ProtLoop
    ProtLoop --> ProcessWide
    
    ProcessWide --> Filter
    Filter --> Success
    Filter --> Failure
```

**Diagram: Multi-Phase Memory Scanning Strategy**

### Scanning Phases

**Phase 1: Full Module Scan**

Attempts to scan the entire module address range:
- Fast when successful
- Fails on memory permission issues
- Triggers Phase 2 on error

**Sources:** [agent/shared/pattern_based_hooking.ts:263-336]()

**Phase 2a: Module-Local Protection-Based Scan**

Enumerates memory ranges by protection flags:
```
Protection sets: ["r-x", "r--", "rw-", "rwx"]
```
Scans each protection type sequentially until pattern found.

**Sources:** [agent/shared/pattern_based_hooking.ts:436-444]()

**Phase 2b: Process-Wide Filtered Scan**

Falls back to scanning all process memory:
- Enumerates all ranges with `Process.enumerateRanges()`
- Filters to ranges overlapping module boundaries
- Prevents duplicate scans via `rescannedRanges` Set

**Sources:** [agent/shared/pattern_based_hooking.ts:447-468]()

### onEnter vs onReturn Hooking

| Hook Type | When to Use | maxArgs Parameter |
|-----------|-------------|-------------------|
| `onEnter` | Function arguments contain keys | N/A |
| `onReturn` | Return value contains keys | Required (default: 8) |

**onReturn hooking** requires storing arguments in `onEnter` for access in `onLeave`:

```typescript
onEnter: function(args) {
    const stored: NativePointer[] = [];
    for (let i = 0; i <= maxArgs; i++) {
        stored.push(args[i]);
    }
    (this as any).storedArgs = stored;
},
onLeave: function(retval) {
    const storedArgs = (this as any).storedArgs || [];
    userCallback(storedArgs, retval);
}
```

**Sources:** [agent/shared/pattern_based_hooking.ts:91-109](), [agent/shared/pattern_based_hooking.ts:146-177]()

## Integration with Library Implementations

Pattern-based hooking integrates into library-specific handlers:

```mermaid
graph TB
    subgraph "Library Handler"
        Constructor["Library Constructor"]
        ExecuteHooks["execute_hooks()"]
        PatternCheck{Has symbols?}
    end
    
    subgraph "Pattern-Based Path"
        CreatePBH["new PatternBasedHooking(module)"]
        SelectPattern{Pattern source?}
        JSONPattern["Load from patterns JSON"]
        DefaultPattern["Use hardcoded default_pattern"]
        HookByPattern["hookModuleByPattern()"]
    end
    
    subgraph "Symbol-Based Fallback"
        SymbolSearch["Process.getModuleByName().enumerateSymbols()"]
        FilterSymbols["filter(name.includes('ssl_log'))"]
        AttachSymbol["Interceptor.attach(symbol.address)"]
    end
    
    Constructor --> ExecuteHooks
    ExecuteHooks --> PatternCheck
    PatternCheck -->|No symbols| CreatePBH
    PatternCheck -->|Has symbols| SymbolBased
    
    CreatePBH --> SelectPattern
    SelectPattern -->|isPatternReplaced()| JSONPattern
    SelectPattern -->|Default| DefaultPattern
    
    JSONPattern --> HookByPattern
    DefaultPattern --> HookByPattern
    
    HookByPattern --> SymbolSearch
    SymbolSearch --> FilterSymbols
    FilterSymbols --> AttachSymbol
    
    SymbolBased["Symbol-based hooking"]
```

**Diagram: Pattern-Based Hooking Integration Flow**

**Sources:** [agent/android/cronet_android.ts:201-220](), [agent/android/rustls_android.ts:85-102]()

### Cronet Implementation

Cronet uses pattern-based hooking for statically-linked BoringSSL:

**Default Patterns:**
- Separate patterns for `stable_cronet` and `libsignal_jni`
- Architecture-specific patterns (x64, x86, arm64, arm)
- Primary and fallback patterns for each architecture

**Module Exclusions:**
```typescript
EXCLUDED_MODULE_SUFFIXES = ["_libpki.so", "_libcrypto.so", ...]
EXCLUDED_MODULE_PRAEFIXES = ["libmainlinecronet."]
```

**Hook Flow:**
1. Try callback-based hooking if symbols available
2. Fall back to pattern-based `ssl_log_secret()` hooking
3. If patterns fail, try symbol-based as last resort

**Sources:** [agent/android/cronet_android.ts:9-10](), [agent/android/cronet_android.ts:22-63](), [agent/android/cronet_android.ts:81-143](), [agent/android/cronet_android.ts:225-276]()

### RusTLS Implementation

RusTLS requires different patterns for TLS 1.2 vs TLS 1.3:

**TLS 1.3 Patterns:**
- Target: `derive_logged_secret()` or `hkdf_expand_label()`
- Uses `onReturn` hooking with conditional logic
- Separate patterns for `librustls.so` vs `librustls_ex.so`

**TLS 1.2 Patterns:**
- Target: `from_key_exchange()`
- Also uses `onReturn` hooking
- Different argument parsing logic

**Pattern Selection:**
```typescript
if (isPatternReplaced()) {
    hooker.hook_DumpKeys(moduleName, jsonModuleName, patterns, callback, true, maxArgs);
} else {
    hooker.hookModuleByPatternOnReturn(get_CPU_specific_pattern(default_pattern), callback, maxArgs);
}
```

**Sources:** [agent/android/rustls_android.ts:85-240](), [agent/linux/rustls_linux.ts:30-139]()

## Architecture-Specific Pattern Selection

The `get_CPU_specific_pattern()` helper maps Process.arch to pattern sets:

| Process.arch | Mapped To | Common Use |
|--------------|-----------|------------|
| `x64` | `x64` | Desktop Linux/Windows |
| `ia32` | `x86` | 32-bit x86 systems |
| `arm64` | `arm64` | Modern mobile devices |
| `arm` | `arm` | Legacy 32-bit ARM |

**Sources:** [agent/shared/pattern_based_hooking.ts:18-33]()

## BoringSecretHunter Integration

BoringSecretHunter is an external tool for automated pattern generation:

```mermaid
graph LR
    TargetLib["Target Library<br/>e.g., libcronet.so"]
    BSH["BoringSecretHunter<br/>Analysis Tool"]
    PatternsJSON["patterns.json<br/>Generated patterns"]
    FriTap["friTap<br/>--patterns patterns.json"]
    
    TargetLib --> BSH
    BSH --> PatternsJSON
    PatternsJSON --> FriTap
```

**Diagram: BoringSecretHunter Workflow**

The tool analyzes library binaries to extract byte patterns for:
- `ssl_log_secret()` function signatures
- `SSL_CTX_set_keylog_callback()` invocations
- SSL read/write function prologues

**Sources:** [USAGE.md:152]()

## Practical Usage Examples

### Using JSON Patterns

```bash
fritap -m --patterns patterns.json -k keys.log com.example.app
```

The patterns JSON is embedded into the Frida agent at runtime. The agent checks `isPatternReplaced()` to determine pattern source.

**Sources:** [USAGE.md:119-206]()

### Hardcoded Patterns in Code

Library-specific implementations include fallback patterns:

```typescript
this.default_pattern = {
    "arm64": {
        primary: "3F 23 03 D5 FF ?3 01 D1 FD 7B 0? A9 F6 57 0? A9 F4 4F 0? A9",
        fallback: "3F 23 03 D5 FF ?3 02 D1 FD 7B 0? A9 F? ?? 0? ?9 F6 57 0? A9"
    }
};
```

**Sources:** [agent/android/cronet_android.ts:43-63]()

### Debugging Pattern Matching

Enable debug output to see pattern matching details:

```bash
fritap -m -v -do --patterns patterns.json com.example.app
```

Output includes:
- `Pattern found at (primary_pattern) address: 0x...`
- `Ghidra offset (Base 0x0): 0x...`
- Module and protection information

**Sources:** [agent/shared/pattern_based_hooking.ts:86-87](), [agent/shared/pattern_based_hooking.ts:408-409](), [agent/shared/pattern_based_hooking.ts:541-547]()

## Error Handling and Fallbacks

The pattern-based hooking system implements multiple fallback layers:

```mermaid
graph TD
    Attempt1["Attempt 1:<br/>Primary pattern<br/>Full module scan"]
    Attempt2["Attempt 2:<br/>Primary pattern<br/>Permission-aware scan"]
    Attempt3["Attempt 3:<br/>Fallback pattern<br/>Permission-aware scan"]
    Attempt4["Attempt 4:<br/>Second fallback pattern<br/>Permission-aware scan"]
    Attempt5["Attempt 5:<br/>Symbol-based hooking"]
    
    Success["Success:<br/>Hook installed"]
    Failure["Failure:<br/>no_hooking_success = true"]
    
    Attempt1 --> Success
    Attempt1 --> Attempt2
    Attempt2 --> Success
    Attempt2 --> Attempt3
    Attempt3 --> Success
    Attempt3 --> Attempt4
    Attempt4 --> Success
    Attempt4 --> Attempt5
    Attempt5 --> Success
    Attempt5 --> Failure
```

**Diagram: Pattern Matching Fallback Chain**

The `no_hooking_success` flag tracks whether any pattern successfully hooked:

```typescript
public no_hooking_success: boolean = true;
```

Libraries check this flag and attempt symbol-based hooking as a final fallback.

**Sources:** [agent/shared/pattern_based_hooking.ts:37-51](), [agent/android/cronet_android.ts:115-143]()

## Performance Considerations

| Factor | Impact | Mitigation |
|--------|--------|------------|
| Memory scanning | CPU-intensive | Early exit on first match |
| Multiple patterns | Increased scan time | Try primary first, then fallback |
| Large modules | Longer scan duration | Use permission-aware scanning |
| Duplicate scans | Wasted resources | `rescannedRanges` Set tracking |

The `rescannedRanges` Set prevents scanning the same memory range multiple times:

```typescript
private rescannedRanges: Set<string> = new Set();
const rangeKey = `${range.base}-${range.size}`;
if (this.rescannedRanges.has(rangeKey)) continue;
this.rescannedRanges.add(rangeKey);
```

**Sources:** [agent/shared/pattern_based_hooking.ts:40](), [agent/shared/pattern_based_hooking.ts:392-399]()

---

# Page: Multi-Process Support

# Multi-Process Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/advanced/patterns.md](docs/advanced/patterns.md)
- [docs/api/cli.md](docs/api/cli.md)
- [docs/api/python.md](docs/api/python.md)
- [docs/getting-started/concepts.md](docs/getting-started/concepts.md)
- [docs/troubleshooting/common-issues.md](docs/troubleshooting/common-issues.md)
- [friTap/_ssl_log.js](friTap/_ssl_log.js)
- [friTap/about.py](friTap/about.py)
- [friTap/friTap.py](friTap/friTap.py)
- [friTap/ssl_logger.py](friTap/ssl_logger.py)
- [package.json](package.json)

</details>



This document describes friTap's multi-process handling capabilities, which enable comprehensive analysis of applications that spawn child processes or fork subprocesses. This is essential for modern applications like Chrome (with renderer processes), Android apps (with services), and complex desktop applications that use process isolation.

For information about platform-specific process spawning behavior, see [Platform Support](#4). For basic process attachment and spawning concepts, see [Core Concepts](#2.3).

---

## Purpose and Scope

Modern applications frequently use multi-process architectures for security isolation, performance, or modularity. Without multi-process support, friTap would only analyze the parent process, missing critical SSL/TLS traffic from:

- **Browser renderer processes** (Chrome, Edge, Electron apps)
- **Android app services** (background services, content providers)
- **Forked child processes** (traditional Unix fork/exec patterns)
- **Spawned helper processes** (plugin hosts, sandboxed workers)

friTap provides three distinct mechanisms to intercept and analyze these child processes:

| Mechanism | Flag | Target Processes |
|-----------|------|-----------------|
| **Spawn Gating** | `--enable_spawn_gating` | New processes matching target application name |
| **Spawn Gating All** | `--spawn_gating_all` | ALL newly spawned processes (system-wide) |
| **Child Gating** | `--enable_child_gating` | Processes created via fork/clone by target |

Sources: [README.md:127-133](), [friTap/friTap.py:264-269](), [friTap/ssl_logger.py:48-88]()

---

## System Architecture

### Multi-Process Interception Flow

```mermaid
graph TB
    subgraph "Target Application"
        ParentProc["Parent Process<br/>(Original Target)"]
        SpawnCall["spawn()<br/>posix_spawn()"]
        ForkCall["fork()<br/>clone()"]
    end
    
    subgraph "Frida Core"
        SpawnGating["Frida Spawn Gating<br/>device.enable_spawn_gating()"]
        ChildGating["Frida Child Gating<br/>device.enable_child_gating()"]
    end
    
    subgraph "friTap Logic"
        NameFilter["Name Matching Filter<br/>target_app comparison"]
        AllFilter["No Filter<br/>(spawn_gating_all)"]
        InstrumentChild["instrument(child)<br/>Inject agent + hooks"]
    end
    
    subgraph "Child Processes"
        MatchedChild["Matched Child<br/>(e.g. chrome renderer)"]
        AnyChild["Any Child<br/>(all system processes)"]
        ForkedChild["Forked Child<br/>(same binary)"]
    end
    
    ParentProc -->|"spawns"| SpawnCall
    ParentProc -->|"forks"| ForkCall
    
    SpawnCall --> SpawnGating
    ForkCall --> ChildGating
    
    SpawnGating -->|"enable_spawn_gating"| NameFilter
    SpawnGating -->|"spawn_gating_all"| AllFilter
    ChildGating --> InstrumentChild
    
    NameFilter -->|"name matches"| MatchedChild
    AllFilter -->|"no filtering"| AnyChild
    InstrumentChild --> ForkedChild
    
    MatchedChild --> InstrumentChild
    AnyChild --> InstrumentChild
    
    style SpawnGating fill:#f9f9f9
    style ChildGating fill:#f9f9f9
    style InstrumentChild fill:#e6f3ff
```

**Process Interception Mechanisms:**

1. **Spawn Gating**: Intercepts `posix_spawn()`, `CreateProcess()`, and similar system calls
2. **Child Gating**: Intercepts `fork()`, `clone()`, and related process creation
3. **Name Filtering**: Compares spawned process name/path with target application
4. **Agent Injection**: Automatically injects friTap agent into intercepted processes

Sources: [friTap/ssl_logger.py:582-595](), [README.md:127-133]()

---

## Spawn Gating

### Overview

Spawn gating (`--enable_spawn_gating`) intercepts newly spawned processes and attaches to those **matching the target application name**. This is the primary mechanism for analyzing multi-process applications.

### Configuration

```bash
# Enable spawn gating for Chrome analysis
fritap --enable_spawn_gating -k chrome_keys.log google-chrome

# Mobile app with spawn gating
fritap -m --enable_spawn_gating -k keys.log com.example.app

# Combined with other options
fritap --enable_spawn_gating --pcap traffic.pcap -v firefox
```

### Python API

```python
from friTap import SSL_Logger

logger = SSL_Logger(
    app="google-chrome",
    keylog="chrome_keys.log",
    enable_spawn_gating=True,  # Enable spawn gating
    spawn_gating_all=False,     # Only match target name
    verbose=True
)

logger.install_signal_handler()
logger.start_fritap_session()
```

Sources: [friTap/friTap.py:264-265](), [friTap/ssl_logger.py:86](), [docs/api/cli.md:181-189]()

### Implementation Details

#### Name Matching Logic

```mermaid
graph TD
    NewProcess["New Process Spawned<br/>posix_spawn() / CreateProcess()"]
    SpawnEvent["Frida spawn Event<br/>on_spawned(spawn)"]
    GetIdentifier["Get spawn.identifier<br/>(process name/path)"]
    CompareTarget{"identifier matches<br/>target_app?"}
    Resume["device.resume(spawn.pid)<br/>(ignore process)"]
    Instrument["instrument(process)<br/>Inject agent"]
    AttachHooks["Install SSL/TLS Hooks<br/>Log traffic"]
    
    NewProcess --> SpawnEvent
    SpawnEvent --> GetIdentifier
    GetIdentifier --> CompareTarget
    CompareTarget -->|"No match"| Resume
    CompareTarget -->|"Match found"| Instrument
    Instrument --> AttachHooks
    
    style CompareTarget fill:#fff4e6
    style Instrument fill:#e6f3ff
```

The name matching compares the spawned process identifier against the target application name. For example:

- Target: `"google-chrome"` → Matches: `"/usr/bin/google-chrome"`, `"google-chrome --renderer"`
- Target: `"com.example.app"` → Matches: `"com.example.app"`, `"com.example.app:service"`

Sources: [friTap/ssl_logger.py:582-595]()

---

## Spawn Gating All

### Overview

Spawn gating all (`--spawn_gating_all`) intercepts **ALL newly spawned processes** on the system/device without filtering by name. This is an aggressive mode useful for system-wide analysis or when the exact process names are unknown.

### Configuration

```bash
# System-wide process interception (use with caution)
fritap --spawn_gating_all -k all_keys.log target_app

# Mobile device-wide interception
fritap -m --spawn_gating_all -k device_keys.log com.example.app
```

### Python API

```python
from friTap import SSL_Logger

logger = SSL_Logger(
    app="target_app",
    keylog="system_keys.log",
    spawn_gating_all=True,  # Intercept ALL spawned processes
    verbose=True
)

logger.install_signal_handler()
logger.start_fritap_session()
```

Sources: [friTap/friTap.py:266-267](), [friTap/ssl_logger.py:87](), [docs/api/cli.md:192-204]()

### Performance and Stability Impact

```mermaid
graph LR
    SpawnGatingAll["--spawn_gating_all"]
    HighOverhead["High CPU/Memory<br/>Overhead"]
    ManyProcesses["Instrument ALL<br/>Processes"]
    SystemImpact["System Instability<br/>Risk"]
    UseCases["Valid Use Cases:<br/>- System analysis<br/>- Unknown process names<br/>- Comprehensive audits"]
    
    SpawnGatingAll --> HighOverhead
    SpawnGatingAll --> ManyProcesses
    ManyProcesses --> SystemImpact
    SpawnGatingAll --> UseCases
    
    style SystemImpact fill:#ffe6e6
    style UseCases fill:#e6ffe6
```

⚠️ **Warning**: `--spawn_gating_all` hooks every new process, including system processes. This can cause:

- Significant performance degradation
- Excessive log file sizes
- System instability
- Frida agent crashes

**Use only when:**
- Exact process names are unknown
- Performing comprehensive system audits
- Debugging process hierarchy issues

Sources: [docs/api/cli.md:192-204](), [docs/advanced/patterns.md:230-233]()

---

## Child Gating

### Overview

Child gating (`--enable_child_gating`) intercepts processes created via **fork/clone** system calls by the target application. This captures traditional Unix-style process forking patterns.

### Configuration

```bash
# Enable child gating for forked processes
fritap --enable_child_gating -k keys.log parent_app

# Combined with spawn gating for comprehensive coverage
fritap --enable_spawn_gating --enable_child_gating -k keys.log target_app

# Mobile with child gating
fritap -m --enable_child_gating -k keys.log com.example.app
```

### Python API

```python
from friTap import SSL_Logger

logger = SSL_Logger(
    app="parent_app",
    keylog="parent_keys.log",
    enable_child_gating=True,  # Intercept forked children
    verbose=True
)

logger.install_signal_handler()
logger.start_fritap_session()
```

Sources: [friTap/friTap.py:268-269](), [friTap/ssl_logger.py:88](), [docs/api/cli.md:206-217]()

### Fork vs Spawn Comparison

```mermaid
graph TB
    subgraph "Spawn (New Process)"
        SpawnSyscall["posix_spawn()<br/>CreateProcess()"]
        NewBinary["Load New Binary<br/>(e.g. chrome → renderer)"]
        SpawnGatingCapture["Captured by<br/>--enable_spawn_gating"]
    end
    
    subgraph "Fork (Cloned Process)"
        ForkSyscall["fork()<br/>clone()"]
        SameBinary["Copy Parent Binary<br/>(same executable)"]
        ChildGatingCapture["Captured by<br/>--enable_child_gating"]
    end
    
    SpawnSyscall --> NewBinary
    NewBinary --> SpawnGatingCapture
    
    ForkSyscall --> SameBinary
    SameBinary --> ChildGatingCapture
    
    style SpawnGatingCapture fill:#e6f3ff
    style ChildGatingCapture fill:#ffe6f3
```

**Key Differences:**

| Aspect | Spawn Gating | Child Gating |
|--------|--------------|--------------|
| **System Call** | `posix_spawn()`, `CreateProcess()` | `fork()`, `clone()` |
| **Binary** | Usually different executable | Same executable as parent |
| **Use Case** | Multi-binary apps (Chrome, Electron) | Traditional Unix forking |
| **Overhead** | Moderate (filtered by name) | Lower (same binary) |

Sources: [docs/api/cli.md:206-217]()

### Child Process Handler

The `on_child_added()` callback is invoked when a child process is detected:

```python
def on_child_added(self, child):
    """Handler for child process attachment"""
    self.logger.info(f"Attached to child process with pid {child.pid}")
    self.instrument(self.device, self.spawn, self.process, self.target_app, child)
```

This method:
1. Logs child process attachment
2. Calls `instrument()` to inject friTap agent
3. Installs SSL/TLS hooks in child process

Sources: [friTap/ssl_logger.py:582-595]()

---

## Implementation Architecture

### Process Instrumentation Flow

```mermaid
sequenceDiagram
    participant App as "Target Application"
    participant Frida as "Frida Core"
    participant friTap as "friTap (Python)"
    participant Agent as "Frida Agent (JS)"
    
    App->>App: Spawn/Fork Child Process
    Frida->>friTap: on_spawned(spawn) or on_child_added(child)
    
    alt Spawn Gating Enabled
        friTap->>friTap: Check spawn.identifier matches target
        alt Name Matches or spawn_gating_all
            friTap->>Frida: device.attach(spawn.pid)
            friTap->>Agent: Inject agent script
            Agent->>Agent: Platform detection
            Agent->>Agent: SSL library detection
            Agent->>Agent: Install hooks
            friTap->>Frida: device.resume(spawn.pid)
            Frida->>App: Resume child process
        else Name Doesn't Match
            friTap->>Frida: device.resume(spawn.pid)
            Frida->>App: Resume without instrumentation
        end
    end
    
    alt Child Gating Enabled
        friTap->>Frida: device.attach(child.pid)
        friTap->>Agent: Inject agent script
        Agent->>Agent: Install hooks (same binary)
        Frida->>App: Resume child process
    end
```

Sources: [friTap/ssl_logger.py:582-595]()

### Key Code Components

#### SSL_Logger Initialization

The multi-process flags are passed to `SSL_Logger.__init__()`:

```python
def __init__(self, ..., enable_spawn_gating=False, spawn_gating_all=False, 
             enable_child_gating=False, ...):
    self.enable_spawn_gating = enable_spawn_gating
    self.spawn_gating_all = spawn_gating_all
    self.enable_child_gating = enable_child_gating
```

Sources: [friTap/ssl_logger.py:48-88]()

#### Child Process Handler

```python
def on_child_added(self, child):
    self.logger.info(f"Attached to child process with pid {child.pid}")
    self.instrument(self.device, self.spawn, self.process, self.target_app, child)
```

This handler:
- Is called automatically by Frida when `enable_child_gating()` detects a fork/clone
- Receives `child` object containing PID and process info
- Calls `instrument()` to inject agent and hooks

Sources: [friTap/ssl_logger.py:582-595]()

---

## Use Cases

### Chrome Browser Analysis

Chrome uses a multi-process architecture with separate renderer processes for security isolation.

#### Process Hierarchy

```mermaid
graph TB
    ChromeMain["google-chrome<br/>(Main Process)<br/>PID: 1234"]
    Renderer1["google-chrome --type=renderer<br/>(Tab 1)<br/>PID: 1235"]
    Renderer2["google-chrome --type=renderer<br/>(Tab 2)<br/>PID: 1236"]
    GPU["google-chrome --type=gpu-process<br/>PID: 1237"]
    Network["google-chrome --type=utility<br/>(Network Service)<br/>PID: 1238"]
    
    ChromeMain -->|"spawns"| Renderer1
    ChromeMain -->|"spawns"| Renderer2
    ChromeMain -->|"spawns"| GPU
    ChromeMain -->|"spawns"| Network
    
    style Renderer1 fill:#e6f3ff
    style Renderer2 fill:#e6f3ff
    style Network fill:#e6f3ff
```

**Analysis Command:**

```bash
# Capture all Chrome processes including renderers
fritap --enable_spawn_gating -k chrome_keys.log -p chrome_traffic.pcap google-chrome

# Each renderer process has its own SSL/TLS connections
# friTap will automatically instrument them
```

**Expected Output:**

```
[*] Attached to process: google-chrome (PID: 1234)
[*] Attached to child process with pid 1235
[*] Attached to child process with pid 1236
[*] Attached to child process with pid 1238
[*] SSL_read: 192.168.1.100:443 --> 10.0.0.1:54321
```

Sources: [README.md:127-133](), [docs/getting-started/concepts.md:247-256]()

### Android App with Services

Android apps frequently spawn background services and content providers.

#### Android Process Architecture

```mermaid
graph TB
    MainApp["com.example.app<br/>(Main Activity)<br/>PID: 5000"]
    Service1["com.example.app:service1<br/>(Background Service)<br/>PID: 5001"]
    Service2["com.example.app:service2<br/>(Sync Service)<br/>PID: 5002"]
    Provider["com.example.app:provider<br/>(Content Provider)<br/>PID: 5003"]
    
    MainApp -->|"spawns via zygote"| Service1
    MainApp -->|"spawns via zygote"| Service2
    MainApp -->|"spawns via zygote"| Provider
    
    style Service1 fill:#e6f3ff
    style Service2 fill:#e6f3ff
    style Provider fill:#e6f3ff
```

**Analysis Command:**

```bash
# Capture main app and all services
fritap -m --enable_spawn_gating -k app_keys.log com.example.app

# Services often handle API communication
# friTap will capture their SSL/TLS traffic
```

**Android Process Names:**

Android adds process suffixes for services:
- Main app: `com.example.app`
- Service: `com.example.app:service_name`
- Provider: `com.example.app:provider_name`

Spawn gating matches all processes starting with `com.example.app`, automatically capturing services.

Sources: [README.md:127-133](), [docs/platforms/android.md]()

### Electron Applications

Electron apps (VS Code, Slack, Discord) use Chromium's multi-process architecture.

```bash
# Electron app analysis
fritap --enable_spawn_gating -k electron_keys.log /path/to/electron-app

# Captures:
# - Main process (Node.js)
# - Renderer processes (Chromium)
# - GPU process
# - Utility processes
```

Sources: [docs/troubleshooting/common-issues.md:327-336]()

### Multi-Process Desktop Applications

Traditional applications using fork/exec patterns:

```bash
# Parent/child process analysis
fritap --enable_child_gating -k parent_keys.log parent_app

# Captures:
# - Parent process
# - Forked children (same binary)
```

Sources: [docs/api/cli.md:206-217]()

---

## Configuration Patterns

### Comprehensive Multi-Process Analysis

```bash
# Capture everything: spawns, forks, and all processes
fritap --enable_spawn_gating --enable_child_gating \
       -k comprehensive_keys.log -p comprehensive_traffic.pcap \
       -v target_app

# Output shows each process attachment:
# [*] Attached to process: target_app (PID: 1000)
# [*] Attached to child process with pid 1001
# [*] Attached to child process with pid 1002
```

### Mobile Comprehensive Analysis

```bash
# Android app with services, anti-root, and default FD
fritap -m --enable_spawn_gating --enable_default_fd \
       --anti_root -k mobile_keys.log -p mobile_traffic.pcap \
       -v com.example.app
```

### Conservative Spawn Gating

```bash
# Only target process and named matches (no all gating)
fritap --enable_spawn_gating -k keys.log target_app
```

### Aggressive System-Wide Analysis

```bash
# WARNING: High overhead - captures ALL system processes
fritap --spawn_gating_all -k system_keys.log target_app
```

Sources: [docs/api/cli.md:181-217](), [README.md:127-133]()

---

## Python API Usage

### Basic Multi-Process Analysis

```python
from friTap import SSL_Logger
import time

# Create logger with spawn gating
logger = SSL_Logger(
    app="google-chrome",
    keylog="chrome_keys.log",
    pcap_name="chrome_traffic.pcap",
    verbose=True,
    enable_spawn_gating=True,  # Capture renderer processes
    spawn_gating_all=False,     # Only match Chrome processes
    enable_child_gating=False   # Not needed for Chrome
)

logger.install_signal_handler()
logger.start_fritap_session()

# Monitor for 5 minutes
for i in range(300):
    if not logger.running:
        break
    time.sleep(1)

print("Analysis complete")
```

Sources: [docs/api/python.md:19-68](), [friTap/ssl_logger.py:48-88]()

### Mobile Multi-Process Analysis

```python
from friTap import SSL_Logger
import time

def analyze_android_app(package_name, duration=300):
    """Analyze Android app with all services"""
    
    logger = SSL_Logger(
        app=package_name,
        keylog=f"{package_name}_keys.log",
        pcap_name=f"{package_name}_traffic.pcap",
        verbose=True,
        mobile=True,
        spawn=True,
        enable_spawn_gating=True,  # Capture services
        anti_root=True,
        enable_default_fd=True
    )
    
    logger.install_signal_handler()
    logger.start_fritap_session()
    
    # Monitor for specified duration
    start_time = time.time()
    while logger.running and (time.time() - start_time) < duration:
        time.sleep(1)
    
    return {
        'app': package_name,
        'keylog': f"{package_name}_keys.log",
        'pcap': f"{package_name}_traffic.pcap",
        'duration': time.time() - start_time
    }

# Usage
result = analyze_android_app("com.instagram.android", duration=600)
print(f"Captured Instagram traffic: {result}")
```

Sources: [docs/api/python.md:105-146]()

### Custom Process Filtering

```python
from friTap import SSL_Logger
import time

class SelectiveMultiProcessAnalyzer:
    def __init__(self, target_app):
        self.target_app = target_app
        self.instrumented_pids = set()
        
    def analyze(self, duration=300):
        """Analyze with custom process tracking"""
        
        logger = SSL_Logger(
            app=self.target_app,
            keylog="selective_keys.log",
            verbose=True,
            enable_spawn_gating=True,
            spawn_gating_all=False
        )
        
        # Track instrumented processes
        # (This would require extending SSL_Logger to expose child PIDs)
        
        logger.install_signal_handler()
        logger.start_fritap_session()
        
        start_time = time.time()
        while logger.running and (time.time() - start_time) < duration:
            time.sleep(1)
        
        return len(self.instrumented_pids)

# Usage
analyzer = SelectiveMultiProcessAnalyzer("google-chrome")
process_count = analyzer.analyze(duration=300)
print(f"Analyzed {process_count} processes")
```

Sources: [docs/api/python.md:242-299]()

---

## Best Practices

### 1. Start with Spawn Gating Only

```bash
# Begin with targeted spawn gating
fritap --enable_spawn_gating -k keys.log target_app

# Avoid --spawn_gating_all unless necessary
```

**Rationale**: Spawn gating with name filtering provides comprehensive coverage with minimal overhead.

### 2. Add Child Gating When Needed

```bash
# Add child gating for fork-based processes
fritap --enable_spawn_gating --enable_child_gating -k keys.log target_app
```

**Rationale**: Most modern apps use spawn; child gating is for traditional Unix forking.

### 3. Monitor Process Count

Enable verbose mode to track process attachments:

```bash
fritap --enable_spawn_gating -v -k keys.log target_app

# Output shows each process:
# [*] Attached to process: target_app (PID: 1000)
# [*] Attached to child process with pid 1001
# [*] Attached to child process with pid 1002
```

### 4. Limit Analysis Duration

Multi-process analysis generates large amounts of data:

```bash
# Use timeout to limit analysis
fritap --enable_spawn_gating -t 300 -k keys.log target_app
```

Sources: [docs/api/cli.md:419-429]()

### 5. Mobile Best Practices

For Android apps with services:

```bash
# Comprehensive Android analysis
fritap -m --enable_spawn_gating --enable_default_fd \
       --anti_root -k keys.log -p traffic.pcap \
       -v com.example.app

# Combines:
# - Spawn gating for services
# - Default FD for socket info fallback
# - Anti-root bypass
```

Sources: [docs/api/cli.md:589-601]()

---

## Caveats and Limitations

### Performance Impact

```mermaid
graph LR
    MultiProcess["Multi-Process<br/>Analysis"]
    AgentInjection["Agent Injection<br/>Per Process"]
    MemoryUsage["Memory Usage:<br/>10-50MB per process"]
    CPUOverhead["CPU Overhead:<br/>5-15% per process"]
    FileSize["Log File Size:<br/>Proportional to<br/>process count"]
    
    MultiProcess --> AgentInjection
    AgentInjection --> MemoryUsage
    AgentInjection --> CPUOverhead
    MultiProcess --> FileSize
    
    style MemoryUsage fill:#fff4e6
    style CPUOverhead fill:#fff4e6
    style FileSize fill:#fff4e6
```

**Impact Factors:**

| Metric | Single Process | 5 Processes | 20 Processes |
|--------|----------------|-------------|--------------|
| **Memory** | 10-50 MB | 50-250 MB | 200-1000 MB |
| **CPU** | 5% | 10-15% | 20-30% |
| **Log Size** | 1x | 5x | 20x |

Sources: [docs/getting-started/concepts.md:276-294]()

### System Stability

⚠️ **Warning**: `--spawn_gating_all` can cause system instability:

- Hooks every new process (including system processes)
- May trigger crashes in incompatible binaries
- High memory/CPU consumption
- Device freezing (mobile)

**Mitigation**:
- Use `--enable_spawn_gating` with name filtering
- Avoid `--spawn_gating_all` on production systems
- Monitor system resources during analysis

Sources: [docs/api/cli.md:192-204]()

### Race Conditions

Process spawning can occur before friTap attaches:

```bash
# Use spawn mode to start from beginning
fritap -m -s --enable_spawn_gating -k keys.log com.example.app

# Ensures friTap is active before app launches
```

Sources: [docs/getting-started/concepts.md:66-75]()

### Android Service Timing

Android services may spawn after app launch. Enable spawn gating to capture them:

```bash
# Capture services that start later
fritap -m --enable_spawn_gating -k keys.log com.example.app

# Wait for user interaction or background triggers
```

Sources: [README.md:127-133]()

---

## Troubleshooting

### No Child Processes Detected

**Symptom**: Only parent process is instrumented.

**Solutions**:

```bash
# Verify spawn gating is enabled
fritap --enable_spawn_gating -v -k keys.log target_app

# Check if app actually spawns children
ps aux | grep target_app

# Try adding child gating
fritap --enable_spawn_gating --enable_child_gating -v -k keys.log target_app
```

Sources: [docs/troubleshooting/common-issues.md:189-212]()

### Too Many Processes Attached

**Symptom**: Dozens or hundreds of processes instrumented.

**Solution**: Disable `--spawn_gating_all` and use name filtering:

```bash
# Replace this:
fritap --spawn_gating_all -k keys.log target_app

# With this:
fritap --enable_spawn_gating -k keys.log target_app
```

Sources: [docs/api/cli.md:192-204]()

### Missing Service Traffic (Android)

**Symptom**: Main app traffic captured, but service traffic missing.

**Solution**: Ensure spawn gating is enabled:

```bash
# Enable spawn gating for services
fritap -m --enable_spawn_gating -k keys.log com.example.app

# Verify services are running
adb shell ps | grep com.example.app
```

Sources: [README.md:127-133]()

### High Memory Usage

**Symptom**: friTap consuming excessive memory.

**Solution**: Limit analysis scope:

```bash
# Add timeout
fritap --enable_spawn_gating -t 300 -k keys.log target_app

# Reduce verbosity
fritap --enable_spawn_gating -k keys.log target_app

# Use key logging only (no PCAP)
fritap --enable_spawn_gating -k keys.log target_app
```

Sources: [docs/api/cli.md:419-429]()

---

## Summary

Multi-process support is essential for analyzing modern applications. friTap provides three mechanisms to handle child processes:

1. **Spawn Gating** (`--enable_spawn_gating`): Intercepts spawned processes matching target name
2. **Spawn Gating All** (`--spawn_gating_all`): Intercepts ALL spawned processes (use with caution)
3. **Child Gating** (`--enable_child_gating`): Intercepts forked child processes

**Recommended Configuration**:
```bash
# For most multi-process apps (Chrome, Electron, Android)
fritap --enable_spawn_gating -k keys.log target_app

# For comprehensive analysis
fritap --enable_spawn_gating --enable_child_gating -k keys.log target_app

# Avoid unless necessary
fritap --spawn_gating_all -k keys.log target_app  # High overhead
```

**Key Points**:
- Start with `--enable_spawn_gating` for name-filtered interception
- Add `--enable_child_gating` for fork-based processes
- Avoid `--spawn_gating_all` except for specific debugging scenarios
- Monitor process count and system resources
- Use timeout (`-t`) to limit analysis duration

Sources: [friTap/friTap.py:264-269](), [friTap/ssl_logger.py:48-88](), [README.md:127-133](), [docs/api/cli.md:181-217]()

---

# Page: Custom Extensions

# Custom Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [USAGE.md](USAGE.md)
- [ground_truth/example_app_windows/Clients/mbedTLS/mbedTLS.cpp](ground_truth/example_app_windows/Clients/mbedTLS/mbedTLS.cpp)
- [images/live_view.png](images/live_view.png)
- [offsets_example.json](offsets_example.json)

</details>



This page documents friTap's extensibility mechanisms that allow users to enhance and customize its functionality beyond the built-in SSL/TLS interception capabilities. These features enable integration of user-defined instrumentation, manual address resolution for edge cases, and flexible hooking customization.

For information about pattern-based hooking for statically-linked libraries, see [6.1](#6.1). For multi-process handling features, see [6.2](#6.2).

---

## Overview of Extension Mechanisms

friTap provides two primary extension mechanisms:

1. **Custom Frida Scripts** (`-c` flag): Execute user-defined JavaScript code within the target process alongside friTap's instrumentation
2. **Offset Configuration Files** (`--offsets` flag): Manually specify function addresses when automatic symbol resolution fails

These mechanisms address scenarios where friTap's automatic detection cannot resolve function addresses, or where additional custom instrumentation is required beyond SSL/TLS interception.

Sources: [USAGE.md:71-264]()

---

## Custom Frida Scripts

### Purpose and Execution Model

The `-c` parameter allows users to specify a custom JavaScript file that will be loaded and executed in the target process. The custom script executes **before** friTap applies its own hooks, enabling users to:

- Enumerate and analyze loaded modules
- Apply custom hooks to non-SSL functions
- Perform target-specific instrumentation
- Debug library loading and symbol resolution issues

```mermaid
graph TB
    FriTapStart["friTap Session Start"]
    LoadCustomScript["Load Custom Script<br/>(-c parameter)"]
    ExecuteCustom["Execute Custom JavaScript<br/>(User Code)"]
    FriTapHooks["Apply friTap SSL/TLS Hooks<br/>(Platform-specific agents)"]
    Runtime["Runtime:<br/>Both Custom + friTap Hooks Active"]
    
    FriTapStart --> LoadCustomScript
    LoadCustomScript --> ExecuteCustom
    ExecuteCustom --> FriTapHooks
    FriTapHooks --> Runtime
    
    CustomMsg["Custom Script Messages"]
    FriTapMsg["friTap Messages<br/>(datalog/keylog)"]
    MessageHandler["on_fritap_message<br/>(Python Handler)"]
    
    ExecuteCustom -.->|"send({custom: ...})"| CustomMsg
    Runtime -.->|"send({contentType: ...})"| FriTapMsg
    CustomMsg --> MessageHandler
    FriTapMsg --> MessageHandler
```

**Sources:** [USAGE.md:208-264]()

### Command-Line Usage

```bash
fritap -m -k output.keys -c "/path/to/custom.js" -v com.example.app
```

**Parameter Breakdown:**
- `-c "/path/to/custom.js"`: Path to custom Frida script (absolute or relative)
- Script executes after process attachment but before friTap hooks are installed
- Compatible with all other friTap flags (`-m`, `-k`, `-p`, `-v`, etc.)

**Sources:** [USAGE.md:214-229]()

### Message Passing Interface

Custom scripts communicate with the Python host process using Frida's `send()` function. To ensure friTap displays custom messages, include a `"custom"` field in the message payload:

```javascript
// Custom script sends message to friTap
send({
    custom: "Found export: SSL_read in module: libssl.so at address: 0x7f8a2b4c1000"
});
```

The Python message handler (`on_fritap_message`) detects the `"custom"` field and prints its value to the console, distinguishing it from friTap's internal messages (`datalog`, `keylog`).

**Message Structure:**

| Field | Type | Purpose |
|-------|------|---------|
| `custom` | string | Content displayed by friTap (required for custom output) |
| *(other)* | any | Additional data (not automatically displayed) |

**Sources:** [USAGE.md:234-258]()

### Example: SSL/TLS Export Enumeration

The following custom script demonstrates enumerating all loaded modules and identifying exports containing SSL/TLS-related symbols:

```javascript
/*
 * Iterate over all loaded modules and find SSL/TLS exports
 * Messages with "custom" field are displayed by friTap
 */

Process.enumerateModules().forEach(module => {
    module.enumerateExports().forEach(exp => {
        if (exp.name.toLowerCase().includes("ssl") || 
            exp.name.toLowerCase().includes("tls")) {
            send({
                custom: `Found export: ${exp.name} in module: ${module.name} at address: ${exp.address}`
            });
        }
    });
});
```

**Use Cases:**
- Discovering which SSL/TLS library variants are loaded
- Identifying custom or proprietary crypto implementations
- Debugging symbol resolution failures in stripped binaries
- Analyzing module load order for dynamic library detection

**Sources:** [USAGE.md:232-256]()

---

## Offset Configuration Files

### Purpose and Use Cases

The `--offsets` parameter accepts a JSON file specifying manual function addresses for SSL/TLS and socket libraries. This mechanism is essential when:

- Binaries are stripped (no symbol tables)
- friTap's automatic symbol resolution fails
- Using custom-built or patched libraries with non-standard exports
- Analyzing closed-source implementations with known function offsets

The offset file allows per-function, per-library address specification with support for both **relative offsets** (from module base) and **absolute addresses**.

**Sources:** [USAGE.md:71-118](), [offsets_example.json:1-56]()

### JSON Structure and Fields

```mermaid
graph TB
    OffsetFile["offsets.json"]
    
    subgraph LibraryCategories["Library Categories"]
        OpenSSL["openssl"]
        WolfSSL["wolfssl"]
        GnuTLS["gnutls"]
        MbedTLS["mbedtls"]
        NSS["nss"]
        SSPI["sspi"]
        Sockets["sockets"]
    end
    
    subgraph FunctionSpec["Function Specification"]
        FuncName["Function Name<br/>(e.g., SSL_read)"]
        Address["address field<br/>(hex string)"]
        Absolute["absolute field<br/>(boolean)"]
    end
    
    subgraph Resolution["Address Resolution"]
        RelativeCalc["Relative:<br/>module_base + offset"]
        AbsoluteUse["Absolute:<br/>use address directly"]
    end
    
    OffsetFile --> LibraryCategories
    LibraryCategories --> FuncName
    FuncName --> Address
    FuncName --> Absolute
    
    Absolute -->|"false"| RelativeCalc
    Absolute -->|"true"| AbsoluteUse
```

**Sources:** [USAGE.md:75-82](), [offsets_example.json:1-56]()

### Field Definitions

Each function entry contains:

| Field | Type | Description |
|-------|------|-------------|
| `address` | string (hex) | Offset from module base OR absolute virtual address |
| `absolute` | boolean | `true`: interpret as absolute address<br/>`false`: interpret as offset from library base |

**Address Resolution Logic:**
1. If `absolute: false` and module base detected → Use `base_address + offset`
2. If `absolute: true` OR module base not found → Use address as absolute
3. Only specified functions are overridden; others use automatic detection

**Sources:** [USAGE.md:77-82]()

### Supported Libraries and Functions

```mermaid
graph LR
    subgraph SSL_TLS["SSL/TLS Libraries"]
        direction TB
        OpenSSL_Funcs["openssl<br/>SSL_read, SSL_write<br/>SSL_SESSION_get_id<br/>SSL_get_session"]
        WolfSSL_Funcs["wolfssl<br/>wolfSSL_read<br/>wolfSSL_write"]
        GnuTLS_Funcs["gnutls<br/>(library-specific)"]
        MbedTLS_Funcs["mbedtls<br/>(library-specific)"]
        NSS_Funcs["nss<br/>(library-specific)"]
    end
    
    subgraph Platform["Platform-Specific"]
        SSPI_Funcs["sspi (Windows)<br/>DecryptMessage<br/>EncryptMessage"]
    end
    
    subgraph Network["Socket Functions"]
        Socket_Funcs["sockets<br/>getpeername, getsockname<br/>ntohs, ntohl"]
    end
```

**Sources:** [offsets_example.json:1-56]()

### Example Configuration

The following example demonstrates mixed offset and absolute address specification for OpenSSL:

```json
{
    "openssl": {
        "SSL_read": {
            "address": "0x572115b4",
            "absolute": true
        },
        "SSL_write": {
            "address": "0x144c",
            "absolute": false
        },
        "SSL_SESSION_get_id": {
            "address": "0x1195",
            "absolute": false
        },
        "SSL_get_session": {
            "address": "0x572113ed",
            "absolute": true
        }
    },
    "sockets": {
        "getpeername": {
            "address": "0x572115b4",
            "absolute": true
        },
        "getsockname": {
            "address": "0x5721163",
            "absolute": true
        },
        "ntohs": {
            "address": "0x572116f2",
            "absolute": true
        },
        "ntohl": {
            "address": "0x572116c2",
            "absolute": true
        }
    }
}
```

**Interpretation (assuming OpenSSL base at `0x57210000`):**
- `SSL_read`: Absolute address `0x572115b4` (no calculation)
- `SSL_write`: Calculated as `0x57210000 + 0x144c = 0x5721144c`
- `SSL_SESSION_get_id`: Calculated as `0x57210000 + 0x1195 = 0x57211195`
- `SSL_get_session`: Absolute address `0x572113ed` (no calculation)

**Sources:** [offsets_example.json:2-18, 39-52](), [USAGE.md:85-118]()

### Library-Specific Configuration

#### OpenSSL/BoringSSL Functions

```json
{
    "openssl": {
        "SSL_read": {...},
        "SSL_write": {...},
        "SSL_SESSION_get_id": {...},
        "SSL_get_session": {...}
    }
}
```

#### WolfSSL Functions

```json
{
    "wolfssl": {
        "wolfSSL_read": {
            "address": "0x2aae",
            "absolute": false
        }
    }
}
```

#### Windows SSPI Functions

```json
{
    "sspi": {
        "DecryptMessage": {...},
        "EncryptMessage": {...}
    }
}
```

#### Socket Library Functions

Required for network metadata extraction (IP addresses, ports):

```json
{
    "sockets": {
        "getpeername": {...},
        "getsockname": {...},
        "ntohs": {...},
        "ntohl": {...}
    }
}
```

**Sources:** [offsets_example.json:1-56]()

---

## Integration with friTap's Hooking System

### Execution Flow with Custom Extensions

```mermaid
graph TB
    Start["friTap Initialization"]
    CheckCustom{"Custom Script<br/>(-c flag)?"}
    CheckOffsets{"Offset File<br/>(--offsets flag)?"}
    
    LoadCustom["Load Custom JavaScript"]
    LoadOffsets["Parse offsets.json"]
    
    ExecuteCustom["Execute Custom Script<br/>(User hooks applied)"]
    
    PlatformDetect["Platform Detection<br/>(getDetailedPlatformInfo)"]
    LoadAgent["Load Platform Agent<br/>(Linux/Windows/Android/iOS/macOS)"]
    
    EnumerateModules["Enumerate Loaded Modules<br/>(Process.enumerateModules)"]
    
    ApplyOffsets["Override Function Addresses<br/>(from offsets.json)"]
    AutoResolve["Auto-Resolve Remaining<br/>(Symbol/Pattern-based)"]
    
    InstallHooks["Install friTap Hooks<br/>(SSL_read/write, key extraction)"]
    
    Runtime["Runtime Monitoring"]
    
    Start --> CheckCustom
    CheckCustom -->|Yes| LoadCustom
    CheckCustom -->|No| CheckOffsets
    LoadCustom --> ExecuteCustom
    
    ExecuteCustom --> CheckOffsets
    CheckOffsets -->|Yes| LoadOffsets
    CheckOffsets -->|No| PlatformDetect
    
    LoadOffsets --> PlatformDetect
    PlatformDetect --> LoadAgent
    LoadAgent --> EnumerateModules
    
    EnumerateModules --> ApplyOffsets
    ApplyOffsets --> AutoResolve
    AutoResolve --> InstallHooks
    
    InstallHooks --> Runtime
```

**Sources:** [USAGE.md:71-264]()

### Priority and Override Behavior

| Resolution Method | Priority | Description |
|-------------------|----------|-------------|
| Custom Script | 1 (First) | User hooks applied before any friTap instrumentation |
| Offset Configuration | 2 (High) | Overrides auto-detection for specified functions |
| Symbol-Based | 3 (Medium) | `Module.getExportByName()` for libraries with symbols |
| Pattern-Based | 4 (Low) | Memory scanning for stripped/statically-linked libraries |
| Fallback Patterns | 5 (Lowest) | Secondary patterns when primary pattern fails |

**Override Rules:**
- Custom scripts execute independently; do not override friTap hooks
- Offset file overrides **only specified functions**; unspecified functions use auto-detection
- If module base cannot be determined, all offsets treated as absolute addresses
- If both offset and symbol exist, offset takes precedence

**Sources:** [USAGE.md:73-82]()

### Combining Custom Scripts and Offsets

Custom scripts and offset files work together synergistically:

```bash
# Use custom script for module analysis AND offset file for stripped binary
fritap -m -c "analyze_modules.js" --offsets "custom_offsets.json" -v com.app
```

**Example Workflow:**

1. **Custom Script** (`analyze_modules.js`):
   - Enumerates loaded modules at startup
   - Identifies which SSL library variant is loaded
   - Reports module base addresses

2. **Offset File** (`custom_offsets.json`):
   - Provides function offsets for stripped `libssl.so`
   - Specifies absolute addresses for `libsockets.so` functions

3. **friTap Execution**:
   - Executes custom script (reports library information)
   - Loads offset file (prepares address overrides)
   - Applies offsets to detected modules
   - Installs hooks using configured addresses

**Sources:** [USAGE.md:208-264]()

---

## Advanced Use Cases

### Debugging Symbol Resolution Failures

When friTap cannot automatically detect functions, custom scripts can diagnose the issue:

```javascript
// Debug script: Find SSL libraries and their exports
const sslModules = Process.enumerateModules().filter(m => 
    m.name.toLowerCase().includes('ssl') || 
    m.name.toLowerCase().includes('crypto')
);

sslModules.forEach(module => {
    send({custom: `Module: ${module.name} at ${module.base}`});
    
    const exports = module.enumerateExports();
    send({custom: `  Total exports: ${exports.length}`});
    
    const sslFuncs = exports.filter(e => 
        e.name.includes('SSL_') || e.name.includes('ssl_')
    );
    
    sslFuncs.forEach(func => {
        const offset = func.address.sub(module.base);
        send({custom: `  ${func.name}: offset 0x${offset.toString(16)}`});
    });
});
```

**Output enables creation of offset file with discovered addresses.**

### Custom Library Support

For proprietary or non-standard SSL implementations:

```javascript
// Hook custom SSL library not supported by friTap
const customSSL = Process.getModuleByName("libcustomssl.so");

Interceptor.attach(customSSL.getExportByName("custom_ssl_read"), {
    onEnter: function(args) {
        this.buffer = args[1];
        this.length = args[2].toInt32();
    },
    onLeave: function(retval) {
        if (retval.toInt32() > 0) {
            const data = this.buffer.readByteArray(retval.toInt32());
            send({custom: `Custom SSL Read: ${retval} bytes`});
            // Could also send to friTap's PCAP writer via different message type
        }
    }
});
```

### Instrumentation Beyond SSL/TLS

Custom scripts enable instrumentation of adjacent functionality:

```javascript
// Monitor certificate validation alongside SSL interception
const verifyFunc = Module.findExportByName("libssl.so", "SSL_CTX_set_verify");

Interceptor.attach(verifyFunc, {
    onEnter: function(args) {
        const mode = args[1].toInt32();
        send({custom: `SSL_CTX_set_verify mode: ${mode}`});
    }
});
```

---

## Summary

### Custom Extensions Comparison

| Feature | Custom Script (`-c`) | Offset File (`--offsets`) |
|---------|---------------------|---------------------------|
| **Purpose** | User-defined instrumentation | Manual address resolution |
| **Execution** | JavaScript in target process | Configuration for friTap |
| **Timing** | Before friTap hooks | During hook installation |
| **Override** | Independent hooks | Overrides auto-detection |
| **Use Case** | Custom analysis, debugging | Stripped binaries, edge cases |
| **Message Type** | `{custom: ...}` | N/A (affects hooking only) |

### Best Practices

1. **Custom Scripts:**
   - Always include `custom` field in messages for visibility
   - Execute expensive operations (enumeration) before returning
   - Avoid infinite loops or blocking operations
   - Test scripts standalone with `frida` CLI before using with friTap

2. **Offset Files:**
   - Use relative offsets when possible (more portable across loads)
   - Document how offsets were obtained (static analysis tool, version)
   - Verify addresses with `--list-libraries` and `-d` debug flags
   - Test with verbose output (`-v`) to confirm successful hooking

3. **Combined Usage:**
   - Use custom script to discover addresses, then create offset file
   - Custom scripts for dynamic analysis, offsets for repeatable hooking
   - Version-control offset files for specific library versions

**Sources:** [USAGE.md:71-264](), [offsets_example.json:1-56]()

---

# Page: Full Capture and Live Analysis

# Full Capture and Live Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [friTap/_ssl_log.js](friTap/_ssl_log.js)
- [friTap/about.py](friTap/about.py)
- [friTap/android.py](friTap/android.py)
- [friTap/friTap.py](friTap/friTap.py)
- [friTap/fritap_utility.py](friTap/fritap_utility.py)
- [friTap/pcap.py](friTap/pcap.py)
- [friTap/ssl_logger.py](friTap/ssl_logger.py)
- [package.json](package.json)

</details>



This page documents friTap's advanced network traffic capture capabilities beyond basic TLS payload decryption. It covers full packet capture mode, live analysis integration with Wireshark, socket tracing features, and automated BPF filter generation for targeted traffic analysis.

**Related Documentation:**
- For basic TLS traffic decryption and key extraction, see [Overview](#1)
- For output formats including PCAP structure, see [Output Formats](#9)
- For Android-specific features, see [Android Platform](#4.3)
- For command-line options, see [Command-Line Interface Reference](#8)

## Overview

friTap provides three modes of network traffic capture, each with distinct use cases:

| Mode | Flag | Output | Use Case |
|------|------|--------|----------|
| **Plaintext Capture** | `-p <file.pcap>` | Decrypted TLS payload only | Standard SSL/TLS analysis |
| **Full Capture** | `-p <file.pcap> --full_capture` | Complete network packets | When library supports keys only, or for context |
| **Live Analysis** | `-l` | Named pipe to Wireshark | Real-time traffic inspection |

The **socket tracing** feature (`--socket_tracing`) complements full capture by tracking all socket connections and generating Wireshark display filters.

**Sources:** [README.md:138-141](), [friTap/ssl_logger.py:48](), [friTap/pcap.py:61-93]()

## System Architecture

### High-Level Capture Pipeline

```mermaid
graph TB
    subgraph "Target Process"
        App["Application Code"]
        SSLLib["SSL/TLS Library"]
        Socket["Socket API<br/>connect/send/recv"]
    end
    
    subgraph "friTap Agent"
        SSLHooks["SSL Read/Write Hooks"]
        SocketHooks["Socket Tracing Hooks<br/>getpeername/getsockname"]
    end
    
    subgraph "friTap Host - SSL_Logger"
        MessageHandler["on_fritap_message"]
        SocketTracer["traced_Socket_Set<br/>traced_scapy_socket_Set"]
    end
    
    subgraph "PCAP Class"
        PlaintextWriter["log_plaintext_payload<br/>Write TLS payload as TCP/IP"]
        FullCaptureThread["FullCaptureThread"]
        FilterGen["get_filter_from_traced_sockets<br/>BPF generation"]
    end
    
    subgraph "Capture Backends"
        ScapyLocal["Scapy sniff<br/>conf.L2listen"]
        AndroidTcpdump["tcpdump on Android<br/>adb shell"]
        NamedPipe["/tmp/sharkfin<br/>FIFO for Wireshark"]
    end
    
    App --> SSLLib
    App --> Socket
    SSLLib --> SSLHooks
    Socket --> SocketHooks
    
    SSLHooks -->|"datalog messages"| MessageHandler
    SocketHooks -->|"socket metadata"| MessageHandler
    
    MessageHandler -->|"plaintext mode"| PlaintextWriter
    MessageHandler -->|"socket trace"| SocketTracer
    
    MessageHandler -->|"full capture"| FullCaptureThread
    MessageHandler -->|"live mode"| NamedPipe
    
    FullCaptureThread -->|"desktop"| ScapyLocal
    FullCaptureThread -->|"mobile"| AndroidTcpdump
    
    SocketTracer --> FilterGen
    FilterGen -->|"filter capture"| ScapyLocal
    
    style FullCaptureThread fill:#f9f,stroke:#333,stroke-width:2px
    style NamedPipe fill:#ff9,stroke:#333,stroke-width:2px
    style FilterGen fill:#9ff,stroke:#333,stroke-width:2px
```

**Sources:** [friTap/ssl_logger.py:381-560](), [friTap/pcap.py:61-234]()

### Capture Mode Decision Tree

```mermaid
graph TD
    Start["SSL_Logger initialization"]
    
    CheckLive{"live == True?"}
    CheckFullCapture{"full_capture == True?"}
    CheckPcap{"pcap_name set?"}
    
    CreateFifo["temp_fifo()<br/>Create /tmp/sharkfin"]
    CreatePcapWriter["PCAP(fifo_file)<br/>Write to pipe"]
    
    CreateFullCapture["FullCaptureThread<br/>Background capture"]
    CheckMobile{"mobile == True?"}
    
    DesktopCapture["full_local_capture()<br/>Scapy L2listen"]
    MobileCapture["full_mobile_capture()<br/>tcpdump via adb"]
    
    PlaintextCapture["__create_plaintext_pcap()<br/>log_plaintext_payload"]
    
    Start --> CheckLive
    CheckLive -->|"Yes"| CreateFifo
    CheckLive -->|"No"| CheckFullCapture
    
    CreateFifo --> CreatePcapWriter
    
    CheckFullCapture -->|"Yes"| CreateFullCapture
    CheckFullCapture -->|"No"| CheckPcap
    
    CreateFullCapture --> CheckMobile
    CheckMobile -->|"Yes"| MobileCapture
    CheckMobile -->|"No"| DesktopCapture
    
    CheckPcap -->|"Yes"| PlaintextCapture
    CheckPcap -->|"No"| End["No PCAP output"]
    
    CreatePcapWriter --> End
    DesktopCapture --> End
    MobileCapture --> End
    PlaintextCapture --> End
```

**Sources:** [friTap/ssl_logger.py:175-215](), [friTap/pcap.py:82-93]()

## Full Capture Mode

Full capture mode (`--full_capture`) captures complete network packets, not just decrypted TLS payloads. This is essential when:

1. The target library supports key extraction only (marked as "KeyEo" in the compatibility table)
2. You need complete packet headers and metadata
3. Network-layer analysis is required (TCP retransmissions, timing, etc.)

### Command-Line Usage

```bash
# Full capture with key extraction
fritap -m -p log.pcap --full_capture -k keys.log com.example.app

# Full capture with spawn gating for multi-process apps
fritap -m -p log.pcap --enable_spawn_gating --full_capture -k keys.log com.example.app

# Desktop application full capture
sudo fritap --pcap traffic.pcap --full_capture --keylog keys.log chromium
```

**Important:** Full capture requires the PCAP name to be set with `-p`. If no keylog is specified, friTap will warn that TLS traffic cannot be decrypted.

**Sources:** [README.md:138-141](), [friTap/friTap.py:247-248](), [friTap/friTap.py:356-364]()

### Desktop Implementation

On desktop platforms (Linux, Windows, macOS), full capture uses Scapy's low-level packet capture via `conf.L2listen`.

#### FullCaptureThread Class

The `FullCaptureThread` inner class in [friTap/pcap.py:100-231]() runs as a daemon thread to perform background packet capture:

```python
# Key components in FullCaptureThread
- daemon = True                    # Background thread
- stop_capture = Event()           # Threading event for shutdown
- tmp_pcap_name                    # Temporary capture file: "_<original_name>"
- socket = conf.L2listen()         # Raw packet capture socket
```

#### Capture Process Flow

```mermaid
sequenceDiagram
    participant Main as SSL_Logger
    participant Thread as FullCaptureThread
    participant Scapy as Scapy sniff
    participant Disk as _capture.pcap
    participant Filter as BPF Filter
    
    Main->>Thread: start() thread
    Thread->>Scapy: conf.L2listen(type=ETH_P_ALL)
    
    Note over Thread,Scapy: Background capture loop
    
    loop Packet arrives
        Scapy->>Thread: Raw packet
        Thread->>Disk: wrpcap(tmp_pcap_name, append=True)
    end
    
    Note over Main: User presses Ctrl+C
    
    Main->>Thread: stop_capture.set()
    Thread->>Scapy: Stop sniffing
    
    alt Socket tracing enabled
        Main->>Filter: get_filter_from_traced_sockets()
        Filter->>Main: BPF filter string
        Main->>Scapy: sniff(offline=tmp_pcap, filter=bpf)
        Scapy->>Disk: wrpcap(final_pcap_name)
    end
```

**Sources:** [friTap/pcap.py:155-184](), [friTap/pcap.py:186-216]()

#### Permission Requirements

Desktop full capture requires elevated privileges:

- **Linux/macOS:** Requires `sudo` to access `/dev/bpf*` or raw sockets
- **Windows:** Requires Administrator privileges for WinPcap/Npcap

Error handling in [friTap/pcap.py:169-183]() catches `PermissionError` and `Scapy_Exception` to provide clear guidance.

**Sources:** [friTap/pcap.py:169-183]()

### Android Implementation

On Android, full capture deploys platform-specific `tcpdump` binaries and executes them via `adb shell`.

#### Architecture-Specific Binaries

The `Android` class maintains a mapping of architectures to binary names:

```python
tcpdump_arch_map = {
    "arm64": "tcpdump_arm64_android",
    "arm": "tcpdump_arm32_android", 
    "ia32": "tcpdump_x86_android",
    "x64": "tcpdump_x86_64_android"
}
```

Binaries are located in [friTap/assets/tcpdump_binaries/]() and deployed to `/data/local/tmp/` on the device.

**Sources:** [friTap/android.py:16-21](), [friTap/android.py:113-126]()

#### tcpdump Deployment Flow

```mermaid
sequenceDiagram
    participant User as friTap CLI
    participant Android as Android class
    participant ADB as ADB wrapper
    participant Device as Android Device
    
    User->>Android: full_mobile_capture()
    Android->>Android: is_tcpdump_available?
    
    alt tcpdump not on device
        Android->>Android: _get_tcpdump_version()<br/>Find binary in assets
        Android->>ADB: _adb_push_file(binary, /data/local/tmp/)
        ADB->>Device: adb push
        Android->>ADB: shell chmod +x
        Note over Device: tcpdump now executable
    end
    
    Android->>ADB: run_tcpdump_capture(pcap_name)
    ADB->>Device: adb shell tcpdump -U -i any -s 0 -w ...
    Note over Device: Background capture starts
    
    Note over User: Capture runs until Ctrl+C
    
    User->>Android: stop_tcpdump()
    Android->>ADB: send_kill_tcpdump_over_adb()
    ADB->>Device: kill -INT <pid>
    
    Android->>ADB: pull_pcap_from_device()
    ADB->>Device: adb pull /data/local/tmp/<pcap>
    Device->>User: Capture file
```

**Sources:** [friTap/android.py:128-140](), [friTap/android.py:188-211](), [friTap/pcap.py:219-229]()

#### tcpdump Command Construction

The tcpdump command at [friTap/android.py:193]() filters out infrastructure traffic:

```bash
tcpdump -U -i any -s 0 -w /data/local/tmp/<pcap> "not (tcp port 5555 or tcp port 27042)"
```

- `-U`: Unbuffered packet writing
- `-i any`: Capture on all interfaces
- `-s 0`: Capture full packet (no truncation)
- Filter: Excludes ADB (port 5555) and frida-server (port 27042) traffic

**Sources:** [friTap/android.py:188-195]()

#### Root Detection and ADB Elevators

The `ADB` class hierarchy at [friTap/android.py:237-356]() provides automatic privilege escalation:

- `RootADB`: Direct uid-0 shell (no elevation needed)
- `SuADB`: Uses `su 0 <cmd>` 
- `MagiskADB`: Uses `su -c '<cmd>'` with proper escaping

The `ADB.find()` method at [friTap/android.py:324-331]() automatically detects which works.

**Sources:** [friTap/android.py:237-356]()

## Live Analysis with Wireshark

Live analysis mode (`-l` or `--live`) creates a named pipe (FIFO) that Wireshark can read from in real-time, eliminating the need to wait for capture completion.

### Named Pipe Architecture

```mermaid
graph LR
    subgraph "friTap Process"
        TempFifo["temp_fifo()<br/>mkfifo /tmp/sharkfin"]
        PCAPWriter["PCAP writer<br/>Write to FIFO"]
    end
    
    subgraph "Named Pipe"
        Fifo["/tmp/sharkfin"]
    end
    
    subgraph "Wireshark Process"
        Reader["Wireshark reads from pipe"]
        Display["Live packet display"]
    end
    
    TempFifo -->|"creates"| Fifo
    PCAPWriter -->|"writes PCAP data"| Fifo
    Fifo -->|"blocks until reader"| Reader
    Reader --> Display
    
    style Fifo fill:#ff9,stroke:#333,stroke-width:2px
```

**Sources:** [friTap/ssl_logger.py:371-378]()

### Usage Workflow

1. **Start friTap with live mode:**
   ```bash
   fritap -m -l -k keys.log com.example.app
   ```

2. **friTap creates the FIFO and waits:**
   ```
   [*] Created named pipe for Wireshark live view to /tmp/sharkfin
   [*] Now open this named pipe with Wireshark in another terminal: 
       sudo wireshark -k -i /tmp/sharkfin
   [*] friTap will continue after the named pipe is ready....
   ```

3. **In another terminal, start Wireshark:**
   ```bash
   sudo wireshark -k -i /tmp/sharkfin
   ```
   - `-k`: Start capturing immediately
   - `-i /tmp/sharkfin`: Use the named pipe as the interface

4. **Decrypted packets appear in real-time** as the application generates traffic

**Sources:** [README.md:251-252](), [friTap/ssl_logger.py:206-213]()

### Implementation Details

The `temp_fifo()` method in [friTap/ssl_logger.py:371-378]() creates the FIFO:

```python
def temp_fifo(self):
    self.tmpdir = tempfile.mkdtemp()
    self.filename = os.path.join(self.tmpdir, 'fritap_sharkfin')
    os.mkfifo(self.filename)
    return self.filename
```

The PCAP writer is initialized with the FIFO path instead of a regular file at [friTap/ssl_logger.py:214]().

**Behavior:** Writing to the FIFO blocks until Wireshark (or another reader) opens it. If the reader disconnects, friTap catches `BrokenPipeError` and gracefully detaches at [friTap/ssl_logger.py:522-528]().

**Limitation:** Live mode conflicts with writing to a regular PCAP file. The warning at [friTap/ssl_logger.py:207-208]() alerts users if both `-l` and `-p` are specified.

**Sources:** [friTap/ssl_logger.py:206-214](), [friTap/ssl_logger.py:522-528]()

## Socket Tracing

Socket tracing (`--socket_tracing` or `-sot`) monitors all socket connections made by the target application, collecting connection metadata without capturing full packets. This feature enables:

1. **Connection visibility:** See all network connections, even those not using TLS
2. **BPF filter generation:** Automatically create filters to reduce full captures to only application traffic
3. **Wireshark display filters:** Generate ready-to-use display filter syntax

### Data Structures

The `SSL_Logger` class maintains two sets to track unique connections:

```python
traced_Socket_Set = {*()}           # Full connection info (src/dst IP:port)
traced_scapy_socket_Set = {*()}     # IP addresses only (for BPF filters)
```

Each entry is a `frozenset` of dictionary items to ensure uniqueness at [friTap/ssl_logger.py:478-491]().

**Sources:** [friTap/ssl_logger.py:115-117](), [friTap/ssl_logger.py:478-491]()

### Connection Data Collection

When `socket_trace` is enabled, the agent sends socket metadata with every SSL read/write. The message handler at [friTap/ssl_logger.py:536-560]() extracts and stores:

```python
display_filter_entry = {
    "src_addr": src_addr,
    "dst_addr": dst_addr, 
    "src_port": payload["src_port"],
    "dst_port": payload["dst_port"],
    "ss_family": payload["ss_family"]  # AF_INET or AF_INET6
}
traced_Socket_Set.add(frozenset(display_filter_entry.items()))
```

**Sources:** [friTap/ssl_logger.py:536-560]()

### Usage Modes

#### Mode 1: Console Output (Default)

```bash
fritap -m -sot com.example.app
```

Prints each unique connection to the console at [friTap/ssl_logger.py:494]():
```
[!] [socket_trace] 192.168.1.100:54321 --> 93.184.216.34:443
[!] [socket_trace] 192.168.1.100:54322 --> 172.217.16.46:443
```

#### Mode 2: Write to File

```bash
fritap -m -sot trace.txt com.example.app
```

When a path is provided, traced connections are written to the file.

**Sources:** [README.md:257-258](), [friTap/friTap.py:257-258]()

### BPF Filter Generation

At capture completion, `get_filter_from_traced_sockets()` generates BPF or Wireshark display filter syntax from the traced sockets.

#### Filter Generation Flow

```mermaid
graph TD
    TraceSet["traced_Socket_Set<br/>Set of connection frozensets"]
    
    GetFilter["get_filter_from_traced_sockets()"]
    ValidateSocket["Validate socket:<br/>- Not 0.0.0.0 or ::<br/>- Has src/dst addresses"]
    
    GenBPF["get_bpf_filter()<br/>(src host X and dst host Y)"]
    GenDisplay["get_display_filter()<br/>ip.src == X and ip.dst == Y"]
    
    JoinFilters["Join with ' or '"]
    FinalFilter["Complete filter string"]
    
    TraceSet --> GetFilter
    GetFilter --> ValidateSocket
    
    ValidateSocket -->|"filter_type == 'bpf'"| GenBPF
    ValidateSocket -->|"filter_type == 'display'"| GenDisplay
    
    GenBPF --> JoinFilters
    GenDisplay --> JoinFilters
    
    JoinFilters --> FinalFilter
```

**Sources:** [friTap/pcap.py:378-406]()

#### BPF Filter Format

The `get_bpf_filter()` method at [friTap/pcap.py:469-473]() generates Berkeley Packet Filter syntax:

```
(src host 192.168.1.100 and dst host 93.184.216.34) or (src host 192.168.1.100 and dst host 172.217.16.46)
```

This filter is applied at [friTap/pcap.py:434-451]() to reduce the full capture to only application traffic.

**Sources:** [friTap/pcap.py:469-473](), [friTap/pcap.py:434-451]()

#### Wireshark Display Filter Format

The `get_display_filter()` method at [friTap/pcap.py:464-466]() generates Wireshark syntax:

```
ip.src == 192.168.1.100 and ip.dst == 93.184.216.34
```

This can be manually copied into Wireshark's display filter bar.

**Sources:** [friTap/pcap.py:464-466]()

### Post-Processing: Traffic Reduction

When full capture and socket tracing are both enabled, the `create_application_traffic_pcap()` method at [friTap/pcap.py:412-457]() performs post-processing:

1. **Generate BPF filter** from traced sockets
2. **Filter the temporary capture** using `sniff(offline=tmp_pcap, filter=bpf)`
3. **Write filtered packets** to the final PCAP file

This workflow significantly reduces PCAP size by excluding system traffic, ADB communications, and other non-application packets.

```mermaid
sequenceDiagram
    participant Full as Full Capture
    participant Tmp as _capture.pcap
    participant Trace as Socket Tracer
    participant Filter as create_application_traffic_pcap
    participant Final as capture.pcap
    
    Note over Full,Tmp: Capture ALL network traffic
    Full->>Tmp: Write every packet (100+ MB)
    
    Note over Trace: Track app connections
    Trace->>Trace: traced_scapy_socket_Set
    
    Note over Full,Trace: Capture completes
    
    Trace->>Filter: traced_Socket_Set
    Filter->>Filter: get_filter_from_traced_sockets(bpf)
    Note over Filter: BPF filter generated
    
    Filter->>Tmp: sniff(offline, filter=bpf)
    Tmp->>Filter: Filtered packets (10 MB)
    Filter->>Final: wrpcap(final_name)
    
    Note over Final: Only app traffic
```

**Sources:** [friTap/pcap.py:412-457](), [friTap/ssl_logger.py:225]()

## Integration with Full Capture

### Combined Workflow: Full Capture + Socket Tracing

The most powerful combination uses both features together:

```bash
fritap -m -p app_traffic.pcap --full_capture -sot -k keys.log com.example.app
```

**Execution Flow:**

1. **Background tcpdump** starts capturing all device traffic → `_app_traffic.pcap`
2. **Socket tracing** monitors app connections → `traced_Socket_Set`
3. **TLS hooks** extract keys → `keys.log`
4. **On Ctrl+C:**
   - Generate BPF filter from traced sockets
   - Filter `_app_traffic.pcap` using BPF
   - Write filtered packets to `app_traffic.pcap`
   - Pull PCAP from device (Android only)

**Result:** A PCAP containing only the target application's traffic, with keys for decryption.

**Sources:** [README.md:230](), [friTap/ssl_logger.py:535-560]()

### Validation and Error Handling

The `create_application_traffic_pcap()` method validates socket data:

```python
def is_valid_socket(socket_info):
    return (
        socket_info.get("src_addr") and socket_info.get("dst_addr")
        and socket_info.get("src_addr") != INVALID_IPV4  # "0.0.0.0"
        and socket_info.get("dst_addr") != INVALID_IPV4
        and socket_info.get("src_addr") != INVALID_IPV6  # "::"
        and socket_info.get("dst_addr") != INVALID_IPV6
    )
```

Invalid sockets are skipped, with warnings logged at [friTap/pcap.py:423-432]().

**Sources:** [friTap/pcap.py:413-432](), [friTap/pcap.py:41-42]()

## Cleanup and Resource Management

### Graceful Shutdown

The `FullCaptureThread.join()` method at [friTap/pcap.py:193-208]() handles cleanup:

1. **Set stop event** to break the capture loop
2. **Terminate tcpdump** (Android) with `kill -INT` for graceful shutdown
3. **Force kill** if graceful termination fails within 2-second timeout
4. **Close network socket** (desktop) to release capture device

**Sources:** [friTap/pcap.py:193-208]()

### Temporary File Cleanup

- **Desktop:** Scapy writes directly to the final PCAP file
- **Android:** Temporary PCAP `_<name>` created on device, filtered locally, then deleted
- **Live mode:** FIFO in `tempfile.mkdtemp()`, cleaned on exit

**Sources:** [friTap/pcap.py:108-129](), [friTap/ssl_logger.py:371-378]()

## Performance Considerations

### Impact on Target Application

| Mode | Performance Impact |
|------|-------------------|
| Plaintext capture | Minimal (only writes logged payloads) |
| Socket tracing | Negligible (metadata only) |
| Full capture | Low on friTap, but creates system-wide capture overhead |
| Live mode | Same as plaintext, with pipe I/O latency |

### Capture Volume

**Without socket tracing:** Full capture on Android can generate large files (100+ MB for short sessions) due to system traffic.

**With socket tracing:** Filtered captures typically reduce size by 80-95%, retaining only application traffic.

**Recommendation:** Always use `--socket_tracing` with `--full_capture` for Android.

**Sources:** [friTap/pcap.py:412-457]()

## Common Use Cases

### Use Case 1: Library Supports Keys Only (KeyEo)

Some libraries (e.g., RusTLS on certain platforms) only support key extraction. Full capture is required:

```bash
# RusTLS on Linux
fritap -p traffic.pcap --full_capture -k keys.log rust_app
```

**Decryption:** Load both files in Wireshark: Edit → Preferences → Protocols → TLS → (Pre)-Master-Secret log filename

**Sources:** [README.md:138-141]()

### Use Case 2: Multi-Process Android App

Chrome and other apps spawn renderer processes. Combine spawn gating with full capture:

```bash
fritap -m -p chrome.pcap --enable_spawn_gating --full_capture -sot -k keys.log com.android.chrome
```

**Sources:** [README.md:230]()

### Use Case 3: Real-Time Analysis

Debug SSL/TLS issues as they occur:

```bash
# Terminal 1
fritap -m -l -k keys.log com.example.app

# Terminal 2  
sudo wireshark -k -i /tmp/sharkfin
# Load keys.log in Wireshark TLS settings
```

**Sources:** [README.md:251-252]()

### Use Case 4: Network-Layer Debugging

Investigate TCP retransmissions, timing issues, or non-TLS protocols:

```bash
fritap -m -p debug.pcap --full_capture --socket_tracing com.example.app
```

Analyze the filtered capture in Wireshark with `tcp.analysis.flags` filters.

**Sources:** [README.md:230]()

## Troubleshooting

### No Packets in Full Capture

**Symptom:** Empty or incomplete PCAP file

**Solutions:**
1. Check permissions: `sudo` required on desktop
2. Verify frida-server is running (mobile)
3. Ensure socket tracing is enabled: `--socket_tracing`
4. Check if app uses non-standard ports

### Wireshark Won't Open Named Pipe

**Symptom:** "The file doesn't exist" or "Permission denied"

**Solutions:**
1. Check friTap output for actual FIFO path
2. Ensure Wireshark runs with `sudo` (requires raw socket access)
3. Verify FIFO exists: `ls -l /tmp/sharkfin`

**Sources:** [friTap/ssl_logger.py:206-213]()

### Android tcpdump Fails

**Symptom:** "error: no space left on device" or "permission denied"

**Solutions:**
1. Verify device is rooted: ADB must be able to run `su`
2. Check `/data/local/tmp/` has space: `adb shell df -h`
3. Manually install tcpdump: `adb push <binary> /data/local/tmp/ && adb shell chmod +x /data/local/tmp/<binary>`

**Sources:** [friTap/android.py:128-140](), [friTap/android.py:237-264]()

### Large PCAP Files on Android

**Symptom:** Multi-gigabyte captures

**Solution:** Always use `--socket_tracing` to filter post-capture:

```bash
fritap -m -p small.pcap --full_capture --socket_tracing com.example.app
```

**Sources:** [friTap/pcap.py:412-457]()

---

**Sources:** [README.md:115-153](), [friTap/friTap.py:247-257](), [friTap/ssl_logger.py:46-215](), [friTap/pcap.py:61-474](), [friTap/android.py:15-211]()

---

# Page: Python API Reference

# Python API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [agent/windows/sspi.ts](agent/windows/sspi.ts)
- [create_legacy_agent/package.json](create_legacy_agent/package.json)
- [create_standalone_release/__init__.py](create_standalone_release/__init__.py)
- [create_standalone_release/android.py](create_standalone_release/android.py)
- [create_standalone_release/createRelease.py](create_standalone_release/createRelease.py)
- [create_standalone_release/friTap_release_template.py](create_standalone_release/friTap_release_template.py)
- [create_standalone_release/pcap.py](create_standalone_release/pcap.py)
- [docs/advanced/patterns.md](docs/advanced/patterns.md)
- [docs/api/cli.md](docs/api/cli.md)
- [docs/api/python.md](docs/api/python.md)
- [docs/getting-started/concepts.md](docs/getting-started/concepts.md)
- [docs/troubleshooting/common-issues.md](docs/troubleshooting/common-issues.md)
- [friTap/__init__.py](friTap/__init__.py)
- [friTap/_ssl_log.js](friTap/_ssl_log.js)
- [friTap/_ssl_log_legacy.js](friTap/_ssl_log_legacy.js)
- [friTap/about.py](friTap/about.py)
- [friTap/friTap.py](friTap/friTap.py)
- [friTap/ssl_logger.py](friTap/ssl_logger.py)
- [package.json](package.json)

</details>



This document provides complete reference documentation for friTap's Python API, specifically the `SSL_Logger` class. This API enables programmatic SSL/TLS traffic analysis and key extraction, allowing integration of friTap capabilities into larger security analysis workflows, automated testing pipelines, and custom tooling.

For command-line usage, see [CLI Reference](#8). For platform-specific considerations, see [Platform Support](#4).

## Overview

The Python API is exposed through a single primary class:

```python
from friTap import SSL_Logger
```

The `SSL_Logger` class provides programmatic access to all friTap functionality, including:
- Process attachment and spawning
- SSL/TLS library detection and hooking
- Key extraction and traffic decryption
- Multi-process handling
- Pattern-based and offset-based hooking
- Custom Frida script integration

**Sources:** [friTap/__init__.py:5](), [friTap/ssl_logger.py:46]()

## SSL_Logger Class Architecture

### Class Structure

```mermaid
graph TB
    subgraph "SSL_Logger Class"
        Constructor["__init__()<br/>(line 48)"]
        
        subgraph "Configuration"
            Config["Instance Variables<br/>app, pcap_name, keylog,<br/>mobile, patterns, etc."]
            SessionData["session_data<br/>(JSON metadata)"]
        end
        
        subgraph "Core Methods"
            Start["start_fritap_session()<br/>(line 769)"]
            Finish["finish_fritap()"]
            Init["init_fritap()"]
            InstallSig["install_signal_handler()"]
            Inspect["inspect_libraries()"]
        end
        
        subgraph "Callback Methods"
            OnDetach["on_detach()"]
            OnMessage["on_fritap_message()"]
            OnCustom["on_custom_hook_message()"]
            OnChild["on_child_added()"]
            OnSpawn["on_spawn_added()"]
        end
        
        subgraph "Instrumentation"
            Instrument["instrument()"]
            InstrumentSingle["instrument_single()"]
        end
        
        subgraph "Output Processing"
            PCAP["pcap_obj<br/>(PCAP class)"]
            KeylogFile["keylog_file"]
            JSONFile["json_file"]
        end
    end
    
    Constructor --> Config
    Constructor --> Init
    Start --> Instrument
    Instrument --> OnMessage
    OnMessage --> PCAP
    OnMessage --> KeylogFile
    OnMessage --> JSONFile
    OnDetach --> Finish
    
    style Constructor fill:#f9f9f9
    style Start fill:#f9f9f9
    style OnMessage fill:#f9f9f9
```

**Sources:** [friTap/ssl_logger.py:46-154](), [friTap/ssl_logger.py:175-215]()

### Initialization Flow

```mermaid
sequenceDiagram
    participant User
    participant SSL_Logger
    participant Frida
    participant Device
    participant Process
    participant Agent
    
    User->>SSL_Logger: __init__(app, pcap_name, ...)
    SSL_Logger->>SSL_Logger: init_fritap()
    SSL_Logger->>SSL_Logger: Setup logging
    SSL_Logger->>SSL_Logger: Initialize PCAP/keylog files
    
    User->>SSL_Logger: start_fritap_session()
    SSL_Logger->>Frida: get_device()
    Frida->>Device: Connect
    
    alt spawn=True
        SSL_Logger->>Device: spawn(app)
        Device->>Process: Create process
        SSL_Logger->>Device: attach(pid)
    else spawn=False
        SSL_Logger->>Device: attach(app)
    end
    
    Device->>Process: Attach
    SSL_Logger->>SSL_Logger: instrument(process)
    SSL_Logger->>Agent: Load _ssl_log.js
    SSL_Logger->>Agent: script.load()
    
    Agent->>SSL_Logger: send("offset_hooking")
    SSL_Logger->>Agent: recv with offsets_data
    Agent->>SSL_Logger: send("pattern_hooking")
    SSL_Logger->>Agent: recv with pattern_data
    
    SSL_Logger->>SSL_Logger: Set running=True
    Agent->>SSL_Logger: on_fritap_message()
```

**Sources:** [friTap/ssl_logger.py:769-912](), [friTap/ssl_logger.py:592-767]()

## Constructor Parameters

### SSL_Logger.__init__()

```python
def __init__(self, app, pcap_name=None, verbose=False, spawn=False, 
             keylog=False, enable_spawn_gating=False, spawn_gating_all=False, 
             enable_child_gating=False, mobile=False, live=False, 
             environment_file=None, debug_mode=False, full_capture=False, 
             socket_trace=False, host=False, offsets=None, debug_output=False, 
             experimental=False, anti_root=False, payload_modification=False,
             enable_default_fd=False, patterns=None, custom_hook_script=None, 
             json_output=None, install_lsass_hook=True, timeout=None)
```

### Required Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `app` | `str` | Target application identifier: process name, PID, or package name (mobile) |

### Output Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `pcap_name` | `str` | `None` | Path to PCAP file for decrypted traffic output |
| `keylog` | `str` or `bool` | `False` | Path to NSS Key Log format file for TLS keys |
| `json_output` | `str` | `None` | Path to JSON file for session metadata |
| `live` | `bool` | `False` | Create named pipe `/tmp/sharkfin` for Wireshark live analysis |

### Process Control Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `spawn` | `bool` | `False` | Spawn new process instead of attaching to existing |
| `mobile` | `bool` or `str` | `False` | Enable mobile mode; `True` for default device or device ID string |
| `host` | `str` or `bool` | `False` | Remote Frida server address (e.g., `"192.168.1.100:27042"`) |
| `environment_file` | `str` | `None` | JSON file with environment variables for spawned processes |

### Multi-Process Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `enable_spawn_gating` | `bool` | `False` | Intercept child processes matching target app name |
| `spawn_gating_all` | `bool` | `False` | Intercept ALL newly spawned processes (use with caution) |
| `enable_child_gating` | `bool` | `False` | Intercept child processes via fork/clone |

### Hooking Strategy Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `patterns` | `str` | `None` | JSON file path for pattern-based hooking (stripped libraries) |
| `offsets` | `str` | `None` | JSON file path for offset-based hooking (known memory layouts) |
| `custom_hook_script` | `str` | `None` | Path to custom Frida script loaded before friTap hooks |

### Advanced Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `verbose` | `bool` | `False` | Enable verbose output to console |
| `debug_mode` | `bool` | `False` | Enable Chrome Inspector debugging on port 1337 |
| `debug_output` | `bool` | `False` | Enable debug logging without Chrome Inspector |
| `full_capture` | `bool` | `False` | Capture full network packets (requires tcpdump on mobile) |
| `socket_trace` | `bool` or `str` | `False` | Enable socket tracing; if `str`, write to file |
| `experimental` | `bool` | `False` | Enable experimental features (e.g., Wine support, ncrypt hooks) |
| `anti_root` | `bool` | `False` | Enable anti-root detection bypass (Android only) |
| `payload_modification` | `bool` | `False` | Enable capabilities to modify decrypted payloads |
| `enable_default_fd` | `bool` | `False` | Use default socket info (127.0.0.1:1234→2345) when FD lookup fails |
| `install_lsass_hook` | `bool` | `True` | Hook LSASS process for Schannel key extraction (Windows) |
| `timeout` | `int` | `None` | Timeout in seconds for process suspension |

**Sources:** [friTap/ssl_logger.py:48-154]()

## Core Methods

### start_fritap_session()

Starts the friTap analysis session by connecting to the device, attaching to or spawning the target process, and loading the Frida agent.

```python
def start_fritap_session(self) -> tuple[frida.core.Process, frida.core.Script]
```

**Returns:** Tuple of `(process, script)` - The Frida process object and loaded script object.

**Behavior:**
1. Connects to device (local, USB, or remote)
2. Enables spawn/child gating if configured
3. Spawns or attaches to target process
4. Loads and instruments process with Frida agent
5. Sets up message handlers
6. Returns process and script objects

**Example:**
```python
logger = SSL_Logger(app="firefox", keylog="keys.log")
logger.install_signal_handler()
process, script = logger.start_fritap_session()

# Keep running
while logger.running:
    time.sleep(1)
```

**Sources:** [friTap/ssl_logger.py:769-912]()

---

### install_signal_handler()

Installs signal handlers for graceful shutdown on SIGINT (Ctrl+C) and SIGTERM.

```python
def install_signal_handler(self) -> None
```

**Behavior:**
- Registers handler for `SIGINT` and `SIGTERM`
- On signal: calls `finish_fritap()`, performs cleanup, exits

**Example:**
```python
logger = SSL_Logger(app="firefox", keylog="keys.log")
logger.install_signal_handler()  # Handle Ctrl+C gracefully
logger.start_fritap_session()
```

**Sources:** [friTap/ssl_logger.py:913-926]()

---

### finish_fritap()

Performs cleanup and finalizes output files.

```python
def finish_fritap(self) -> None
```

**Behavior:**
1. Sets `running = False`
2. Closes keylog file if open
3. Finalizes PCAP file
4. Writes JSON session data if configured
5. Performs platform-specific cleanup

**Called by:** Signal handlers, detach callbacks

**Sources:** [friTap/ssl_logger.py:927-954]()

---

### inspect_libraries()

Lists loaded libraries in the target process for debugging hooking issues.

```python
def inspect_libraries(self) -> str
```

**Returns:** Formatted string with library information including names, base addresses, and SSL-related exports.

**Example:**
```python
logger = SSL_Logger(app="firefox")
process, script = logger.start_fritap_session()
libs = logger.inspect_libraries()
print(libs)
# Output:
# Loaded modules:
# libssl.so.3 (0x7f1234567000)
#   - SSL_read
#   - SSL_write
#   - SSL_CTX_new
```

**Sources:** [friTap/ssl_logger.py:955-973]()

## Callback Methods

### on_fritap_message()

Main message handler for Frida agent messages containing intercepted SSL/TLS data and keys.

```python
def on_fritap_message(self, job, message: dict, data: bytes) -> None
```

**Parameters:**
- `job`: Job object (for AndroidFridaManager integration)
- `message`: Dictionary containing message metadata
- `data`: Binary data (decrypted traffic or key material)

**Message Types:**

| contentType | Description | Data Format |
|-------------|-------------|-------------|
| `"console"` | Informational messages | N/A |
| `"console_dev"` | Debug messages | N/A |
| `"datalog"` | Decrypted SSL/TLS traffic | Binary payload |
| `"keylog"` | TLS key material | NSS Key Log format string |

**Datalog Message Structure:**
```python
{
    "contentType": "datalog",
    "ssl_session_id": int,
    "function": str,  # "SSL_read" or "SSL_write"
    "src_addr": int or str,
    "src_port": int,
    "dst_addr": int or str,
    "dst_port": int,
    "ss_family": "AF_INET" or "AF_INET6"
}
```

**Keylog Message Structure:**
```python
{
    "contentType": "keylog",
    "keylog": str  # e.g., "CLIENT_RANDOM abc123... def456..."
}
```

**Sources:** [friTap/ssl_logger.py:381-560]()

---

### on_detach()

Callback invoked when Frida detaches from target process.

```python
def on_detach(self, reason: str) -> None
```

**Parameters:**
- `reason`: Detachment reason string (e.g., `"process-terminated"`, `"connection-terminated"`)

**Behavior:**
- Logs detachment reason
- Calls `finish_fritap()`
- Performs cleanup

**Sources:** [friTap/ssl_logger.py:217-226]()

---

### on_child_added()

Callback for child processes when `enable_child_gating=True`.

```python
def on_child_added(self, child: frida.core.Child) -> None
```

**Sources:** [friTap/ssl_logger.py:582-585]()

---

### on_spawn_added()

Callback for spawned processes when `enable_spawn_gating=True` or `spawn_gating_all=True`.

```python
def on_spawn_added(self, spawn: frida.core.Spawn) -> None
```

**Sources:** [friTap/ssl_logger.py:587-590]()

---

### on_custom_hook_message()

Message handler for custom Frida scripts loaded via `custom_hook_script` parameter.

```python
def on_custom_hook_message(self, message: dict, data: bytes) -> None
```

**Sources:** [friTap/ssl_logger.py:564-579]()

## Instance Properties

### State Properties

| Property | Type | Description |
|----------|------|-------------|
| `running` | `bool` | Whether friTap session is currently active |
| `startup` | `bool` | Whether in startup phase (for handshake with agent) |
| `device` | `frida.core.Device` | Frida device object |
| `process` | `frida.core.Process` | Attached/spawned process object |
| `script` | `frida.core.Script` | Loaded Frida script object |

### Output Objects

| Property | Type | Description |
|----------|------|-------------|
| `pcap_obj` | `PCAP` or `None` | PCAP writer instance |
| `keylog_file` | `TextIO` or `None` | Opened keylog file handle |
| `json_file` | `TextIO` or `None` | Opened JSON output file handle |

### Data Structures

| Property | Type | Description |
|----------|------|-------------|
| `keydump_Set` | `set` | De-duplication set for key log entries |
| `traced_Socket_Set` | `set` | Set of traced sockets for display filters |
| `traced_scapy_socket_Set` | `set` | Set of traced sockets for BPF filters |
| `session_data` | `dict` | JSON session metadata structure |

**Sources:** [friTap/ssl_logger.py:94-153]()

## Message Flow Architecture

```mermaid
graph TB
    subgraph "Target Process"
        App["Application Code"]
        SSL["SSL/TLS Library"]
        Agent["Frida Agent<br/>_ssl_log.js"]
    end
    
    subgraph "Hooks"
        ReadHook["SSL_read Hook"]
        WriteHook["SSL_write Hook"]
        KeyHook["Key Callback Hook"]
    end
    
    subgraph "Python Host - SSL_Logger"
        OnMessage["on_fritap_message()"]
        
        subgraph "Message Router"
            ConsoleHandler["Console Messages"]
            DatalogHandler["Datalog Messages"]
            KeylogHandler["Keylog Messages"]
        end
        
        subgraph "Output Writers"
            PCAPWriter["PCAP.log_plaintext_payload()"]
            KeylogWriter["keylog_file.write()"]
            JSONWriter["session_data.append()"]
        end
    end
    
    App --> SSL
    SSL --> ReadHook
    SSL --> WriteHook
    SSL --> KeyHook
    
    ReadHook --> Agent
    WriteHook --> Agent
    KeyHook --> Agent
    
    Agent -->|"send(message, data)"| OnMessage
    
    OnMessage --> ConsoleHandler
    OnMessage --> DatalogHandler
    OnMessage --> KeylogHandler
    
    DatalogHandler --> PCAPWriter
    KeylogHandler --> KeylogWriter
    DatalogHandler --> JSONWriter
    KeylogHandler --> JSONWriter
    
    style OnMessage fill:#f9f9f9
    style Agent fill:#f9f9f9
```

**Sources:** [friTap/ssl_logger.py:381-560]()

## Usage Examples

### Basic Key Extraction

```python
from friTap import SSL_Logger
import time

logger = SSL_Logger(
    app="firefox",
    keylog="firefox_keys.log",
    verbose=True
)

logger.install_signal_handler()
logger.start_fritap_session()

# Run until interrupted
while logger.running:
    time.sleep(1)
```

### Mobile Application Analysis

```python
from friTap import SSL_Logger

def analyze_android_app(package: str, output_dir: str):
    logger = SSL_Logger(
        app=package,
        pcap_name=f"{output_dir}/{package}.pcap",
        keylog=f"{output_dir}/{package}_keys.log",
        json_output=f"{output_dir}/{package}_session.json",
        mobile=True,
        spawn=True,
        enable_spawn_gating=True,
        anti_root=True,
        verbose=True
    )
    
    logger.install_signal_handler()
    process, script = logger.start_fritap_session()
    
    print(f"Analyzing {package} (PID: {process.pid})")
    
    while logger.running:
        time.sleep(1)
    
    return logger.session_data

# Usage
result = analyze_android_app("com.example.app", "/tmp/analysis")
print(f"Captured {result['statistics']['total_bytes_captured']} bytes")
```

**Sources:** [friTap/ssl_logger.py:46-154](), [docs/api/python.md:105-145]()

### Pattern-Based Hooking

```python
from friTap import SSL_Logger

logger = SSL_Logger(
    app="libflutter.so",
    keylog="flutter_keys.log",
    patterns="flutter_patterns.json",  # Generated by BoringSecretHunter
    mobile=True,
    spawn=True,
    debug_output=True  # See pattern matching
)

logger.install_signal_handler()
logger.start_fritap_session()

while logger.running:
    time.sleep(1)
```

### Custom Message Handler

```python
from friTap import SSL_Logger

class CustomSSLLogger(SSL_Logger):
    def on_fritap_message(self, job, message, data):
        # Call parent handler
        super().on_fritap_message(job, message, data)
        
        # Custom processing
        if message.get("type") == "send":
            payload = message.get("payload", {})
            if payload.get("contentType") == "datalog":
                # Custom traffic analysis
                self.analyze_traffic(payload, data)
    
    def analyze_traffic(self, metadata, data):
        print(f"Analyzing {len(data)} bytes from {metadata['function']}")
        # Custom logic here

logger = CustomSSLLogger(
    app="firefox",
    verbose=True
)

logger.install_signal_handler()
logger.start_fritap_session()
```

**Sources:** [friTap/ssl_logger.py:381-560]()

### Library Inspection

```python
from friTap import SSL_Logger

logger = SSL_Logger(app="firefox")
process, script = logger.start_fritap_session()

# List loaded libraries
library_info = logger.inspect_libraries()
print(library_info)

# Process will be detached, use for inspection only
```

**Sources:** [friTap/ssl_logger.py:955-973]()

### Remote Device Analysis

```python
from friTap import SSL_Logger

logger = SSL_Logger(
    app="com.example.app",
    host="192.168.1.100:27042",  # Remote frida-server
    keylog="remote_keys.log",
    mobile=True,
    verbose=True
)

logger.install_signal_handler()
logger.start_fritap_session()
```

## Integration Patterns

### Automated Testing Pipeline

```mermaid
graph LR
    subgraph "CI/CD Pipeline"
        TestRunner["Test Runner"]
        FriTapWrapper["friTap Wrapper"]
        Analysis["Traffic Analysis"]
        Reporter["Report Generator"]
    end
    
    subgraph "friTap"
        SSL_Logger
        PCAP["PCAP Output"]
        Keylog["Key Log"]
        JSON["JSON Metadata"]
    end
    
    TestRunner --> FriTapWrapper
    FriTapWrapper --> SSL_Logger
    SSL_Logger --> PCAP
    SSL_Logger --> Keylog
    SSL_Logger --> JSON
    
    PCAP --> Analysis
    Keylog --> Analysis
    JSON --> Analysis
    
    Analysis --> Reporter
    Reporter --> TestRunner
```

**Example:**
```python
import subprocess
import json
from friTap import SSL_Logger

def test_app_tls_behavior(app_command: str) -> dict:
    """Test framework integration"""
    
    # Start application in background
    app_process = subprocess.Popen(app_command, shell=True)
    
    # Analyze with friTap
    logger = SSL_Logger(
        app=app_process.pid,
        keylog="/tmp/test_keys.log",
        json_output="/tmp/test_session.json",
        verbose=False,
        timeout=30  # 30 second timeout
    )
    
    logger.install_signal_handler()
    logger.start_fritap_session()
    
    # Wait for timeout
    while logger.running:
        time.sleep(1)
    
    # Parse results
    with open("/tmp/test_session.json") as f:
        results = json.load(f)
    
    # Cleanup
    app_process.terminate()
    
    return {
        "tls_sessions": results["statistics"]["total_sessions"],
        "bytes_captured": results["statistics"]["total_bytes_captured"],
        "libraries_used": results["statistics"]["libraries_detected"]
    }
```

**Sources:** [friTap/ssl_logger.py:119-141]()

### Malware Analysis Framework

```python
from friTap import SSL_Logger
import hashlib
import os

class MalwareAnalyzer:
    def __init__(self, sample_path: str, analysis_dir: str):
        self.sample_path = sample_path
        self.analysis_dir = analysis_dir
        self.sample_hash = self._hash_sample()
        
    def _hash_sample(self) -> str:
        with open(self.sample_path, "rb") as f:
            return hashlib.sha256(f.read()).hexdigest()
    
    def analyze_tls_behavior(self) -> dict:
        """Capture TLS behavior of malware sample"""
        
        output_prefix = f"{self.analysis_dir}/{self.sample_hash}"
        
        logger = SSL_Logger(
            app=self.sample_path,
            pcap_name=f"{output_prefix}.pcap",
            keylog=f"{output_prefix}_keys.log",
            json_output=f"{output_prefix}_session.json",
            spawn=True,
            enable_spawn_gating=True,  # Catch C2 subprocesses
            enable_child_gating=True,
            full_capture=True,  # Full network capture
            socket_trace=f"{output_prefix}_sockets.txt",
            timeout=300  # 5 minute analysis
        )
        
        logger.install_signal_handler()
        logger.start_fritap_session()
        
        while logger.running:
            time.sleep(1)
        
        return logger.session_data
```

### Multi-Target Analysis

```python
from friTap import SSL_Logger
import threading

class MultiTargetAnalyzer:
    def __init__(self):
        self.loggers = []
        
    def analyze_target(self, target: str, output_prefix: str):
        """Analyze single target in thread"""
        logger = SSL_Logger(
            app=target,
            keylog=f"{output_prefix}_keys.log",
            pcap_name=f"{output_prefix}.pcap",
            verbose=False
        )
        
        logger.install_signal_handler()
        logger.start_fritap_session()
        
        while logger.running:
            time.sleep(1)
    
    def analyze_multiple(self, targets: list[str]):
        """Analyze multiple targets concurrently"""
        threads = []
        
        for i, target in enumerate(targets):
            t = threading.Thread(
                target=self.analyze_target,
                args=(target, f"/tmp/target_{i}")
            )
            t.start()
            threads.append(t)
        
        # Wait for all analyses to complete
        for t in threads:
            t.join()

# Usage
analyzer = MultiTargetAnalyzer()
analyzer.analyze_multiple(["firefox", "chrome", "curl"])
```

## Error Handling

The `SSL_Logger` class may raise various exceptions:

| Exception | Cause | Handling |
|-----------|-------|----------|
| `frida.ProcessNotFoundError` | Target process not found | Verify process name/PID |
| `frida.ServerNotRunningError` | frida-server not running (mobile) | Start frida-server on device |
| `frida.TransportError` | Connection issues | Check device connection |
| `frida.PermissionDeniedError` | Insufficient privileges | Run with sudo/root |
| `IOError` / `BrokenPipeError` | Live pipe closed | Handle in `on_fritap_message()` |
| `FileNotFoundError` | Output directory doesn't exist | Create directory before instantiation |

**Example:**
```python
from friTap import SSL_Logger
import frida

try:
    logger = SSL_Logger(
        app="com.example.app",
        mobile=True,
        keylog="keys.log"
    )
    logger.install_signal_handler()
    logger.start_fritap_session()
    
except frida.ServerNotRunningError:
    print("Error: frida-server not running on device")
    print("Start it with: adb shell su -c '/data/local/tmp/frida-server &'")
    
except frida.ProcessNotFoundError as e:
    print(f"Error: Process not found: {e}")
    print("Available processes:")
    import subprocess
    subprocess.run(["frida-ps", "-U"])
    
except frida.PermissionDeniedError:
    print("Error: Permission denied. Run with sudo or check device root access")
    
except Exception as e:
    print(f"Unexpected error: {e}")
```

**Sources:** [friTap/friTap.py:385-444]()

## Logging Configuration

The `SSL_Logger` class uses Python's `logging` module with custom formatters. Log levels are configured during initialization:

```python
# Debug mode: Sets logging level to DEBUG
logger = SSL_Logger(app="firefox", debug_mode=True)  # or debug_output=True

# Default: Sets logging level to INFO
logger = SSL_Logger(app="firefox")
```

### Custom Logging Setup

```python
import logging
from friTap import SSL_Logger

# Configure before creating SSL_Logger
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = SSL_Logger(app="firefox", keylog="keys.log")
```

**Sources:** [friTap/ssl_logger.py:158-173](), [friTap/fritap_utility.py:30-80]()

## Session Metadata (JSON Output)

When `json_output` parameter is provided, `SSL_Logger` writes comprehensive session metadata:

### Structure

```python
session_data = {
    "friTap_version": str,
    "session_info": {
        "start_time": str,  # ISO format
        "target_app": str,
        "mobile": bool,
        "spawn": bool,
        "verbose": bool,
        "live": bool,
        "debug": bool
    },
    "ssl_sessions": list,
    "connections": [
        {
            "timestamp": str,
            "function": str,  # "SSL_read" or "SSL_write"
            "ssl_session_id": int,
            "src_addr": str,
            "src_port": int,
            "dst_addr": str,
            "dst_port": int,
            "ss_family": str,
            "data_length": int
        }
    ],
    "key_extractions": [
        {
            "timestamp": str,
            "type": "key_extraction",
            "key_data": str  # NSS Key Log format
        }
    ],
    "errors": [
        {
            "timestamp": str,
            "type": str,
            "description": str,
            "stack": str
        }
    ],
    "statistics": {
        "total_sessions": int,
        "total_connections": int,
        "total_bytes_captured": int,
        "libraries_detected": list[str]
    }
}
```

**Access:**
```python
logger = SSL_Logger(app="firefox", json_output="session.json")
logger.start_fritap_session()

# Access during runtime
print(logger.session_data["statistics"])

# Written to file on finish_fritap()
```

**Sources:** [friTap/ssl_logger.py:119-153](), [friTap/ssl_logger.py:451-518]()

## Thread Safety

The `SSL_Logger` class is **not thread-safe** for concurrent access to the same instance. For multi-target analysis:

1. **Create separate instances per thread**
2. **Use separate output files per instance**
3. **Do not share `SSL_Logger` instances across threads**

See the Multi-Target Analysis example above for proper concurrent usage.

**Sources:** Analysis of class structure [friTap/ssl_logger.py:46-153]()

---

# Page: Command-Line Interface Reference

# Command-Line Interface Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [USAGE.md](USAGE.md)
- [docs/advanced/patterns.md](docs/advanced/patterns.md)
- [docs/api/cli.md](docs/api/cli.md)
- [docs/api/python.md](docs/api/python.md)
- [docs/getting-started/concepts.md](docs/getting-started/concepts.md)
- [docs/troubleshooting/common-issues.md](docs/troubleshooting/common-issues.md)
- [friTap/_ssl_log.js](friTap/_ssl_log.js)
- [friTap/about.py](friTap/about.py)
- [friTap/friTap.py](friTap/friTap.py)
- [friTap/ssl_logger.py](friTap/ssl_logger.py)
- [images/live_view.png](images/live_view.png)
- [offsets_example.json](offsets_example.json)
- [package.json](package.json)

</details>



This document provides a comprehensive reference for all command-line options and arguments available in friTap's CLI. It covers syntax, option categories, argument flows, and practical usage patterns for the `fritap` command.

For programmatic usage and Python API integration, see [Python API Reference](#7). For general usage concepts, see [Core Concepts](#2.3).

## Command Syntax

The friTap CLI follows this basic syntax:

```bash
fritap [OPTIONS] <executable/app name/pid>
```

The target can be specified as:
- **Process name**: `firefox`, `chrome`
- **Process ID**: Numeric PID (with appropriate flags)
- **Package name** (mobile): `com.example.app`
- **Executable path**: `/path/to/binary` or `$(which curl)`

**Sources**: [friTap/friTap.py:216-233]()

## CLI Architecture

### Argument Processing Flow

```mermaid
graph TB
    CLI["CLI Entry: main()"]
    ArgParser["ArgParser class<br/>(extends argparse.ArgumentParser)"]
    Parsed["Parsed Arguments"]
    Validation["Validation Checks"]
    LogSetup["Logger Configuration"]
    SSLLogger["SSL_Logger instance"]
    LsassCheck{"Windows +<br/>not mobile +<br/>not no_lsass?"}
    LsassHook["hook_lsass()"]
    Session["start_fritap_session()"]
    
    CLI --> ArgParser
    ArgParser --> Parsed
    Parsed --> Validation
    Validation --> LogSetup
    LogSetup --> LsassCheck
    LsassCheck -->|Yes| LsassHook
    LsassCheck -->|No| SSLLogger
    LsassHook --> SSLLogger
    SSLLogger --> Session
    
    Validation -.->|"--full_capture<br/>requires -p"| Error1["parser.error()"]
    Validation -.->|"--list-libraries"| InspectLibs["inspect_libraries()"]
    InspectLibs -.-> Exit
```

**Sources**: [friTap/friTap.py:212-456](), [friTap/friTap.py:31-157]()

### Option Categories and Data Flow

```mermaid
graph LR
    subgraph "CLI Arguments"
        Target["Target Specification<br/>exec, -m, -s"]
        Output["Output Options<br/>-k, -p, -j, -l"]
        Hook["Hooking Options<br/>--patterns, --offsets, -c"]
        Process["Process Options<br/>--enable_spawn_gating<br/>--enable_child_gating"]
        Debug["Debug Options<br/>-v, -do, -d, -ll"]
        Platform["Platform Options<br/>-ar, -nl, -H, -ed"]
    end
    
    subgraph "SSL_Logger Configuration"
        LoggerInit["SSL_Logger.__init__()"]
        Config["Configuration Dict"]
    end
    
    Target --> Config
    Output --> Config
    Hook --> Config
    Process --> Config
    Debug --> Config
    Platform --> Config
    Config --> LoggerInit
```

**Sources**: [friTap/friTap.py:235-287](), [friTap/ssl_logger.py:46-154]()

## Option Reference

### Target Specification

| Option | Type | Description |
|--------|------|-------------|
| `<executable/app name/pid>` | positional | Target process name, PID, or mobile package name |
| `-m, --mobile [DEVICE_ID]` | optional | Enable mobile mode. Optional device ID for multiple devices |
| `-s, --spawn` | flag | Spawn new process instead of attaching to existing |
| `-H, --host IP:PORT` | string | Connect to remote Frida server at specified address |

**Example Target Specifications**:
```bash
fritap firefox                              # Attach to running Firefox
fritap -s firefox                          # Spawn new Firefox instance
fritap -m com.example.app                  # Android/iOS app
fritap -m emulator-5554 com.example.app   # Specific Android device
fritap -H 192.168.1.100:27042 -m app      # Remote Frida server
```

**Sources**: [friTap/friTap.py:236-238](), [friTap/friTap.py:255-256](), [friTap/friTap.py:270]()

### Output Options

| Option | Argument | Description |
|--------|----------|-------------|
| `-k, --keylog` | `<path>` | Save TLS master secrets in NSS Key Log format |
| `-p, --pcap` | `<path>` | Save decrypted traffic to PCAP file |
| `-j, --json` | `<path>` | Save session metadata and statistics as JSON |
| `-l, --live` | flag | Create named pipe at `/tmp/sharkfin` for live Wireshark analysis |

**Output File Formats**:

```bash
# Keylog format (NSS Key Log)
CLIENT_RANDOM 52345678... ABCDEF123456...
CLIENT_HANDSHAKE_TRAFFIC_SECRET 87654321... FEDCBA654321...

# PCAP format: Standard libpcap with reconstructed TCP/IP packets
# JSON format: Structured session data (see json_output property)
```

**Default Behavior**: Without `-p`, `-k`, or `-l`, decrypted traffic is printed to stdout with hexdump formatting (if `hexdump` module is available).

**Sources**: [friTap/friTap.py:249-254](), [friTap/ssl_logger.py:199-214]()

### Process Control Options

| Option | Description |
|--------|-------------|
| `--enable_spawn_gating` | Intercept newly spawned processes matching target name |
| `--spawn_gating_all` | Intercept ALL spawned processes (use with caution) |
| `--enable_child_gating` | Intercept child processes created via fork/clone |
| `-t, --timeout SECONDS` | Auto-resume process after specified timeout |

**Process Gating Flow**:

```mermaid
graph TB
    Target["Target Process"]
    SpawnGating["--enable_spawn_gating"]
    ChildGating["--enable_child_gating"]
    GatingAll["--spawn_gating_all"]
    
    Target --> Spawn1["Spawns: child_process"]
    Target --> Fork1["Forks: worker_1"]
    Target --> Fork2["Forks: worker_2"]
    
    SpawnGating -.->|"Hooks if name matches"| Spawn1
    ChildGating -.->|"Always hooks"| Fork1
    ChildGating -.->|"Always hooks"| Fork2
    
    SystemSpawn["Other System Spawns"]
    GatingAll -.->|"Hooks everything"| SystemSpawn
    
    style GatingAll fill:#ffcccc
```

**Use Cases**:
- `--enable_spawn_gating`: Chrome renderer processes, Android app services
- `--enable_child_gating`: Multi-process applications using fork
- `--spawn_gating_all`: System-wide analysis (high overhead)

**Sources**: [friTap/friTap.py:264-269](), [friTap/ssl_logger.py:582-603]()

### Hooking Configuration Options

| Option | Argument | Description |
|--------|----------|-------------|
| `--patterns` | `<pattern.json>` | Byte pattern file for symbol-less libraries |
| `--offsets` | `<offsets.json>` | Manual function offset/address configuration |
| `-c, --custom_script` | `<script.js>` | Custom Frida script to execute before friTap hooks |

**Pattern File Structure**:
```json
{
  "modules": {
    "libflutter.so": {
      "android": {
        "arm64": {
          "Dump-Keys": {
            "primary": "FF 83 01 D1 F6 1B 00 F9 ...",
            "fallback": "FF 43 02 D1 FD 7B 05 A9 ..."
          }
        }
      }
    }
  }
}
```

**Offset File Structure**:
```json
{
  "openssl": {
    "SSL_read": {
      "address": "0x15b4",
      "absolute": false
    }
  },
  "sockets": {
    "getpeername": {
      "address": "0x572115b4",
      "absolute": true
    }
  }
}
```

**Hooking Strategy Selection**:

```mermaid
graph TD
    Start["Library Detected"]
    CheckSymbols{"Symbols<br/>available?"}
    CheckPatterns{"Patterns<br/>provided?"}
    CheckOffsets{"Offsets<br/>provided?"}
    
    SymbolHook["Symbol-Based Hooking<br/>Module.getExportByName()"]
    PatternHook["Pattern-Based Hooking<br/>Memory.scan()"]
    OffsetHook["Offset-Based Hooking<br/>Base + Offset"]
    Fallback["Fallback to Default"]
    
    Start --> CheckSymbols
    CheckSymbols -->|Yes| SymbolHook
    CheckSymbols -->|No| CheckPatterns
    CheckPatterns -->|Yes| PatternHook
    CheckPatterns -->|No| CheckOffsets
    CheckOffsets -->|Yes| OffsetHook
    CheckOffsets -->|No| Fallback
```

**Sources**: [friTap/friTap.py:272-275](), [friTap/ssl_logger.py:184-197](), [offsets_example.json:1-55]()

### Debug and Verbosity Options

| Option | Description |
|--------|-------------|
| `-v, --verbose` | Show detailed SSL traffic and session information |
| `-do, --debugoutput` | Enable debug output without Chrome Inspector |
| `-d, --debug` | Full debug mode with Chrome Inspector for script debugging |
| `-ll, --list-libraries` | List loaded libraries and exit (no logging) |

**Debug Output Levels**:

```mermaid
graph LR
    Default["Default Output"]
    Verbose["-v verbose"]
    DebugOut["-do debugoutput"]
    FullDebug["-d debug"]
    
    Default -->|"Basic messages"| Verbose
    Verbose -->|"+ Traffic dumps<br/>+ Session details"| DebugOut
    DebugOut -->|"+ Agent logs<br/>+ File/line info"| FullDebug
    FullDebug -->|"+ Chrome Inspector<br/>+ Script debugging"| Inspector["Chrome DevTools"]
```

**Library Inspection Output**:
```bash
fritap --list-libraries firefox

=== [ Loaded Libraries ] ===
- libssl.so.3 @ 0x7ffff7800000 (1048576 bytes)

=== [ Libraries with TLS/SSL-related exports ] ===
- libssl.so.3 (142 TLS/SSL exports)
  * SSL_read @ 0x7ffff7801234
  * SSL_write @ 0x7ffff7801567
```

**Sources**: [friTap/friTap.py:241-245](), [friTap/friTap.py:282-283](), [friTap/friTap.py:329-354]()

### Mobile-Specific Options

| Option | Description |
|--------|-------------|
| `-ar, --anti_root` | Bypass Android root detection mechanisms |
| `-ed, --enable_default_fd` | Use fallback socket info (127.0.0.1:1234-2345) when FD lookup fails |
| `-f, --full_capture` | Full packet capture via tcpdump integration |

**Mobile Analysis Flow**:

```mermaid
graph TB
    MobileFlag["-m mobile"]
    DeviceCheck{"Device<br/>connected?"}
    FridaServer{"frida-server<br/>running?"}
    RootCheck{"Root<br/>detection?"}
    AntiRoot["-ar anti_root"]
    
    AppTarget["Target App"]
    JavaHooks["Java Layer Hooks"]
    NativeHooks["Native Library Hooks"]
    
    MobileFlag --> DeviceCheck
    DeviceCheck -->|No| Error1["Connection Error"]
    DeviceCheck -->|Yes| FridaServer
    FridaServer -->|No| Error2["Server Not Running"]
    FridaServer -->|Yes| AppTarget
    
    AppTarget --> RootCheck
    RootCheck -->|Detected| AntiRoot
    AntiRoot --> JavaHooks
    RootCheck -->|Not Detected| JavaHooks
    
    JavaHooks --> NativeHooks
```

**Sources**: [friTap/friTap.py:245-247](), [friTap/ssl_logger.py:68-69]()

### Platform-Specific Options

| Option | Platform | Description |
|--------|----------|-------------|
| `-nl, --no-lsass` | Windows | Skip LSASS hooking for Schannel key extraction |
| `-H, --host` | All | Remote Frida server connection |
| `-env, --environment` | Desktop | JSON file with environment variables for spawn |

**Windows LSASS Hooking Architecture**:

```mermaid
graph TB
    MainTarget["Target Application"]
    Schannel["Schannel/SSPI"]
    LSASS["lsass.exe Process"]
    
    NoLsass["--no-lsass flag"]
    LsassHook["hook_lsass()"]
    LsassManager["LsassHookManager"]
    LsassLogger["SSL_Logger for LSASS"]
    
    MainTarget --> Schannel
    Schannel -.->|"Key isolation"| LSASS
    
    NoLsass -.->|"Skips"| LsassHook
    LsassHook --> LsassManager
    LsassManager --> LsassLogger
    LsassLogger -.->|"Hooks ncrypt.dll"| LSASS
```

By default on Windows, friTap hooks both the target application AND `lsass.exe` because Schannel's key isolation architecture stores all TLS secrets in LSASS. Use `--no-lsass` to skip LSASS hooking when analyzing applications using OpenSSL instead of Schannel.

**Sources**: [friTap/friTap.py:284-286](), [friTap/friTap.py:31-157](), [friTap/friTap.py:313-327]()

### Advanced Options

| Option | Description |
|--------|-------------|
| `-sot, --socket_tracing [PATH]` | Trace all sockets and generate Wireshark display filters |
| `-exp, --experimental` | Enable experimental features (e.g., Wine support) |
| `--payload_modification` | Enable payload modification (can crash applications) |

**Socket Tracing Output**:
```bash
fritap -sot socket_trace.txt -k keys.log firefox

# Generates Wireshark display filter:
(ip.src == 192.168.1.100 && ip.dst == 93.184.216.34) || 
(ip.src == 93.184.216.34 && ip.dst == 192.168.1.100)
```

**Sources**: [friTap/friTap.py:257-259](), [friTap/friTap.py:276-279]()

## Complete Option Mapping

### CLI Arguments to SSL_Logger Parameters

```mermaid
graph LR
    subgraph "CLI Arguments (friTap.py)"
        exec["exec"]
        pcap["-p pcap"]
        verbose["-v verbose"]
        spawn["-s spawn"]
        keylog["-k keylog"]
        spawn_gating["--enable_spawn_gating"]
        mobile["-m mobile"]
        live["-l live"]
        env["-env environment"]
        debug["-d debug"]
        full_cap["-f full_capture"]
        socket_trace["-sot socket_tracing"]
        host["-H host"]
        offsets["--offsets"]
        debug_out["-do debugoutput"]
        experimental["-exp experimental"]
        anti_root["-ar anti_root"]
        payload_mod["--payload_modification"]
        default_fd["-ed enable_default_fd"]
        patterns["--patterns"]
        custom_script["-c custom_script"]
        json_out["-j json"]
        timeout["-t timeout"]
    end
    
    subgraph "SSL_Logger.__init__()"
        app["app"]
        pcap_name["pcap_name"]
        verbose_p["verbose"]
        spawn_p["spawn"]
        keylog_p["keylog"]
        enable_spawn_gating_p["enable_spawn_gating"]
        mobile_p["mobile"]
        live_p["live"]
        environment_file_p["environment_file"]
        debug_mode_p["debug_mode"]
        full_capture_p["full_capture"]
        socket_trace_p["socket_trace"]
        host_p["host"]
        offsets_p["offsets"]
        debug_output_p["debug_output"]
        experimental_p["experimental"]
        anti_root_p["anti_root"]
        payload_modification_p["payload_modification"]
        enable_default_fd_p["enable_default_fd"]
        patterns_p["patterns"]
        custom_hook_script_p["custom_hook_script"]
        json_output_p["json_output"]
        timeout_p["timeout"]
    end
    
    exec --> app
    pcap --> pcap_name
    verbose --> verbose_p
    spawn --> spawn_p
    keylog --> keylog_p
    spawn_gating --> enable_spawn_gating_p
    mobile --> mobile_p
    live --> live_p
    env --> environment_file_p
    debug --> debug_mode_p
    full_cap --> full_capture_p
    socket_trace --> socket_trace_p
    host --> host_p
    offsets --> offsets_p
    debug_out --> debug_output_p
    experimental --> experimental_p
    anti_root --> anti_root_p
    payload_mod --> payload_modification_p
    default_fd --> enable_default_fd_p
    patterns --> patterns_p
    custom_script --> custom_hook_script_p
    json_out --> json_output_p
    timeout --> timeout_p
```

**Sources**: [friTap/friTap.py:368-369](), [friTap/ssl_logger.py:46-101]()

## Practical Command Examples

### Basic Usage Patterns

```bash
# Simple key extraction (desktop)
fritap -k keys.log firefox

# Key extraction + PCAP capture
fritap -k keys.log -p traffic.pcap curl https://example.com

# Verbose output to see traffic
fritap -v firefox

# Mobile app analysis
fritap -m -k keys.log com.instagram.android

# Spawn new process
fritap -s -k keys.log firefox
```

### Advanced Usage Patterns

```bash
# Pattern-based hooking for Flutter app
fritap -m --patterns flutter_patterns.json -k keys.log com.flutter.app

# Full capture with spawn gating (Chrome with renderers)
fritap --enable_spawn_gating -k keys.log -p full.pcap chrome

# Mobile with anti-root and default FD fallback
fritap -m -ar -ed -k keys.log com.banking.app

# Debug mode with custom script
fritap -do -v -c custom_hooks.js -k keys.log target_app

# Remote Frida server
fritap -H 192.168.1.100:27042 -m -k keys.log com.example.app
```

### Troubleshooting Commands

```bash
# List libraries to verify SSL library detection
fritap --list-libraries firefox

# Maximum debug output
fritap -do -v -k keys.log firefox 2>&1 | tee debug.log

# Pattern matching debug
fritap -do -v --patterns patterns.json -k keys.log target

# Test with known-working target
fritap -k test.log curl https://httpbin.org/get
```

**Sources**: [README.md:36-71](), [USAGE.md:19-65]()

## Exit Codes and Error Handling

### Exit Code Definitions

```mermaid
graph TD
    Success["Exit Code 0<br/>Success"]
    GeneralError["Exit Code 1<br/>General Error"]
    InvalidArgs["Exit Code 2<br/>Invalid Arguments"]
    FridaError["Frida-Specific Codes"]
    
    NormalEnd["Normal execution end"]
    Cleanup["Cleanup completed"]
    
    ArgError["Invalid argument combination"]
    FileError["Output file error"]
    
    TransportError["frida.TransportError"]
    PermissionError["frida.PermissionDeniedError"]
    ProcessNotFound["frida.ProcessNotFoundError"]
    
    NormalEnd --> Cleanup
    Cleanup --> Success
    
    ArgError --> InvalidArgs
    FileError --> GeneralError
    
    TransportError --> FridaError
    PermissionError --> FridaError
    ProcessNotFound --> FridaError
```

### Error Handling Flow

```mermaid
graph TB
    Start["cli() function"]
    TryBlock["Try Block"]
    ParseArgs["Parse Arguments"]
    Validate["Validation Checks"]
    CreateLogger["SSL_Logger instance"]
    StartSession["start_fritap_session()"]
    
    KeyboardInt["KeyboardInterrupt"]
    FridaErr["Frida Exceptions"]
    GeneralExc["General Exception"]
    
    Cleanup["Cleanup:<br/>pcap_cleanup()<br/>cleanup()"]
    Exit["Exit"]
    
    Start --> TryBlock
    TryBlock --> ParseArgs
    ParseArgs --> Validate
    Validate --> CreateLogger
    CreateLogger --> StartSession
    
    StartSession -.->|Ctrl+C| KeyboardInt
    StartSession -.->|Frida error| FridaErr
    StartSession -.->|Other| GeneralExc
    
    KeyboardInt --> Cleanup
    FridaErr --> Cleanup
    GeneralExc --> Cleanup
    Cleanup --> Exit
```

**Exception Types Handled**:

| Exception | Cause | Exit Behavior |
|-----------|-------|---------------|
| `KeyboardInterrupt` | User pressed Ctrl+C | Clean shutdown, exit code 0 |
| `frida.TransportError` | Cannot connect to frida-server | Error message, cleanup |
| `frida.PermissionDeniedError` | Insufficient privileges | Error message, cleanup |
| `frida.ProcessNotFoundError` | Target process not found | Error message, cleanup |
| `frida.InvalidArgumentError` | Invalid Frida arguments | Error message with hint |
| `FridaBasedException` | AndroidFridaManager errors | Error message, cleanup |

**Sources**: [friTap/friTap.py:378-456]()

## Validation Rules

### Argument Validation Logic

```python
# Full capture requires PCAP output
if parsed.full_capture and parsed.pcap is None:
    parser.error("--full_capture requires -p to set the pcap name")

# Full capture without keylog warning
if parsed.full_capture and parsed.keylog is None:
    logger.warning("Are you sure you want to proceed without recording the key material (-k <keys.log>)?")
    logger.warning("Without the key material, you have a complete network record, but no way to view the contents of the TLS traffic.")
    input()  # Wait for user confirmation
```

**Validation Checks**:

| Check | Condition | Action |
|-------|-----------|--------|
| Full capture without PCAP | `--full_capture` without `-p` | `parser.error()` - abort |
| Full capture without keys | `--full_capture` without `-k` | Warning + prompt for confirmation |
| Library list mode | `--list-libraries` specified | Skip normal execution, list libraries, exit |

**Sources**: [friTap/friTap.py:356-364]()

## Signal Handling

### Signal Handler Installation

```mermaid
graph TB
    InstallHandler["install_signal_handler()"]
    SigInt["SIGINT (Ctrl+C)"]
    SigTerm["SIGTERM"]
    
    Handler["Signal Handler"]
    SetRunning["self.running = False"]
    FinishFriTap["finish_fritap()"]
    Detach["Detach from process"]
    Cleanup["Cleanup resources"]
    
    InstallHandler -.->|Registers| SigInt
    InstallHandler -.->|Registers| SigTerm
    
    SigInt --> Handler
    SigTerm --> Handler
    
    Handler --> SetRunning
    SetRunning --> FinishFriTap
    FinishFriTap --> Detach
    Detach --> Cleanup
```

**Cleanup Sequence**:
1. Set `running` flag to `False`
2. Call `finish_fritap()` to stop session
3. Detach from target process
4. Close output files (PCAP, keylog, JSON)
5. Clean up temporary files (named pipes, etc.)
6. On Windows: Stop LSASS hook if running

**Sources**: [friTap/ssl_logger.py:615-635](), [friTap/friTap.py:122-152]()

## Configuration Precedence

### Option Priority Order

1. **Command-line arguments** (highest priority)
2. **Environment variables** (via `-env` file)
3. **Default values** in argument parser
4. **Internal defaults** in `SSL_Logger.__init__()`

```mermaid
graph TB
    CLI["Command Line Args"]
    EnvFile["Environment File<br/>(-env flag)"]
    ArgDefaults["ArgParser Defaults"]
    LoggerDefaults["SSL_Logger Defaults"]
    
    FinalConfig["Final Configuration"]
    
    CLI -->|Override| EnvFile
    EnvFile -->|Override| ArgDefaults
    ArgDefaults -->|Override| LoggerDefaults
    LoggerDefaults --> FinalConfig
```

**Example Configuration Merge**:
```bash
# Default: verbose=False
# ArgParser: verbose=False (no CLI flag)
# Final: verbose=False

# With CLI flag
fritap -v firefox
# Final: verbose=True
```

**Sources**: [friTap/friTap.py:235-288](), [friTap/ssl_logger.py:46-154]()

## Platform-Specific Behavior

### Platform Detection and Options

```mermaid
graph TD
    Start["Parse Arguments"]
    WinCheck{"Windows<br/>platform?"}
    MobileCheck{"Mobile<br/>flag?"}
    NoLsassCheck{"--no-lsass<br/>flag?"}
    
    LsassHook["Install LSASS Hook"]
    SkipLsass["Skip LSASS Hook"]
    RegularHook["Regular Hooking Only"]
    
    Start --> WinCheck
    WinCheck -->|Yes| MobileCheck
    WinCheck -->|No| RegularHook
    
    MobileCheck -->|Yes| RegularHook
    MobileCheck -->|No| NoLsassCheck
    
    NoLsassCheck -->|Yes| SkipLsass
    NoLsassCheck -->|No| LsassHook
```

**Platform-Specific Default Behaviors**:

| Platform | Default Behavior | Special Flags |
|----------|------------------|---------------|
| Windows (Desktop) | Hooks target + LSASS | `--no-lsass` to skip LSASS |
| Windows (Mobile) | Normal mobile hooking | N/A |
| Linux/macOS | Standard hooking | N/A |
| Android | Requires frida-server | `-ar` for anti-root |
| iOS | Requires jailbreak + frida-server | No jailbreak bypass flag |

**Sources**: [friTap/friTap.py:313-327]()

## Summary Tables

### Complete Option Reference

| Option | Short | Argument | Default | Category |
|--------|-------|----------|---------|----------|
| `--mobile` | `-m` | Optional device ID | `False` | Target |
| `--host` | `-H` | IP:PORT | `False` | Target |
| `--spawn` | `-s` | - | `False` | Process Control |
| `--keylog` | `-k` | File path | `None` | Output |
| `--pcap` | `-p` | File path | `None` | Output |
| `--json` | `-j` | File path | `None` | Output |
| `--live` | `-l` | - | `False` | Output |
| `--verbose` | `-v` | - | `False` | Debug |
| `--debugoutput` | `-do` | - | `False` | Debug |
| `--debug` | `-d` | - | `False` | Debug |
| `--list-libraries` | `-ll` | - | `False` | Debug |
| `--patterns` | - | JSON path | `None` | Hooking |
| `--offsets` | - | JSON path | `None` | Hooking |
| `--custom_script` | `-c` | JS path | `None` | Hooking |
| `--enable_spawn_gating` | - | - | `False` | Process Control |
| `--spawn_gating_all` | - | - | `False` | Process Control |
| `--enable_child_gating` | - | - | `False` | Process Control |
| `--anti_root` | `-ar` | - | `False` | Mobile |
| `--enable_default_fd` | `-ed` | - | `False` | Network |
| `--full_capture` | `-f` | - | `False` | Network |
| `--socket_tracing` | `-sot` | Optional path | `False` | Network |
| `--no-lsass` | `-nl` | - | `False` | Windows |
| `--environment` | `-env` | JSON path | `None` | Process Control |
| `--experimental` | `-exp` | - | `False` | Advanced |
| `--payload_modification` | - | - | `False` | Advanced |
| `--timeout` | `-t` | Seconds | `None` | Process Control |
| `--version` | - | - | N/A | Info |

**Sources**: [friTap/friTap.py:235-287]()

---

# Page: Output Formats

# Output Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [friTap/_ssl_log.js](friTap/_ssl_log.js)
- [friTap/about.py](friTap/about.py)
- [friTap/android.py](friTap/android.py)
- [friTap/friTap.py](friTap/friTap.py)
- [friTap/fritap_utility.py](friTap/fritap_utility.py)
- [friTap/pcap.py](friTap/pcap.py)
- [friTap/ssl_logger.py](friTap/ssl_logger.py)
- [package.json](package.json)

</details>



This page documents the various output formats that friTap produces when intercepting and logging SSL/TLS traffic. friTap provides multiple output formats to support different analysis workflows and integration with tools like Wireshark, tcpdump, and custom analysis scripts.

For information about command-line options that control these outputs, see [Command-Line Interface Reference](#8). For integration with analysis tools, see the relevant sections below.

---

## Overview

friTap generates the following output formats:

| Format | Purpose | File Extension | CLI Flag | Key Features |
|--------|---------|----------------|----------|--------------|
| **NSS Key Log** | TLS key material for decryption | `.log`, `.keys` | `-k`, `--keylog` | Standard format compatible with Wireshark/browsers |
| **PCAP (Plaintext)** | Decrypted TLS payload packets | `.pcap` | `-p`, `--pcap` | Contains only decrypted application data |
| **PCAP (Full Capture)** | Complete network traffic | `.pcap` | `-p` + `--full_capture` | All packets including encrypted traffic |
| **JSON Metadata** | Session and connection metadata | `.json` | `-j`, `--json` | Structured data for automated analysis |
| **Console Output** | Real-time logging to terminal | N/A | `-v`, `--verbose` | Human-readable status and data |
| **Named Pipe** | Live Wireshark integration | `/tmp/sharkfin` | `-l`, `--live` | Stream packets directly to Wireshark |
| **Socket Trace** | Connection filtering data | Text/File | `-sot`, `--socket_tracing` | Wireshark display filters |

```mermaid
graph TB
    subgraph "friTap Data Flow"
        Agent[Frida Agent<br/>agent/ssl_log.ts]
        Handler[on_fritap_message<br/>ssl_logger.py]
    end
    
    subgraph "Output Writers"
        KeylogWriter[Keylog Writer<br/>ssl_logger.py:530-534]
        PCAPWriter[PCAP Writer<br/>pcap.py:254-374]
        JSONWriter[JSON Writer<br/>ssl_logger.py:451-518]
        ConsoleWriter[Console Logger<br/>ssl_logger.py:434-501]
    end
    
    subgraph "Output Files"
        KeylogFile[keys.log<br/>NSS Key Log Format]
        PCAPFile[traffic.pcap<br/>Plaintext or Full]
        JSONFile[metadata.json<br/>Session Data]
        LivePipe[/tmp/sharkfin<br/>Named Pipe]
        Console[Terminal Output]
    end
    
    Agent -->|Message<br/>payload + data| Handler
    
    Handler -->|contentType: keylog| KeylogWriter
    Handler -->|contentType: datalog| PCAPWriter
    Handler -->|All events| JSONWriter
    Handler -->|Verbose mode| ConsoleWriter
    
    KeylogWriter --> KeylogFile
    PCAPWriter --> PCAPFile
    PCAPWriter --> LivePipe
    JSONWriter --> JSONFile
    ConsoleWriter --> Console
```

**Sources:** [friTap/ssl_logger.py:381-560](), [friTap/pcap.py:1-474](), [README.md:20-30]()

---

## NSS Key Log Format

The NSS Key Log format is the industry-standard format for logging TLS key material, compatible with Wireshark, Firefox, Chrome, and other tools that decrypt TLS traffic.

### Format Specification

Each line in the keylog file contains space-separated values in one of these formats:

```
CLIENT_RANDOM <64 hex digits> <96 hex digits>
RSA <128 hex digits> <96 hex digits>
CLIENT_EARLY_TRAFFIC_SECRET <64 hex digits> <64 hex digits>
CLIENT_HANDSHAKE_TRAFFIC_SECRET <64 hex digits> <64 hex digits>
SERVER_HANDSHAKE_TRAFFIC_SECRET <64 hex digits> <64 hex digits>
CLIENT_TRAFFIC_SECRET_0 <64 hex digits> <64 hex digits>
SERVER_TRAFFIC_SECRET_0 <64 hex digits> <64 hex digits>
EXPORTER_SECRET <64 hex digits> <64 hex digits>
```

### Key Extraction Flow

```mermaid
graph LR
    subgraph "Target Application"
        KeyGen[Key Generation<br/>SSL_CTX_keylog_callback<br/>ssl_log_secret]
    end
    
    subgraph "Frida Hooks"
        KeyHook[Key Callback Hook<br/>SSL_CTX_set_keylog_callback]
        DirectHook[Direct Key Hook<br/>ssl_log_secret]
    end
    
    subgraph "Message Creation"
        KeylogMsg[Keylog Message<br/>contentType: keylog<br/>payload.keylog]
    end
    
    subgraph "Python Handler"
        MsgHandler[on_fritap_message<br/>ssl_logger.py:530-534]
        Dedup[Deduplication<br/>keydump_Set]
    end
    
    subgraph "Output"
        FileWrite[File Write<br/>keylog_file.write]
        FileFlush[Flush<br/>keylog_file.flush]
    end
    
    KeyGen --> KeyHook
    KeyGen --> DirectHook
    KeyHook --> KeylogMsg
    DirectHook --> KeylogMsg
    KeylogMsg --> MsgHandler
    MsgHandler --> Dedup
    Dedup -->|New key| FileWrite
    FileWrite --> FileFlush
```

### Implementation Details

The keylog writer is implemented in [friTap/ssl_logger.py:530-534]():

```python
if self.keylog and payload["contentType"] == "keylog":
    if payload["keylog"] not in self.keydump_Set:
        self.keylog_file.write(payload["keylog"] + "\n")
        self.keylog_file.flush()
        self.keydump_Set.add(payload["keylog"])
```

**Key Features:**
- **Deduplication**: Uses `keydump_Set` to prevent duplicate key entries
- **Immediate flushing**: Calls `flush()` after each write for real-time availability
- **Newline-terminated**: Each key entry ends with `\n`
- **Verbose logging**: Optionally prints keys to console in verbose mode [friTap/ssl_logger.py:445-449]()

### Usage Examples

**Basic key extraction:**
```bash
fritap -k keys.log -m com.example.app
```

**With PCAP for complete analysis:**
```bash
fritap -k keys.log -p traffic.pcap -m com.example.app
```

**Full capture + keys (recommended for encrypted traffic):**
```bash
fritap -k keys.log --full_capture -p complete.pcap -m com.example.app
```

### Wireshark Integration

To decrypt traffic in Wireshark using the keylog:

1. Open Wireshark preferences: **Edit → Preferences → Protocols → TLS**
2. Set **(Pre)-Master-Secret log filename** to your keylog file path
3. Wireshark automatically decrypts matching TLS sessions
4. Decrypted data appears in "Decrypted TLS" layer

**Sources:** [friTap/ssl_logger.py:530-534](), [friTap/ssl_logger.py:445-449](), [friTap/ssl_logger.py:115](), [README.md:24]()

---

## PCAP Format

friTap generates PCAP (Packet Capture) files in two modes: **plaintext-only** and **full capture**.

### Plaintext PCAP Mode

In plaintext mode, friTap constructs synthetic IP/TCP packets containing only the decrypted TLS payload, without capturing actual network traffic.

#### PCAP Structure

```mermaid
graph TB
    subgraph "PCAP File Structure"
        Header[PCAP Global Header<br/>pcap.py:236-246]
        
        subgraph "Packet Records"
            PktHdr1[Packet Header<br/>Timestamp, Length]
            IPHdr1[IP Header<br/>IPv4 or IPv6]
            TCPHdr1[TCP Header<br/>Synthetic Seq/Ack]
            Payload1[Decrypted Payload<br/>Application Data]
            
            PktHdr2[Packet Header]
            IPHdr2[IP Header]
            TCPHdr2[TCP Header]
            Payload2[Decrypted Payload]
        end
    end
    
    Header --> PktHdr1
    PktHdr1 --> IPHdr1
    IPHdr1 --> TCPHdr1
    TCPHdr1 --> Payload1
    Payload1 --> PktHdr2
    PktHdr2 --> IPHdr2
```

#### PCAP Header Format

The PCAP global header is written by [friTap/pcap.py:236-246]():

| Field | Size | Value | Description |
|-------|------|-------|-------------|
| Magic Number | 4 bytes | `0xa1b2c3d4` | PCAP file identifier |
| Major Version | 2 bytes | `2` | PCAP format version |
| Minor Version | 2 bytes | `4` | PCAP format version |
| GMT Offset | 4 bytes | `time.timezone` | Timezone correction |
| Timestamp Accuracy | 4 bytes | `0` | Timestamp precision |
| Snapshot Length | 4 bytes | `65535` | Max packet length |
| Link Type | 4 bytes | `101` | LINKTYPE_RAW (IP packets) |

#### Packet Construction

For each intercepted SSL_read/SSL_write call, friTap constructs a packet with:

**IPv4 Packet** [friTap/pcap.py:288-328]():
- **PCAP Record Header**: Timestamp (seconds + microseconds), captured length, actual length
- **IPv4 Header**: Version (4), header length (20 bytes), total length, protocol (TCP=6)
- **TCP Header**: Source/dest ports, sequence/ack numbers, flags (PSH+ACK), window size
- **Payload**: Decrypted application data

**IPv6 Packet** [friTap/pcap.py:330-365]():
- Similar structure with IPv6 header (40 bytes instead of 20)
- Source/dest addresses as 16-byte values

#### Session Management

friTap maintains TCP state using `ssl_sessions` dictionary [friTap/pcap.py:78]():

```python
ssl_sessions[unique_key] = (client_sent_bytes, server_sent_bytes)
```

**Sequence Number Tracking:**
- Each unique connection gets random initial sequence/acknowledgment numbers
- Sequence numbers increment by payload length for each packet
- Ensures Wireshark can reassemble streams correctly

**Session Key Format** [friTap/pcap.py:271-275]():
```python
# For SSL_read: src_addr + src_port + dst_addr + dst_port
# For SSL_write: dst_addr + dst_port + src_addr + src_port
session_unique_key = str(src_addr) + str(src_port) + str(dst_addr) + str(dst_port)
```

**Sources:** [friTap/pcap.py:236-374](), [friTap/pcap.py:61-92]()

---

### Full Capture Mode

Full capture mode records all network traffic from the target application, not just decrypted payloads. This is useful when the SSL/TLS library only supports key extraction (not payload interception).

#### Architecture

```mermaid
graph TB
    subgraph "Target Application"
        App[Application<br/>Network Activity]
    end
    
    subgraph "Capture Methods"
        LocalCapture[Local Capture<br/>Scapy L2listen<br/>pcap.py:156-183]
        AndroidCapture[Android Capture<br/>tcpdump via ADB<br/>pcap.py:219-226]
    end
    
    subgraph "Capture Thread"
        Thread[FullCaptureThread<br/>pcap.py:100-232]
        PacketWriter[write_packet_to_pcap<br/>wrpcap append]
        StopFilter[stop_capture_thread<br/>Event-based]
    end
    
    subgraph "Post-Processing"
        Filter[BPF Filter Generation<br/>pcap.py:377-406]
        Reduction[Traffic Reduction<br/>pcap.py:412-456]
    end
    
    subgraph "Output"
        TempPCAP[_traffic.pcap<br/>All Traffic]
        FinalPCAP[traffic.pcap<br/>Filtered Traffic]
    end
    
    App --> LocalCapture
    App --> AndroidCapture
    
    LocalCapture --> Thread
    AndroidCapture --> Thread
    
    Thread --> PacketWriter
    PacketWriter --> TempPCAP
    
    TempPCAP --> Filter
    Filter --> Reduction
    Reduction --> FinalPCAP
    
    StopFilter -.->|Controls| Thread
```

#### Local Capture (Linux/macOS/Windows)

Uses Scapy's L2listen to capture packets [friTap/pcap.py:156-183]():

```python
self.socket = conf.L2listen(type=ETH_P_ALL)
sniff(
    opened_socket=self.socket,
    prn=self.write_packet_to_pcap,
    stop_filter=self.stop_capture_thread
)
```

**Requirements:**
- Root/administrator privileges
- Access to `/dev/bpf` (macOS) or raw sockets (Linux)
- Scapy library installed

#### Android Capture

Deploys platform-specific tcpdump binary [friTap/pcap.py:219-226](), [friTap/android.py:188-196]():

**tcpdump Command:**
```bash
tcpdump -U -i any -s 0 -w /data/local/tmp/_capture.pcap \
  "not (tcp port 5555 or tcp port 27042)"
```

**Flags:**
- `-U`: Packet-buffered output (real-time)
- `-i any`: Capture on all interfaces
- `-s 0`: Capture full packets (no truncation)
- `-w`: Output file path
- Filter excludes ADB (5555) and frida-server (27042) ports

**tcpdump Binary Selection** [friTap/android.py:16-21]():

| Architecture | Binary | Detection Method |
|--------------|--------|------------------|
| ARM64 | `tcpdump_arm64_android` | `frida_device.query_system_parameters()['arch']` |
| ARM32 | `tcpdump_arm32_android` | Device architecture query |
| x86 | `tcpdump_x86_android` | Device architecture query |
| x86_64 | `tcpdump_x86_64_android` | Device architecture query |

#### Traffic Filtering

After capture, friTap can filter the PCAP to include only application traffic using BPF filters [friTap/pcap.py:412-456]():

**Filter Generation Process:**
1. Collect socket information from traced connections
2. Generate BPF filter for each unique source/destination pair
3. Apply filter using Scapy's `sniff(offline=..., filter=...)`
4. Write filtered packets to final PCAP

**BPF Filter Format** [friTap/pcap.py:470-473]():
```
(src host 192.168.1.100 and dst host 93.184.216.34) or
(src host 192.168.1.100 and dst host 93.184.216.35) or ...
```

**Wireshark Display Filter Format** [friTap/pcap.py:465-466]():
```
ip.src == 192.168.1.100 and ip.dst == 93.184.216.34
```

#### Usage Examples

**Full capture with key extraction:**
```bash
fritap -m --full_capture -p full.pcap -k keys.log com.example.app
```

**Android full capture:**
```bash
# Automatically installs tcpdump if not present
fritap -m --full_capture -p android_full.pcap com.android.app
```

**Sources:** [friTap/pcap.py:96-233](), [friTap/pcap.py:412-474](), [friTap/android.py:188-226]()

---

## JSON Metadata Format

friTap can export structured session metadata in JSON format, useful for automated analysis and integration with other tools.

### JSON Schema

The JSON output follows this structure, defined in [friTap/ssl_logger.py:119-141]():

```mermaid
graph TB
    subgraph "JSON Document Root"
        Root[session_data]
    end
    
    subgraph "Top-Level Fields"
        Version[friTap_version]
        SessionInfo[session_info]
        SSLSessions[ssl_sessions]
        Connections[connections]
        KeyExtractions[key_extractions]
        Errors[errors]
        Stats[statistics]
    end
    
    subgraph "session_info"
        StartTime[start_time]
        TargetApp[target_app]
        Mobile[mobile]
        Spawn[spawn]
        Verbose[verbose]
    end
    
    subgraph "connections Array"
        Conn1[Connection Entry]
        Conn2[Connection Entry]
        ConnN[...]
    end
    
    subgraph "Connection Entry"
        Timestamp[timestamp]
        Function[function]
        SSLSession[ssl_session_id]
        SrcAddr[src_addr]
        SrcPort[src_port]
        DstAddr[dst_addr]
        DstPort[dst_port]
        DataLen[data_length]
    end
    
    Root --> Version
    Root --> SessionInfo
    Root --> SSLSessions
    Root --> Connections
    Root --> KeyExtractions
    Root --> Errors
    Root --> Stats
    
    SessionInfo --> StartTime
    SessionInfo --> TargetApp
    SessionInfo --> Mobile
    
    Connections --> Conn1
    Connections --> Conn2
    Connections --> ConnN
    
    Conn1 --> Timestamp
    Conn1 --> Function
    Conn1 --> SSLSession
    Conn1 --> SrcAddr
```

### Complete JSON Example

```json
{
  "friTap_version": "1.4.1.5",
  "session_info": {
    "start_time": "2024-01-15T14:30:00.123456+00:00",
    "target_app": "com.example.app",
    "mobile": true,
    "spawn": false,
    "verbose": true,
    "live": false,
    "debug": false
  },
  "ssl_sessions": [],
  "connections": [
    {
      "timestamp": "2024-01-15T14:30:05.789012+00:00",
      "function": "SSL_read",
      "ssl_session_id": "0x7f8a4c001234",
      "src_addr": "93.184.216.34",
      "src_port": 443,
      "dst_addr": "192.168.1.100",
      "dst_port": 54321,
      "ss_family": "AF_INET",
      "data_length": 1024
    },
    {
      "timestamp": "2024-01-15T14:30:06.123456+00:00",
      "function": "SSL_write",
      "ssl_session_id": "0x7f8a4c001234",
      "src_addr": "192.168.1.100",
      "src_port": 54321,
      "dst_addr": "93.184.216.34",
      "dst_port": 443,
      "ss_family": "AF_INET",
      "data_length": 256
    }
  ],
  "key_extractions": [
    {
      "timestamp": "2024-01-15T14:30:05.500000+00:00",
      "type": "key_extraction",
      "key_data": "CLIENT_RANDOM 1234567890abcdef... master_secret..."
    }
  ],
  "errors": [
    {
      "timestamp": "2024-01-15T14:30:10.000000+00:00",
      "type": "frida_script_error",
      "description": "Failed to hook function",
      "file": "ssl_log.js",
      "line": 1234,
      "column": 56,
      "stack": "Error: Unable to find function\n  at ..."
    }
  ],
  "statistics": {
    "total_sessions": 1,
    "total_connections": 2,
    "total_bytes_captured": 1280,
    "libraries_detected": ["OpenSSL 1.1.1", "BoringSSL"]
  }
}
```

### Data Collection Points

JSON data is collected at multiple points in [friTap/ssl_logger.py]():

**Connection Logging** [friTap/ssl_logger.py:503-518]():
```python
connection_entry = {
    "timestamp": datetime.now(timezone.utc).isoformat(),
    "function": payload["function"],
    "ssl_session_id": payload.get("ssl_session_id"),
    "src_addr": src_addr,
    "src_port": payload["src_port"],
    "dst_addr": dst_addr,
    "dst_port": payload["dst_port"],
    "ss_family": payload["ss_family"],
    "data_length": len(data) if data else 0
}
self.session_data["connections"].append(connection_entry)
```

**Key Extraction Logging** [friTap/ssl_logger.py:451-458]():
```python
key_entry = {
    "timestamp": datetime.now(timezone.utc).isoformat(),
    "type": "key_extraction",
    "key_data": payload["keylog"]
}
self.session_data["key_extractions"].append(key_entry)
```

**Error Logging** [friTap/ssl_logger.py:337-346]():
```python
error_entry = {
    "timestamp": datetime.now(timezone.utc).isoformat(),
    "type": "frida_script_error",
    "description": error_msg,
    "file": file,
    "line": line,
    "column": column,
    "stack": stack
}
self.session_data["errors"].append(error_entry)
```

### JSON File Writing

The JSON file is written at session end using the `_log_session_end()` method (implementation varies but follows the pattern of collecting session_data and writing to json_file).

**Usage:**
```bash
fritap -j session.json -m com.example.app
```

**Sources:** [friTap/ssl_logger.py:119-141](), [friTap/ssl_logger.py:202-204](), [friTap/ssl_logger.py:451-518]()

---

## Console Output

friTap provides real-time console output with multiple verbosity levels and color-coded logging.

### Logging Architecture

```mermaid
graph TB
    subgraph "Frida Agent Messages"
        ConsoleMsg[console payload<br/>contentType: console]
        ConsoleDevMsg[console_dev payload<br/>contentType: console_dev]
        DatalogMsg[datalog payload<br/>contentType: datalog]
        KeylogMsg[keylog payload<br/>contentType: keylog]
    end
    
    subgraph "Message Handler"
        Handler[on_fritap_message<br/>ssl_logger.py:381-560]
    end
    
    subgraph "Logging System"
        Logger[Python Logger<br/>logging.getLogger]
        Formatter[CustomFormatter<br/>fritap_utility.py:79-111]
        ColorDetect[Color Detection<br/>supports_color]
    end
    
    subgraph "Output Levels"
        Info[INFO Level<br/>Prefix: star]
        Debug[DEBUG Level<br/>Prefix: exclamation]
        Warning[WARNING Level<br/>Prefix: -]
        Error[ERROR Level<br/>Prefix: -]
    end
    
    subgraph "Console Output"
        Terminal[Terminal<br/>ANSI Colors]
    end
    
    ConsoleMsg --> Handler
    ConsoleDevMsg --> Handler
    DatalogMsg --> Handler
    KeylogMsg --> Handler
    
    Handler --> Logger
    Logger --> Formatter
    Formatter --> ColorDetect
    
    Formatter --> Info
    Formatter --> Debug
    Formatter --> Warning
    Formatter --> Error
    
    Info --> Terminal
    Debug --> Terminal
    Warning --> Terminal
    Error --> Terminal
```

### Console Message Types

**Standard Console Messages** [friTap/ssl_logger.py:433-437]():
- Prefixed with `[*]` or custom prefix from agent
- Always displayed (not debug-only)
- Examples: "Attached to process", "Library detected"

**Developer Console Messages** [friTap/ssl_logger.py:438-443]():
- Only shown with `--debug` or `--debugoutput` flags
- Contains detailed hooking information
- Prefixed with `[!]` in debug mode

**Data Traffic Logs** (Verbose Mode) [friTap/ssl_logger.py:462-501]():
- Shows function name, source/dest addresses and ports
- Includes hexdump of decrypted data (if hexdump module available)
- Format: `[SSL_read] 192.168.1.100:54321 --> 93.184.216.34:443`

**Key Extraction Logs** (Verbose Mode) [friTap/ssl_logger.py:445-449]():
- Displays extracted TLS keys
- Only shown once per unique key (deduplicated)
- Format: NSS Key Log format string

### Color-Coded Output

The `CustomFormatter` class [friTap/fritap_utility.py:79-111]() provides ANSI color coding:

| Log Level | Prefix | Color | ANSI Code |
|-----------|--------|-------|-----------|
| INFO | `[*]` | Green | `\x1b[32m` |
| DEBUG | `[!]` | Magenta | `\x1b[95m` |
| WARNING | `[-]` | Yellow | `\x1b[33m` |
| ERROR | `[-]` | Red | `\x1b[31m` |
| CRITICAL | `[-]` | Bright Red | `\x1b[31;1m` |

**Color Detection** [friTap/fritap_utility.py:68-76]():
- Checks if terminal supports ANSI colors (`isatty()`)
- Respects `NO_COLOR` environment variable
- Checks `TERM` environment variable

### Message Formatting

The `print_fritap_message()` method [friTap/ssl_logger.py:259-325]() handles structured messages from the Frida agent:

**Message Components:**
- **Timestamp**: ISO 8601 format with timezone
- **File/Line**: Source location in agent code
- **Function**: Function name where message originated
- **Level**: Logging level (debug, info, warn, error)
- **Message**: The actual log message

**Example Output:**
```
[*] [2024-01-15 14:30:05.123456] [File: openssl.ts:234, fn=hook_SSL_read] Hooked SSL_read successfully
[!] [2024-01-15 14:30:06.789012] [File: ssl_log.ts:567] Found library: libssl.so.1.1
[*] [SSL_read] 192.168.1.100:54321 --> 93.184.216.34:443
```

### Usage Examples

**Standard output (non-verbose):**
```bash
fritap -m com.example.app
# Shows basic status messages only
```

**Verbose output:**
```bash
fritap -v -m com.example.app
# Shows data traffic and key extractions
```

**Debug output:**
```bash
fritap --debugoutput -m com.example.app
# Shows all internal debugging information
```

**Debug mode with Chrome Inspector:**
```bash
fritap -d -m com.example.app
# Full debug + remote debugging on port 9229
```

**Sources:** [friTap/ssl_logger.py:259-325](), [friTap/ssl_logger.py:433-501](), [friTap/fritap_utility.py:79-111]()

---

## Live Analysis with Named Pipes

friTap supports streaming decrypted traffic directly to Wireshark through a named pipe (FIFO), enabling real-time analysis without writing to disk.

### Named Pipe Architecture

```mermaid
graph LR
    subgraph "friTap Process"
        Agent[Frida Agent<br/>Decrypts Traffic]
        Handler[Message Handler]
        PCAPWriter[PCAP Writer<br/>pcap.py:254-374]
    end
    
    subgraph "Named Pipe"
        FIFO[/tmp/sharkfin<br/>FIFO File<br/>mkfifo]
    end
    
    subgraph "Wireshark Process"
        WireShark[Wireshark<br/>wireshark -k -i]
        Dissector[Protocol Dissectors]
        Display[Live Display]
    end
    
    Agent --> Handler
    Handler --> PCAPWriter
    PCAPWriter -->|Write PCAP| FIFO
    FIFO -->|Read PCAP| WireShark
    WireShark --> Dissector
    Dissector --> Display
```

### Implementation

**Named Pipe Creation** [friTap/ssl_logger.py:371-378]():

```python
def temp_fifo(self):
    self.tmpdir = tempfile.mkdtemp()
    self.filename = os.path.join(self.tmpdir, 'fritap_sharkfin')
    os.mkfifo(self.filename)  # Create FIFO
    return self.filename
```

**PCAP Writer Configuration** [friTap/ssl_logger.py:206-214]():

When live mode is enabled:
1. Creates named pipe at `/tmp/<random>/fritap_sharkfin`
2. Initializes PCAP writer with FIFO path instead of regular file
3. Blocks until Wireshark opens the pipe for reading
4. Writes PCAP packets to pipe as they're intercepted

**Error Handling** [friTap/ssl_logger.py:523-528]():
```python
try:
    self.pcap_obj.log_plaintext_payload(...)
except (BrokenPipeError, IOError):
    # Wireshark closed - gracefully shutdown
    self.detach_with_timeout(self.process)
    self.cleanup(...)
```

### Usage Workflow

**Step 1: Start friTap in live mode**
```bash
fritap -l -m com.example.app
```

**Output:**
```
[*] friTap live view on Wireshark
[*] Created named pipe for Wireshark live view to /tmp/tmpXXXXXX/fritap_sharkfin
[*] Now open this named pipe with Wireshark in another terminal: 
    sudo wireshark -k -i /tmp/tmpXXXXXX/fritap_sharkfin
[*] friTap will continue after the named pipe is ready....
```

**Step 2: Open Wireshark**
```bash
sudo wireshark -k -i /tmp/tmpXXXXXX/fritap_sharkfin
```

**Wireshark Flags:**
- `-k`: Start capture immediately
- `-i`: Specify capture interface (the named pipe)

**Step 3: Analyze traffic in real-time**
- Decrypted packets appear in Wireshark as they're intercepted
- Apply display filters as needed
- Save capture from Wireshark if desired

### Limitations and Notes

**Cannot combine with regular PCAP:**
- The `-l` (live) and `-p` (PCAP file) flags are mutually exclusive
- Warning shown if both specified [friTap/ssl_logger.py:207-208]()

**Pipe Behavior:**
- friTap blocks until Wireshark opens the pipe
- If Wireshark closes, friTap detects `BrokenPipeError` and shuts down gracefully
- Pipe is automatically cleaned up on exit

**Performance:**
- No disk I/O overhead
- Packets streamed directly from memory
- Suitable for long-running captures where disk space is limited

**Sources:** [friTap/ssl_logger.py:206-214](), [friTap/ssl_logger.py:371-378](), [friTap/ssl_logger.py:523-528]()

---

## Socket Trace Output

Socket tracing provides connection metadata useful for filtering and analyzing network traffic, particularly in full capture mode.

### Socket Trace Data Structure

friTap maintains two sets for tracking connections [friTap/ssl_logger.py:116-117]():

**Display Filter Set** (`traced_Socket_Set`):
- Contains full connection details for Wireshark display filters
- Includes: `src_addr`, `dst_addr`, `src_port`, `dst_port`, `ss_family`

**Scapy Filter Set** (`traced_scapy_socket_Set`):
- Contains address-only details for BPF filters
- Includes: `src_addr`, `dst_addr`, `ss_family`

### Data Collection

```mermaid
graph TB
    subgraph "SSL Function Interception"
        ReadHook[SSL_read Hook]
        WriteHook[SSL_write Hook]
    end
    
    subgraph "Socket Info Extraction"
        GetSockName[getsockname]
        GetPeerName[getpeername]
        FDInfo[File Descriptor<br/>Socket Info]
    end
    
    subgraph "Message Payload"
        SrcAddr[src_addr]
        SrcPort[src_port]
        DstAddr[dst_addr]
        DstPort[dst_port]
        Family[ss_family]
    end
    
    subgraph "Python Sets"
        DisplaySet[traced_Socket_Set<br/>With Ports]
        ScapySet[traced_scapy_socket_Set<br/>Address Only]
    end
    
    ReadHook --> GetSockName
    ReadHook --> GetPeerName
    WriteHook --> GetSockName
    WriteHook --> GetPeerName
    
    GetSockName --> FDInfo
    GetPeerName --> FDInfo
    
    FDInfo --> SrcAddr
    FDInfo --> SrcPort
    FDInfo --> DstAddr
    FDInfo --> DstPort
    FDInfo --> Family
    
    SrcAddr --> DisplaySet
    SrcPort --> DisplaySet
    DstAddr --> DisplaySet
    DstPort --> DisplaySet
    Family --> DisplaySet
    
    SrcAddr --> ScapySet
    DstAddr --> ScapySet
    Family --> ScapySet
```

**Socket Info Collection** [friTap/ssl_logger.py:477-491]():

```python
if self.full_capture or self.socket_trace:
    src_addr = get_addr_string(payload["src_addr"], payload["ss_family"])
    dst_addr = get_addr_string(payload["dst_addr"], payload["ss_family"])
    
    # For display filters (includes ports)
    display_filter_entry = {
        "src_addr": src_addr,
        "dst_addr": dst_addr,
        "src_port": payload["src_port"],
        "dst_port": payload["dst_port"],
        "ss_family": payload["ss_family"]
    }
    self.traced_Socket_Set.add(frozenset(display_filter_entry.items()))
    
    # For BPF filters (addresses only)
    scapy_filter_entry = {
        "src_addr": src_addr,
        "dst_addr": dst_addr,
        "ss_family": payload["ss_family"]
    }
    self.traced_scapy_socket_Set.add(frozenset(scapy_filter_entry.items()))
```

### Filter Generation

**BPF Filter Generation** [friTap/pcap.py:377-406](), [friTap/pcap.py:470-473]():

```python
@staticmethod
def get_filter_from_traced_sockets(traced_Socket_Set, filter_type="bpf"):
    filters = []
    for socket_info in traced_Socket_Set:
        socket_dict = dict(socket_info)
        src_addr = socket_dict.get("src_addr", "0.0.0.0")
        dst_addr = socket_dict.get("dst_addr", "0.0.0.0")
        
        if filter_type == "bpf":
            filter_part = f"(src host {src_addr} and dst host {dst_addr})"
        elif filter_type == "display":
            filter_part = f"ip.src == {src_addr} and ip.dst == {dst_addr}"
        
        filters.append(filter_part)
    
    return " or ".join(filters)
```

**Example BPF Filter:**
```
(src host 192.168.1.100 and dst host 93.184.216.34) or
(src host 192.168.1.100 and dst host 93.184.216.35) or
(src host 192.168.1.100 and dst host 172.217.14.206)
```

**Example Wireshark Display Filter:**
```
ip.src == 192.168.1.100 and ip.dst == 93.184.216.34 or
ip.src == 192.168.1.100 and ip.dst == 93.184.216.35 or
ip.src == 192.168.1.100 and ip.dst == 172.217.14.206
```

### Socket Trace Output Modes

**Console Output Mode** (`--socket_tracing` without path) [friTap/ssl_logger.py:494]():
```bash
fritap -m --socket_tracing com.example.app
```

Output shows traced connections:
```
[socket_trace] 192.168.1.100:54321 --> 93.184.216.34:443
[socket_trace] 192.168.1.100:54322 --> 93.184.216.35:443
[socket_trace] 192.168.1.100:54323 --> 172.217.14.206:443
```

**File Output Mode** (`--socket_tracing <path>`):
```bash
fritap -m --socket_tracing socket_trace.txt com.example.app
```

Writes traced socket information to file with generated filters.

### Integration with Full Capture

In full capture mode, socket trace data is used to filter the complete PCAP [friTap/pcap.py:412-456]():

1. **Capture Phase**: tcpdump/Scapy captures all traffic to `_capture.pcap`
2. **Trace Phase**: friTap collects socket information during SSL interception
3. **Filter Phase**: Generate BPF filter from traced sockets
4. **Reduction Phase**: Apply filter to reduce PCAP to application traffic only
5. **Output Phase**: Write filtered PCAP to final output file

**Usage Example:**
```bash
# Full capture with automatic filtering
fritap -m --full_capture -p filtered.pcap --socket_tracing com.example.app
```

This produces:
- `filtered.pcap`: Contains only traffic from traced connections
- Console output: Shows traced socket information during capture

**Sources:** [friTap/ssl_logger.py:477-559](), [friTap/pcap.py:377-474]()

---

## Integration with Analysis Tools

### Wireshark Integration

**Decrypting TLS with Key Log:**
1. Capture traffic: `fritap -k keys.log -p traffic.pcap -m app`
2. Open PCAP in Wireshark
3. Configure key log: **Edit → Preferences → Protocols → TLS → (Pre)-Master-Secret log filename**
4. Browse to `keys.log`
5. View decrypted traffic in "Decrypted TLS" or "Decrypted Application Data" layers

**Live Capture:**
```bash
# Terminal 1: Start friTap
fritap -l -m com.example.app

# Terminal 2: Start Wireshark
sudo wireshark -k -i /tmp/tmpXXXXXX/fritap_sharkfin
```

**Display Filters from Socket Trace:**
Copy the display filter output from socket trace mode and paste into Wireshark's filter bar.

### tcpdump Integration

**Post-Processing with tcpdump:**
```bash
# Generate filtered PCAP
tcpdump -r full_capture.pcap -w filtered.pcap \
  "(src host 192.168.1.100 and dst host 93.184.216.34)"
```

### tshark Integration

**Automated Analysis:**
```bash
# Extract TLS handshakes
tshark -r traffic.pcap -Y "tls.handshake" -T fields \
  -e frame.number -e ip.src -e ip.dst -e tls.handshake.type

# Export decrypted HTTP data
tshark -r traffic.pcap -o tls.keylog_file:keys.log -Y http \
  -T fields -e http.request.uri -e http.response.code
```

### Python/Scapy Integration

**Load PCAP for Analysis:**
```python
from scapy.all import rdpcap, TCP, IP

packets = rdpcap("traffic.pcap")
for pkt in packets:
    if TCP in pkt and pkt[TCP].dport == 443:
        print(f"Decrypted: {bytes(pkt[TCP].payload)}")
```

**Sources:** [README.md:73-107](), [friTap/pcap.py:377-474]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/ssl_log.ts](agent/ssl_log.ts)
- [agent/util/process_infos.ts](agent/util/process_infos.ts)
- [agent/wine/wine_agent.ts](agent/wine/wine_agent.ts)
- [friTap/assets/tcpdump_binaries/tcpdump_arm32_android](friTap/assets/tcpdump_binaries/tcpdump_arm32_android)
- [friTap/assets/tcpdump_binaries/tcpdump_arm64_android](friTap/assets/tcpdump_binaries/tcpdump_arm64_android)
- [friTap/assets/tcpdump_binaries/tcpdump_x86_64_android](friTap/assets/tcpdump_binaries/tcpdump_x86_64_android)
- [friTap/assets/tcpdump_binaries/tcpdump_x86_android](friTap/assets/tcpdump_binaries/tcpdump_x86_android)
- [package-lock.json](package-lock.json)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This guide is intended for developers who want to extend friTap by adding support for new SSL/TLS libraries, platforms, or contribute to the core functionality. It covers the project structure, build system, extension patterns, and development workflows.

For information about using friTap as a tool, see [Getting Started](#2). For the Python API reference, see [Python API Reference](#7). For command-line usage, see [Command-Line Interface Reference](#8).

---

## Project Structure

The friTap codebase is organized into two main components: the Python host process and the TypeScript Frida agent that runs inside target processes.

### Repository Layout

```mermaid
graph TB
    Root["Repository Root"]
    
    Root --> PythonPkg["friTap/ (Python package)"]
    Root --> AgentSrc["agent/ (TypeScript source)"]
    Root --> BuildConfig["Build Configuration"]
    
    PythonPkg --> PyCore["Core Python modules<br/>ssl_logger.py, pcap.py, android.py"]
    PythonPkg --> PyAssets["assets/<br/>Compiled agent & binaries"]
    
    AgentSrc --> AgentCore["ssl_log.ts (entry point)"]
    AgentSrc --> Platforms["Platform modules<br/>linux/, windows/, android/, ios/, macos/, wine/"]
    AgentSrc --> SSLLibs["SSL library handlers<br/>ssl_lib/"]
    AgentSrc --> Shared["shared/<br/>shared_functions.ts, shared_structures.ts"]
    AgentSrc --> Utils["util/<br/>log.ts, process_infos.ts, anti_root.ts"]
    
    BuildConfig --> SetupPy["setup.py<br/>Python package metadata"]
    BuildConfig --> PackageJson["package.json & package-lock.json<br/>npm dependencies"]
    BuildConfig --> TsConfig["TypeScript configuration"]
    
    style AgentCore fill:#f9f9f9
    style PyCore fill:#f9f9f9
```

**Sources:** [setup.py:1-84](), [agent/ssl_log.ts:1-286](), [package-lock.json:1-2000]()

### Key Directories

| Directory | Purpose | Key Files |
|-----------|---------|-----------|
| `friTap/` | Python package implementing the host-side logic | `ssl_logger.py`, `pcap.py`, `android.py`, `friTap.py` |
| `agent/` | TypeScript source for the Frida agent | `ssl_log.ts`, platform agents, SSL library handlers |
| `agent/ssl_lib/` | SSL/TLS library hooking implementations | Individual library handlers (OpenSSL, NSS, etc.) |
| `agent/shared/` | Cross-platform shared code | `shared_functions.ts`, `shared_structures.ts` |
| `agent/util/` | Utility functions | `process_infos.ts`, `log.ts`, `anti_root.ts` |
| `friTap/assets/` | Compiled agent and binaries | `_ssl_log.js`, `tcpdump_binaries/` |

**Sources:** [setup.py:49-61](), Repository structure analysis

---

## Development Environment Setup

### Prerequisites

Install the required development tools:

```bash
# Python dependencies (runtime + development)
pip install -r requirements.txt

# Node.js dependencies for TypeScript compilation
npm install
```

The key development dependencies are:
- **frida-compile** (v19.0.4+): Compiles TypeScript to single-file JavaScript agent
- **TypeScript** (v5.8.2+): TypeScript compiler
- **@types/frida-gum** (v19.0.1+): Type definitions for Frida's Gum API

**Sources:** [package-lock.json:406-419](), [requirements.txt:1-10](), [setup.py:20-32]()

### Project Dependencies

```mermaid
graph LR
    Dev["Developer"]
    
    Dev --> Python["Python Environment<br/>Python 3.8+"]
    Dev --> Node["Node.js Environment<br/>npm"]
    
    Python --> PythonDeps["Python Dependencies<br/>frida>=15.0.0<br/>frida-tools>=10.0.0<br/>scapy, hexdump, etc."]
    
    Node --> NodeDeps["Node Dependencies<br/>frida-compile<br/>typescript<br/>@types/frida-gum"]
    
    PythonDeps --> Runtime["Runtime Components"]
    NodeDeps --> BuildProcess["Build Process"]
    
    BuildProcess --> CompiledAgent["_ssl_log.js<br/>(Compiled Agent)"]
    
    Runtime --> Deploy["Deployed friTap"]
    CompiledAgent --> Deploy
    
    style CompiledAgent fill:#f9f9f9
    style Deploy fill:#f9f9f9
```

**Sources:** [package-lock.json:6-26](), [requirements.txt:1-10]()

---

## Building the Frida Agent

The TypeScript agent source in `agent/` must be compiled into a single JavaScript file that Frida can load. This is done using `frida-compile`.

### Build Process Overview

```mermaid
graph TB
    TSSource["TypeScript Source Files<br/>agent/**/*.ts"]
    
    TSSource --> EntryPoint["Entry Point<br/>agent/ssl_log.ts"]
    
    EntryPoint --> FridaCompile["frida-compile<br/>Bundler & Transpiler"]
    
    FridaCompile --> SingleJS["Single JavaScript File<br/>friTap/assets/_ssl_log.js"]
    
    SingleJS --> LoadedByPython["Loaded by ssl_logger.py<br/>get_script method"]
    
    LoadedByPython --> InjectedAgent["Injected into<br/>Target Process"]
    
    style FridaCompile fill:#f9f9f9
    style SingleJS fill:#f9f9f9
```

**Sources:** [agent/ssl_log.ts:1-286](), [setup.py:54-60](), [package-lock.json:406-419]()

### Compilation Command

The compilation process uses `frida-compile` which is defined as a dev dependency:

```bash
# Compile the agent
npx frida-compile agent/ssl_log.ts -o friTap/assets/_ssl_log.js
```

The `frida-compile` tool:
1. Resolves all TypeScript imports starting from `agent/ssl_log.ts`
2. Transpiles TypeScript to JavaScript
3. Bundles all modules into a single file
4. Outputs to `friTap/assets/_ssl_log.js`

**Sources:** [package-lock.json:406-419](), [setup.py:54-60]()

### Template Variables

The compiled agent contains placeholder strings that are replaced at runtime by the Python host:

```mermaid
graph LR
    CompiledAgent["Compiled _ssl_log.js<br/>Contains placeholders"]
    
    CompiledAgent --> Placeholder1["{OFFSETS}"]
    CompiledAgent --> Placeholder2["{PATTERNS}"]
    
    Placeholder1 --> Runtime1["Replaced at runtime<br/>with offset configuration"]
    Placeholder2 --> Runtime2["Replaced at runtime<br/>with pattern data"]
    
    Runtime1 --> FinalAgent["Final Agent Code"]
    Runtime2 --> FinalAgent
    
    FinalAgent --> Injected["Injected into<br/>Target Process"]
    
    style CompiledAgent fill:#f9f9f9
    style FinalAgent fill:#f9f9f9
```

The agent code receives configuration via `recv()` calls that wait for the Python host to send data:

[agent/ssl_log.ts:134-148]() demonstrates the offset configuration exchange:
```typescript
send("offset_hooking")
const enable_offset_based_hooking_state = recv('offset_hooking', value => {
    if (value.payload !== null && value.payload !== undefined) {
        offsets = value.payload;
    }
});
enable_offset_based_hooking_state.wait();
```

**Sources:** [agent/ssl_log.ts:116-148](), Python ssl_logger.py (not in provided files)

---

## Adding New SSL/TLS Library Support

To add support for a new SSL/TLS library, you need to create a handler that intercepts the library's read/write functions and key generation functions.

### Library Handler Architecture

```mermaid
graph TB
    NewLib["New SSL Library<br/>(e.g., CustomTLS)"]
    
    NewLib --> BaseClass["Create Base Class<br/>agent/ssl_lib/customtls.ts"]
    
    BaseClass --> CoreMethods["Implement Core Methods<br/>install_plaintext_read_hook<br/>install_plaintext_write_hook<br/>install_key_extraction_hook"]
    
    CoreMethods --> PlatformImpl["Create Platform Implementations<br/>agent/linux/customtls_linux.ts<br/>agent/windows/customtls_windows.ts"]
    
    PlatformImpl --> Registration["Register in Platform Agent<br/>module_library_mapping"]
    
    Registration --> Loader["Loaded by ssl_library_loader<br/>shared/shared_functions.ts"]
    
    style BaseClass fill:#f9f9f9
    style Registration fill:#f9f9f9
```

**Sources:** [agent/ssl_log.ts:1-286](), SSL library implementations in agent/ssl_lib/

### Step 1: Create Base Handler Class

Create a new file `agent/ssl_lib/your_library.ts` with the core hooking logic:

```typescript
// Essential imports
import { devlog } from "../util/log.js";
import { socket_library } from "../shared/shared_structures.js";
import { getPortsAndAddresses, ResolveSocketFd } from "../shared/shared_functions.js";

export class YourLibrary {
    // Module handle for the library
    private module_name: string;
    
    // Address resolution function (varies by platform)
    private socket_library_methods: any;
    
    constructor(moduleName: string, socketLibrary: string) {
        this.module_name = moduleName;
        this.socket_library_methods = ResolveSocketFd(socketLibrary);
    }
    
    // Core hooking methods to implement:
    install_plaintext_read_hook(): void {
        // Hook read function (e.g., SSL_read, gnutls_record_recv)
    }
    
    install_plaintext_write_hook(): void {
        // Hook write function (e.g., SSL_write, gnutls_record_send)
    }
    
    install_key_extraction_hook(): void {
        // Hook key generation or install callback
    }
}
```

### Step 2: Create Platform-Specific Implementations

Extend the base class for each platform in `agent/<platform>/your_library_<platform>.ts`:

```typescript
import { YourLibrary } from "../ssl_lib/your_library.js";

export class YourLibrary_Linux extends YourLibrary {
    constructor(moduleName: string, socketLibrary: string) {
        super(moduleName, socketLibrary);
    }
    
    // Override methods with platform-specific implementations
    install_plaintext_read_hook(): void {
        // Linux-specific hooking (e.g., Module.getExportByName)
        const read_ptr = Module.getExportByName(this.module_name, "your_lib_read");
        Interceptor.attach(read_ptr, {
            onEnter: function(args) {
                // Capture arguments
            },
            onLeave: function(retval) {
                // Send plaintext data
            }
        });
    }
}
```

**Sources:** Various SSL library implementations across agent/ directory

### Step 3: Register in Platform Module Mapping

Add your library to the `module_library_mapping` in the platform agent file:

[agent/linux/linux_agent.ts:1-100]() (conceptual example):
```typescript
export function load_linux_hooking_agent() {
    var moduleNames = getModuleNames();
    
    const mapping: Array<[RegExp, ModuleHookingType, string?]> = [
        // Add your library pattern
        [/your_lib/, ModuleHookingType.YourLibrary],
        
        // Existing patterns...
        [/(libssl|libcrypto)/, ModuleHookingType.OpenSSL_BoringSSL],
        // ...
    ];
    
    ssl_library_loader(moduleNames, mapping, platform_name, socket_library);
}
```

### Step 4: Add to ModuleHookingType Enum

Update the `ModuleHookingType` enum in [agent/shared/shared_structures.ts]():

```typescript
export enum ModuleHookingType {
    // Existing types...
    OpenSSL_BoringSSL,
    NSS,
    GnuTLS,
    
    // Add your new type
    YourLibrary
}
```

### Step 5: Implement Hooking Function

Add the actual hooking function that gets invoked when your library is detected:

```typescript
export function your_library_execute(moduleName: string, platform: string) {
    if (platform === "linux") {
        const lib = new YourLibrary_Linux(moduleName, socket_library);
        lib.install_plaintext_read_hook();
        lib.install_plaintext_write_hook();
        lib.install_key_extraction_hook();
    }
    // Handle other platforms...
}
```

**Sources:** [agent/shared/shared_structures.ts:1-100]() (conceptual), Various platform agents

### Data Flow for New Library

```mermaid
sequenceDiagram
    participant Target as "Target App<br/>using CustomTLS"
    participant Hook as "Interceptor Hook<br/>on customtls_read"
    participant Agent as "Frida Agent"
    participant Host as "Python Host"
    
    Target->>Hook: customtls_read(ctx, buf, len)
    Hook->>Hook: Capture args in onEnter
    Hook->>Target: Call original function
    Target->>Hook: Return plaintext data
    Hook->>Hook: Extract plaintext in onLeave
    Hook->>Agent: getPortsAndAddresses(sockfd)
    Agent->>Agent: Format datalog message
    Agent->>Host: send({ contentType: "datalog", ... })
    Host->>Host: Write to PCAP
```

**Sources:** SSL library implementations across agent/ directory

---

## Adding New Platform Support

Adding support for a new platform (e.g., FreeBSD, Solaris) involves creating a platform-specific agent module and integrating it with the platform detection system.

### Platform Detection Flow

```mermaid
graph TB
    AgentInit["Agent Initialization<br/>ssl_log.ts:load_os_specific_agent"]
    
    AgentInit --> PlatformInfo["getDetailedPlatformInfo<br/>util/process_infos.ts"]
    
    PlatformInfo --> Checks["Platform Check Functions"]
    
    Checks --> IsWindows["isWindows()<br/>Process.platform == 'windows'"]
    Checks --> IsAndroid["isAndroid()<br/>Java.available && Process.platform == 'linux'"]
    Checks --> IsLinux["isLinux()<br/>Process.platform == 'linux' && !Java"]
    Checks --> IsWine["isWine()<br/>wine64 or ntdll.dll.so modules"]
    Checks --> IsiOS["isiOS()<br/>darwin + UIApplication framework"]
    Checks --> IsMacOS["isMacOS()<br/>darwin + NSApplication framework"]
    
    IsWindows --> LoadWindows["load_windows_hooking_agent"]
    IsAndroid --> LoadAndroid["load_android_hooking_agent"]
    IsLinux --> LoadLinux["load_linux_hooking_agent"]
    IsWine --> LoadWine["load_wine_hooking_agent"]
    IsiOS --> LoadiOS["load_ios_hooking_agent"]
    IsMacOS --> LoadMacOS["load_macos_hooking_agent"]
    
    style PlatformInfo fill:#f9f9f9
    style AgentInit fill:#f9f9f9
```

**Sources:** [agent/ssl_log.ts:206-274](), [agent/util/process_infos.ts:1-360]()

### Step 1: Create Platform Detection Function

Add a new detection function in [agent/util/process_infos.ts]():

```typescript
export function isYourPlatform(): boolean {
    // Implement platform-specific detection logic
    // Examples:
    // - Check Process.platform
    // - Check for platform-specific modules
    // - Check for platform-specific system calls
    
    if (Process.platform === "your_platform") {
        // Additional verification if needed
        return true;
    }
    return false;
}
```

[agent/util/process_infos.ts:201-250]() demonstrates Wine detection using module enumeration:
```typescript
export function isWine(): boolean {
    if (Process.platform !== "linux") {
        return false;
    }
    
    try {
        const modules = Process.enumerateModules();
        const moduleNames = modules.map(m => m.name.toLowerCase());
        
        // Early indicators: Wine process loader
        const earlyIndicators = ["wine64", "wine-preloader", "wine64-preloader"];
        
        // Late indicators: Wine DLL wrappers
        const lateIndicators = ["ntdll.dll.so", "ntdll.so", "kernelbase.dll.so"];
        
        // Check for indicators...
    }
}
```

**Sources:** [agent/util/process_infos.ts:201-250]()

### Step 2: Create Platform Agent Module

Create `agent/your_platform/your_platform_agent.ts`:

```typescript
import { module_library_mapping, ModuleHookingType } from "../shared/shared_structures.js";
import { log } from "../util/log.js";
import { getModuleNames, ssl_library_loader } from "../shared/shared_functions.js";

var platform_name = "your_platform";
var moduleNames: Array<string> = getModuleNames();

// Define socket library for your platform
export const socket_library = "libc"; // or platform-specific

// Define library patterns to hook
const platform_library_patterns: Array<[RegExp, ModuleHookingType, string?]> = [
    [/(libssl|libcrypto)/, ModuleHookingType.OpenSSL_BoringSSL],
    [/libgnutls/, ModuleHookingType.GnuTLS],
    // Add platform-specific patterns...
];

export function load_your_platform_hooking_agent() {
    log(`Running Script on YourPlatform`);
    
    // Initialize platform-specific hooks (e.g., dynamic loader interception)
    // hook_dlopen(); // if applicable
    
    // Load SSL library hooks
    ssl_library_loader(moduleNames, platform_library_patterns, platform_name, socket_library);
}
```

[agent/wine/wine_agent.ts:1-77]() provides a complete example of platform agent structure, including the socket library definition and pattern mapping.

**Sources:** [agent/wine/wine_agent.ts:1-77](), [agent/linux/linux_agent.ts]() (not fully shown)

### Step 3: Integrate with Platform Loader

Update [agent/ssl_log.ts:206-274]() to include your platform:

```typescript
function load_os_specific_agent() {
    const platformInfo = getDetailedPlatformInfo();
    
    if(isWindows()){
        // ...
    } else if(isAndroid()){
        // ...
    } else if(isYourPlatform()){
        log('Running Script on YourPlatform');
        if(enable_socket_tracing){
            socket_trace_execute();
        }
        load_your_platform_hooking_agent();
    } else if(isLinux()){
        // ...
    }
    // ...
}
```

**Sources:** [agent/ssl_log.ts:206-274]()

### Step 4: Create Platform-Specific Library Implementations

For each SSL library you want to support, create platform-specific implementations:

- `agent/your_platform/openssl_boringssl_your_platform.ts`
- `agent/your_platform/gnutls_your_platform.ts`
- etc.

These should extend the base library classes and implement platform-specific hooking logic (symbol resolution, calling conventions, etc.).

**Sources:** Various platform-specific library implementations across agent/ directory

---

## Testing and Debugging

### Local Testing Workflow

```mermaid
graph LR
    Edit["Edit TypeScript<br/>agent/**/*.ts"]
    
    Edit --> Compile["Compile Agent<br/>frida-compile"]
    
    Compile --> TestApp["Prepare Test App<br/>with target library"]
    
    TestApp --> RunFriTap["Run friTap<br/>fritap -t <target>"]
    
    RunFriTap --> Verify["Verify Output<br/>PCAP, keylog, console"]
    
    Verify --> Debug["Debug if needed<br/>-v, -do, -d flags"]
    
    Debug --> Edit
    
    style Compile fill:#f9f9f9
    style Verify fill:#f9f9f9
```

**Sources:** CLI usage patterns, Development workflow

### Debugging Techniques

#### 1. Enable Verbose Logging

Use the logging functions in [agent/util/log.ts]():

```typescript
import { log, devlog } from "../util/log.js";

// Regular logs (always shown with -v)
log("[YourLibrary] Hooking read function");

// Development logs (shown with -do)
devlog(`[YourLibrary] Found function at ${ptr}`);
```

#### 2. Use Debug Flags

- **`-v` / `--verbose`**: Enable verbose output from the agent
- **`-do` / `--debug_output`**: Show devlog() messages
- **`-d` / `--enable_debugger`**: Wait for debugger attach (not fully shown in files)

#### 3. List Loaded Libraries

Use `--list-libraries` to see what modules are loaded:

```bash
fritap --list-libraries -t <target>
```

This helps verify that your library pattern correctly matches the loaded module.

#### 4. Test Individual Hooks

When developing a new library handler, test incrementally:

1. First, just install read hook
2. Verify plaintext is captured correctly
3. Add write hook
4. Finally, add key extraction

#### 5. Socket Resolution Testing

Ensure socket file descriptor resolution works on your platform:

```typescript
// In your hook's onEnter or onLeave
const sockInfo = getPortsAndAddresses(sockfd, this.socket_library_methods);
devlog(`Socket info: ${JSON.stringify(sockInfo)}`);
```

**Sources:** [agent/util/log.ts]() (conceptual), CLI flags from usage patterns

### Pattern-Based Hooking Testing

For libraries that require pattern-based hooking (stripped binaries), test pattern accuracy:

1. Use BoringSecretHunter or manual analysis to extract patterns
2. Add patterns to `patterns.json`
3. Test with `--enable-pattern-based-hooking`
4. Verify hooks are installed at correct addresses

**Sources:** Pattern-based hooking system (referenced in overview diagrams)

---

## Contribution Guidelines

### Code Organization Principles

1. **Platform Independence in Base Classes**: Core library logic in `agent/ssl_lib/` should be platform-agnostic where possible
2. **Platform-Specific Extensions**: Platform-specific behavior goes in `agent/<platform>/`
3. **Shared Utilities**: Common functions in `agent/shared/` and `agent/util/`
4. **No Platform-Specific Code in ssl_log.ts**: The main entry point should only do platform detection and delegation

**Sources:** Observed code organization patterns

### Naming Conventions

| Component | Convention | Example |
|-----------|-----------|---------|
| Base library class | Library name in PascalCase | `OpenSSL_BoringSSL` |
| Platform-specific class | Base name + `_` + Platform | `OpenSSL_BoringSSL_Linux` |
| Execute function | `<library>_execute` | `boring_execute` |
| Agent loader function | `load_<platform>_hooking_agent` | `load_linux_hooking_agent` |
| Platform detection | `is<Platform>()` | `isAndroid()`, `isLinux()` |

**Sources:** [agent/util/process_infos.ts:10-258](), Various library implementations

### TypeScript to JavaScript Compilation

Always test your changes after compilation:

```bash
# 1. Edit TypeScript
vim agent/your_platform/your_library.ts

# 2. Compile
npx frida-compile agent/ssl_log.ts -o friTap/assets/_ssl_log.js

# 3. Test without reinstalling package (during development)
python3 -m friTap.friTap -t <target>
```

### Configuration Interfaces

If adding new configuration options, update the interfaces in [agent/ssl_log.ts:16-114]():

```typescript
interface IOffsets {
    openssl?: {
        SSL_read?: IAddress,
        SSL_write?: IAddress,
        // ...
    },
    your_library?: {
        your_lib_read?: IAddress,
        your_lib_write?: IAddress,
        // ...
    }
}
```

This allows users to provide manual address offsets for your library via `offsets.json`.

**Sources:** [agent/ssl_log.ts:16-114]()

### Python Integration

If your changes require Python-side modifications:

1. Update `friTap/ssl_logger.py` to pass new configuration to agent
2. Update CLI argument parsing in `friTap/friTap.py`
3. Update [setup.py:54-60]() if adding new asset files

### Testing Checklist

Before submitting contributions:

- [ ] Code compiles without TypeScript errors
- [ ] frida-compile produces valid JavaScript
- [ ] Library pattern correctly matches target module name
- [ ] Read hooks capture plaintext correctly
- [ ] Write hooks capture plaintext correctly
- [ ] Key extraction works (if applicable)
- [ ] Socket information is retrieved correctly
- [ ] Works on at least one target platform
- [ ] No console errors in verbose mode (`-v`)
- [ ] PCAP output is valid (can be opened in Wireshark)
- [ ] Keylog output is in NSS Key Log format (if keys extracted)

**Sources:** Development workflow, Output formats

### Development Workflow Diagram

```mermaid
graph TB
    Fork["Fork Repository"]
    
    Fork --> Clone["Clone & Setup<br/>npm install<br/>pip install -r requirements.txt"]
    
    Clone --> Branch["Create Feature Branch<br/>git checkout -b feature/new-library"]
    
    Branch --> Implement["Implement Changes<br/>Add library handler<br/>Add platform support"]
    
    Implement --> Build["Build Agent<br/>npx frida-compile"]
    
    Build --> Test["Test Locally<br/>Run against test app"]
    
    Test --> Verify["Verify Output<br/>Check PCAP, keylog"]
    
    Verify --> Commit["Commit Changes<br/>git commit"]
    
    Commit --> Push["Push to Fork<br/>git push origin feature/new-library"]
    
    Push --> PR["Create Pull Request<br/>Describe changes & testing"]
    
    style Build fill:#f9f9f9
    style Test fill:#f9f9f9
    style PR fill:#f9f9f9
```

**Sources:** Standard Git/GitHub workflow, Build process

---

## Advanced Topics

### Custom Frida Scripts Integration

Users can provide custom scripts that run before friTap's hooks using the `-c` flag. Your new library handlers should be compatible with this:

1. Custom script runs first
2. friTap's `load_os_specific_agent()` runs second
3. Both sets of hooks coexist

Ensure your hooks don't conflict with common custom hooking patterns.

**Sources:** Custom script feature mentioned in architecture overview

### Offset-Based Hooking

For advanced use cases, implement support for manual address offsets in your library handler:

```typescript
export function your_library_execute(moduleName: string, platform: string) {
    const lib = new YourLibrary_Platform(moduleName, socket_library);
    
    // Check if user provided manual offsets
    if (offsets.your_library?.your_lib_read) {
        const offsetConfig = offsets.your_library.your_lib_read;
        const baseAddr = offsetConfig.absolute 
            ? ptr(offsetConfig.address)
            : Module.getBaseAddress(moduleName).add(offsetConfig.address);
        
        // Hook at specified address
        Interceptor.attach(baseAddr, { /* ... */ });
    } else {
        // Use symbol-based or pattern-based hooking
        lib.install_plaintext_read_hook();
    }
}
```

**Sources:** [agent/ssl_log.ts:16-114](), Offset configuration interface

### Pattern-Based Hooking Integration

If your library might be statically linked or stripped, implement pattern-based hooking support:

1. Define primary, fallback, and secondary patterns for key functions
2. Add patterns to `patterns.json` structure
3. Use `Memory.scan()` to locate functions by byte patterns
4. See Pattern-Based Hooking (page #6.1) for detailed information

**Sources:** Pattern-based hooking system (referenced in overview)

---

## Summary

Extending friTap involves:

1. **For new libraries**: Create base class in `agent/ssl_lib/`, platform implementations in `agent/<platform>/`, and register in module mapping
2. **For new platforms**: Add detection function in `process_infos.ts`, create platform agent in `agent/<platform>/`, integrate in `ssl_log.ts`
3. **Build process**: Use `frida-compile` to bundle TypeScript into single JavaScript file
4. **Testing**: Compile, test with real applications, verify PCAP and keylog output
5. **Contribution**: Follow naming conventions, test thoroughly, submit PR with documentation

The modular architecture allows independent development of platform support and library support, which can be combined through the `module_library_mapping` system.

**Sources:** [agent/ssl_log.ts:1-286](), [agent/util/process_infos.ts:1-360](), [package-lock.json:406-419](), [setup.py:1-84](), Various platform and library implementations

---

# Page: Troubleshooting

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [USAGE.md](USAGE.md)
- [docs/advanced/patterns.md](docs/advanced/patterns.md)
- [docs/api/cli.md](docs/api/cli.md)
- [docs/api/python.md](docs/api/python.md)
- [docs/getting-started/concepts.md](docs/getting-started/concepts.md)
- [docs/troubleshooting/common-issues.md](docs/troubleshooting/common-issues.md)
- [friTap/_ssl_log.js](friTap/_ssl_log.js)
- [friTap/about.py](friTap/about.py)
- [friTap/friTap.py](friTap/friTap.py)
- [friTap/ssl_logger.py](friTap/ssl_logger.py)
- [images/live_view.png](images/live_view.png)
- [offsets_example.json](offsets_example.json)
- [package.json](package.json)

</details>



This page provides systematic troubleshooting guidance for diagnosing and resolving issues when using friTap. It covers common failure modes, diagnostic strategies, and debugging techniques organized by the component where problems typically occur.

**Scope**: This document focuses on runtime issues, debugging workflows, and error resolution. For basic usage patterns, see [Quick Start Guide](#2.2). For platform-specific setup requirements, see the respective platform guides ([Linux](#4.1), [Windows](#4.2), [Android](#4.3), [iOS/macOS](#4.4)).

---

## Troubleshooting Overview

friTap's two-process architecture (Python host + Frida agent) creates multiple points where failures can occur. Understanding the flow helps isolate problems:

```mermaid
graph TB
    Start["User Invokes friTap"]
    
    subgraph "Python Host Process"
        CLI["CLI Argument Parsing<br/>friTap/friTap.py:212-288"]
        SSLLogger["SSL_Logger Initialization<br/>friTap/ssl_logger.py:46-154"]
        DeviceConn["Device/Process Connection<br/>Frida Connection"]
        ScriptLoad["Agent Script Loading<br/>friTap/_ssl_log.js"]
    end
    
    subgraph "Target Process"
        AgentInit["Agent Initialization<br/>agent/ssl_log.ts"]
        PlatformDetect["Platform Detection<br/>getDetailedPlatformInfo()"]
        ModuleScan["Module Enumeration<br/>Process.enumerateModules()"]
        HookInstall["Hook Installation<br/>ssl_library_loader()"]
        Runtime["Runtime Interception<br/>SSL_read/SSL_write hooks"]
    end
    
    Start --> CLI
    CLI --> SSLLogger
    SSLLogger --> DeviceConn
    DeviceConn -->|Inject| AgentInit
    AgentInit --> ScriptLoad
    ScriptLoad --> PlatformDetect
    PlatformDetect --> ModuleScan
    ModuleScan --> HookInstall
    HookInstall --> Runtime
    
    DeviceConn -.->|Failure Point 1| F1["Permission Denied<br/>Frida Connection Error"]
    ScriptLoad -.->|Failure Point 2| F2["Script Compilation Error<br/>Syntax/Version Mismatch"]
    ModuleScan -.->|Failure Point 3| F3["No SSL Libraries Found<br/>Library Detection Failure"]
    HookInstall -.->|Failure Point 4| F4["Hook Installation Failed<br/>Symbol/Pattern Mismatch"]
    Runtime -.->|Failure Point 5| F5["No Traffic Captured<br/>Socket Info Failure"]
    
    style F1 fill:#ffcccc
    style F2 fill:#ffcccc
    style F3 fill:#ffcccc
    style F4 fill:#ffcccc
    style F5 fill:#ffcccc
```

**Sources**: [friTap/friTap.py:212-456](), [friTap/ssl_logger.py:46-226](), [README.md:115-153]()

---

## Diagnostic Command Reference

### Essential Diagnostic Flags

friTap provides several flags specifically for troubleshooting:

| Flag | Purpose | Output |
|------|---------|--------|
| `--list-libraries` | Enumerate loaded libraries | Shows all modules, SSL-related exports |
| `-do, --debugoutput` | Enable debug logging | Detailed agent messages |
| `-v, --verbose` | Verbose mode | Function hooks, traffic details |
| `-d, --debug` | Full debug + Chrome Inspector | Complete debugging environment |

### Systematic Diagnostic Workflow

```mermaid
graph TD
    Problem["Issue Encountered"]
    
    Step1["Step 1: Verify Installation<br/>fritap --version<br/>frida --version"]
    Step2["Step 2: Check Device Connection<br/>frida-ls-devices<br/>adb devices (mobile)"]
    Step3["Step 3: List Libraries<br/>fritap --list-libraries target"]
    Step4["Step 4: Enable Debug Output<br/>fritap -do -v target"]
    Step5["Step 5: Analyze Debug Log<br/>grep -i 'error|fail|exception'"]
    
    Resolve["Apply Targeted Solution"]
    
    Problem --> Step1
    Step1 --> Step2
    Step2 --> Step3
    Step3 --> Step4
    Step4 --> Step5
    Step5 --> Resolve
    
    Step1 -.->|Version Mismatch| Sol1["Reinstall frida/fritap"]
    Step2 -.->|No Device| Sol2["Check frida-server/ADB"]
    Step3 -.->|No SSL Libs| Sol3["Use patterns/offsets"]
    Step4 -.->|Script Error| Sol4["Check TypeScript compilation"]
    Step5 -.->|Hook Failed| Sol5["Try alternate hooking strategy"]
```

**Sources**: [friTap/friTap.py:329-354](), [docs/troubleshooting/common-issues.md:362-427]()

---

## Library Detection Failures

### Issue: "No SSL Library Found"

**Symptoms**: Agent reports no hooks installed, no SSL library detected.

**Diagnostic Commands**:
```bash
# List all loaded libraries
fritap --list-libraries target_app

# Enable debug output to see detection logic
fritap -do -v target_app 2>&1 | grep -i "library\|found\|detect"
```

**Root Causes**:

1. **Stripped Binary** - No symbols available for `Module.getExportByName()`
2. **Statically Linked SSL** - Library embedded (e.g., Flutter/BoringSSL)
3. **Custom SSL Implementation** - Non-standard library name
4. **Late Library Loading** - SSL library loaded after hook installation

### Detection Flow in Agent

```mermaid
graph LR
    subgraph "agent/ssl_log.ts Detection Process"
        Entry["main() Entry Point"]
        Platform["getDetailedPlatformInfo()<br/>Detect OS/Framework"]
        LoadAgent["load_os_specific_agent()<br/>Platform-Specific Loader"]
        EnumMods["Process.enumerateModules()<br/>Static Module Scan"]
        Mapping["module_library_mapping<br/>Regex Pattern Matching"]
        DynHook["Hook dlopen/LoadLibrary<br/>Dynamic Detection"]
        Execute["ssl_library_loader()<br/>Install Hooks"]
    end
    
    Entry --> Platform
    Platform --> LoadAgent
    LoadAgent --> EnumMods
    LoadAgent --> DynHook
    EnumMods --> Mapping
    Mapping --> Execute
    DynHook -.->|New Module| Mapping
```

**Solutions**:

**1. Pattern-Based Hooking** (for stripped binaries):
```bash
# Generate patterns with BoringSecretHunter
docker run --rm -v "$(pwd)/binary":/usr/local/src/binaries \
  -v "$(pwd)/results":/host_output boringsecrethunter

# Use generated patterns
fritap --patterns results/libflutter.so_patterns.json -k keys.log target
```

**2. Offset-Based Hooking** (for known addresses):
```bash
# Provide manual offsets
fritap --offsets offsets.json -k keys.log target
```

**3. Enable Spawn Gating** (for late-loaded libraries):
```bash
# Intercept child processes that load SSL libraries
fritap --enable_spawn_gating -k keys.log target
```

**Sources**: [agent/ssl_log.ts]() (agent entry point), [README.md:138-152](), [docs/troubleshooting/common-issues.md:136-186]()

---

## Hooking Failures

### Issue: "Library Detected But No Hooks Installed"

**Symptoms**: friTap detects library but fails to install function hooks.

**Code Path**: [agent/ssl_log.ts]() → platform-specific loader → library-specific hook installation

### Hooking Strategy Hierarchy

```mermaid
graph TD
    Strategy["Hooking Strategy Selection"]
    
    Symbol["Symbol-Based Hooking<br/>Module.getExportByName()"]
    Pattern["Pattern-Based Hooking<br/>Memory.scan() + byte patterns"]
    Offset["Offset-Based Hooking<br/>Base address + user offset"]
    
    SymbolCheck{{"Symbols<br/>Available?"}}
    PatternCheck{{"Pattern<br/>File Provided?"}}
    OffsetCheck{{"Offset<br/>File Provided?"}}
    
    Success["Hooks Installed"]
    Fail["Hook Installation Failed"]
    
    Strategy --> SymbolCheck
    SymbolCheck -->|Yes| Symbol
    SymbolCheck -->|No| PatternCheck
    PatternCheck -->|Yes| Pattern
    PatternCheck -->|No| OffsetCheck
    OffsetCheck -->|Yes| Offset
    OffsetCheck -->|No| Fail
    
    Symbol --> Success
    Pattern --> Success
    Offset --> Success
    
    Symbol -.->|Symbol Not Found| PatternCheck
    Pattern -.->|Pattern Mismatch| OffsetCheck
```

### Common Hook Installation Failures

**1. Symbol Resolution Failures**

Error message in debug output:
```
[DEBUG] Module.getExportByName() returned null for SSL_read
[DEBUG] Failed to resolve function: SSL_read
```

**Solution**: Use pattern or offset-based hooking
```bash
fritap --patterns patterns.json -do -v target
```

**2. Memory Access Violations**

Error message:
```
Error: access violation accessing 0xdeadbeef
```

**Cause**: Incorrect offset or corrupted memory address

**Solution**: Verify offsets with `--list-libraries` output:
```bash
# Get base address
fritap --list-libraries target | grep libssl.so

# Calculate correct offset
# Base: 0x7ffff7800000, Function: 0x7ffff7801234
# Offset: 0x1234
```

**3. Hook Callback Errors**

Error in script execution (shown with `-do`):
```
TypeError: Cannot read property 'readPointer' of null
```

**Cause**: Incorrect argument parsing in hook

**Solution**: Check SSL library version compatibility, try different pattern

**Sources**: [friTap/ssl_logger.py:381-529](), [docs/advanced/patterns.md:532-575]()

---

## Platform-Specific Issues

### Windows: LSASS Hooking Failures

**Architecture**: Windows Schannel stores keys in `lsass.exe` due to key isolation

```mermaid
graph LR
    subgraph "Windows TLS Architecture"
        App["Target Application"]
        Schannel["Schannel/SSPI<br/>Security Provider"]
        LSASS["lsass.exe<br/>Key Isolation Process"]
    end
    
    subgraph "friTap Hooks"
        MainHook["Main App Hook<br/>friTap/friTap.py:368-372"]
        LsassHook["LSASS Hook<br/>LsassHookManager:31-156"]
    end
    
    App --> Schannel
    Schannel --> LSASS
    MainHook --> App
    LsassHook --> LSASS
    
    LSASS -.->|Keys| LsassHook
    Schannel -.->|Encrypted Data| MainHook
```

**Common Issues**:

**1. LSASS Access Denied**
```bash
# Error message
PermissionDeniedError: unable to access process with pid 668 (LSASS)
```

**Solutions**:
- Run friTap as Administrator
- Disable LSA Protection: Registry key `HKLM\SYSTEM\CurrentControlSet\Control\Lsa\RunAsPPL` = 0
- Disable hardware-enforced stack protection for LSASS (Windows 11)
- Use `--no-lsass` flag if only analyzing non-Schannel traffic

```bash
# Skip LSASS hooking
fritap --no-lsass -k keys.log firefox.exe
```

**2. LSASS Hook Crashes**

Handled by background thread in [friTap/friTap.py:31-156]():
```python
class LsassHookManager:
    def start_lsass_hook(self, ...):
        # Background worker thread
        def lsass_hook_worker():
            # Isolated from main friTap process
```

**Cleanup**: [friTap/friTap.py:182-184]() ensures proper LSASS detachment

**Sources**: [friTap/friTap.py:31-189](), [docs/getting-started/concepts.md:194-197](), [docs/api/cli.md:432-457]()

### Android: Root Detection and frida-server Issues

**Issue**: App crashes or refuses to run when friTap attaches

**Detection Flow**:

```mermaid
graph TD
    Start["App Launch"]
    
    RootCheck{{"Root<br/>Detection?"}}
    FridaCheck{{"Frida<br/>Detection?"}}
    
    AntiRoot["--anti_root Flag<br/>friTap/ssl_logger.py:69,422"]
    AgentHooks["agent/android/anti_root.ts<br/>Bypass Hooks"]
    
    Success["App Runs Normally"]
    Crash["App Terminates"]
    
    Start --> RootCheck
    RootCheck -->|Detected| Crash
    RootCheck -->|Not Detected| FridaCheck
    FridaCheck -->|Detected| Crash
    FridaCheck -->|Not Detected| Success
    
    Crash -.->|Use| AntiRoot
    AntiRoot --> AgentHooks
    AgentHooks -.->|Bypass| Success
```

**Solutions**:

**1. Enable Anti-Root Bypass**:
```bash
fritap -m --anti_root -k keys.log com.example.app
```

**2. Verify frida-server**:
```bash
# Check architecture
adb shell getprop ro.product.cpu.abi  # Output: arm64-v8a

# Install matching frida-server
adb push frida-server-17.0.0-android-arm64 /data/local/tmp/frida-server
adb shell chmod 755 /data/local/tmp/frida-server
adb shell su -c "/data/local/tmp/frida-server &"

# Verify running
adb shell ps | grep frida-server
```

**3. Handle Multiple Devices**:
```bash
# List devices
frida-ls-devices

# Specify device
fritap -m emulator-5554 -k keys.log com.example.app
```

**Sources**: [friTap/ssl_logger.py:69-74,422-424](), [docs/troubleshooting/common-issues.md:215-252]()

### iOS: Jailbreak and Code Signing

**Issue**: Cannot attach to iOS applications

**Requirements**:
- Jailbroken device (checkra1n, palera1n, etc.)
- frida-server from Cydia/Sileo
- SSH access enabled

**Common Problems**:

**1. Code Signing Rejection**
```bash
# Re-sign frida-server with ldid
ssh root@device-ip
ldid -S /usr/sbin/frida-server
killall frida-server
frida-server &
```

**2. SIP/SecureTransport Limitations**

friTap doesn't support Apple's SecureTransport (marked as "N/S" in library support matrix).

**Workaround**: Target apps using BoringSSL instead:
```bash
# Check libraries
fritap -m --list-libraries com.example.app | grep -i ssl

# Use if BoringSSL is present
fritap -m --patterns boringssl_ios.json -k keys.log com.example.app
```

**Sources**: [README.md:158-176](), [docs/getting-started/concepts.md:224-233]()

---

## Pattern Matching Failures

### Issue: Patterns Don't Match in Target Binary

**Symptoms**: Pattern file provided but no hooks installed

**Debug Output**:
```bash
fritap --patterns patterns.json -do -v target 2>&1 | grep -i pattern
# [DEBUG] Pattern matching enabled
# [DEBUG] Scanning for primary pattern in libflutter.so
# [DEBUG] Primary pattern not found, trying fallback
# [DEBUG] Fallback pattern not found
# [ERROR] No patterns matched in target library
```

### Pattern Matching Process

```mermaid
graph TD
    Load["Load Pattern File<br/>friTap/ssl_logger.py:196-197"]
    Send["Send to Agent<br/>on_fritap_message():413-414"]
    
    subgraph "Agent Pattern Processing"
        Receive["Receive Pattern Data<br/>message.payload"]
        Parse["Parse JSON Structure<br/>modules/platform/arch"]
        Scan["Memory.scan()<br/>Primary Pattern"]
        PrimaryMatch{{"Primary<br/>Match?"}}
        FallbackScan["Memory.scan()<br/>Fallback Pattern"]
        FallbackMatch{{"Fallback<br/>Match?"}}
        InstallHook["Interceptor.attach()<br/>Install Hook"]
    end
    
    Fail["Pattern Match Failed"]
    
    Load --> Send
    Send --> Receive
    Receive --> Parse
    Parse --> Scan
    Scan --> PrimaryMatch
    PrimaryMatch -->|Yes| InstallHook
    PrimaryMatch -->|No| FallbackScan
    FallbackScan --> FallbackMatch
    FallbackMatch -->|Yes| InstallHook
    FallbackMatch -->|No| Fail
```

### Common Pattern Issues

**1. Architecture Mismatch**

Pattern file contains ARM64 patterns, but target is x86_64:

```json
{
  "modules": {
    "libflutter.so": {
      "android": {
        "arm64": { /* patterns */ }
        // Missing x86_64 section
      }
    }
  }
}
```

**Solution**: Generate patterns for correct architecture using BoringSecretHunter

**2. Library Version Differences**

Pattern generated from Flutter v3.10, but target uses v3.16 (different compilation).

**Solution**: Generate fresh patterns from target binary:
```bash
# Extract APK
apktool d target.apk -o target_extracted

# Find target library
find target_extracted -name "libflutter.so"

# Generate patterns
mkdir -p binary results
cp target_extracted/lib/arm64-v8a/libflutter.so binary/
docker run --rm -v "$(pwd)/binary":/usr/local/src/binaries \
  -v "$(pwd)/results":/host_output boringsecrethunter
```

**3. Pattern Too Specific/Generic**

- Too specific: Includes variable bytes (registers, offsets)
- Too generic: Matches multiple functions

**Solution**: Balance specificity with wildcards (`??`):
```
Good:    1F 20 03 D5 ?? ?? ?? ?? F4 4F 01 A9
Too specific: 1F 20 03 D5 C0 03 5F D6 F4 4F 01 A9
Too generic: 1F 20 03 D5 ?? ?? ?? ?? ?? ?? ?? ??
```

**Sources**: [friTap/ssl_logger.py:196-197,413-414](), [docs/advanced/patterns.md:454-506]()

---

## Traffic Capture Failures

### Issue: friTap Runs But No Traffic in PCAP

**Symptom**: Process attached, hooks installed, but PCAP file empty or incomplete.

### Traffic Capture Flow

```mermaid
graph TD
    subgraph "Target Application"
        AppSSL["SSL_read/SSL_write<br/>Application Calls"]
    end
    
    subgraph "Frida Agent Hooks"
        ReadHook["SSL_read Hook<br/>Interceptor.attach()"]
        WriteHook["SSL_write Hook<br/>Interceptor.attach()"]
        GetSocket["getSocketInfo()<br/>getpeername/getsockname"]
    end
    
    subgraph "Socket Info Resolution"
        FD["File Descriptor"]
        SocketAPI["Socket API Calls"]
        DefaultFD["Default Socket Info<br/>127.0.0.1:1234<br/>--enable_default_fd"]
    end
    
    subgraph "Python Host"
        MessageHandler["on_fritap_message()<br/>ssl_logger.py:381-560"]
        PCAPWriter["PCAP.log_plaintext_payload()<br/>pcap.py"]
    end
    
    AppSSL --> ReadHook
    AppSSL --> WriteHook
    ReadHook --> GetSocket
    WriteHook --> GetSocket
    
    GetSocket --> FD
    FD --> SocketAPI
    SocketAPI -.->|Failure| DefaultFD
    SocketAPI --> MessageHandler
    DefaultFD --> MessageHandler
    MessageHandler --> PCAPWriter
    
    SocketAPI -.->|FD Invalid| NoTraffic["No Traffic Captured"]
    DefaultFD -.->|Enabled| Traffic["Traffic with Default IPs"]
```

### Common Causes

**1. Socket Information Lookup Failure**

**Diagnostic**: Enable debug output and check for socket errors
```bash
fritap -do -v -p traffic.pcap target | grep -i "socket\|fd\|getpeername"
# [DEBUG] getpeername() returned -1
# [ERROR] Failed to get socket info for FD: 42
```

**Solution**: Enable default socket information fallback
```bash
# Uses 127.0.0.1:1234 → 127.0.0.1:2345 when FD lookup fails
fritap --enable_default_fd -p traffic.pcap target
```

**2. Child Process Traffic**

**Issue**: Parent process has no SSL traffic; actual connections in child processes

**Solution**: Enable spawn/child gating
```bash
# Intercept child processes by name
fritap --enable_spawn_gating -p traffic.pcap chrome

# Intercept ALL spawned processes (careful!)
fritap --spawn_gating_all -p traffic.pcap target

# Intercept forked children
fritap --enable_child_gating -p traffic.pcap target
```

**3. Key Extraction Without Traffic Capture**

Some libraries only support key extraction (marked "KeyEo" or "R/W-Hook only" in support matrix).

**Solution**: Combine key logging with full capture
```bash
# Use tcpdump for full packet capture + friTap for keys
fritap -m --full_capture -k keys.log -p full_traffic.pcap com.example.app
```

**Implementation**: [friTap/ssl_logger.py:519-528]() handles separate PCAP and keylog writing

**Sources**: [friTap/ssl_logger.py:381-560](), [README.md:115-141](), [docs/troubleshooting/common-issues.md:188-213]()

---

## Message Handling Errors

### Script Error Messages

When Frida agent encounters errors, they're handled by [friTap/ssl_logger.py:327-369]():

```mermaid
graph LR
    AgentError["Frida Script Error"]
    
    Handler["handle_frida_script_error()<br/>ssl_logger.py:327-369"]
    
    ErrorLog["Error Log Entry<br/>session_data['errors']"]
    
    Console["Console Output<br/>Rich Panel or Logger"]
    
    Terminate["os.kill(SIGTERM)<br/>Exit friTap"]
    
    AgentError --> Handler
    Handler --> ErrorLog
    Handler --> Console
    Handler --> Terminate
```

**Common Script Errors**:

**1. TypeError in Hook**
```
TypeError: Cannot read property 'readPointer' of undefined
File: agent/openssl/openssl_boringssl.ts:123
```

**Cause**: Incorrect function signature or null pointer dereference

**Debug**: Use Chrome Inspector with `-d` flag:
```bash
fritap -d -k keys.log target
# Opens Chrome DevTools on port 9229
# chrome://inspect
```

**2. Memory Access Violation**
```
Error: access violation accessing 0x7fffffff
File: agent/ssl_log.ts:456
```

**Cause**: Invalid memory address (wrong offset, freed memory)

**Solution**: Verify with `--list-libraries` and recalculate offsets

**3. Module Not Found**
```
Error: Module.getExportByName() returned null
```

**Cause**: Library not loaded or incorrect name

**Solution**: Check loaded modules and use pattern-based hooking

**Sources**: [friTap/ssl_logger.py:327-369](), [friTap/friTap.py:407-445]()

---

## Debug Output Analysis

### Interpreting friTap Debug Output

Enable with `-do -v` flags: [friTap/friTap.py:241-244,291-302]()

**Key Debug Messages**:

```bash
fritap -do -v -k keys.log target 2>&1 | tee debug.log
```

**Output Analysis**:

```
# === Platform Detection ===
[DEBUG] [2024-01-15 10:23:45.123] [File: ssl_log.ts:456] Platform: Linux x86_64
[DEBUG] Loading Linux hooking agent

# === Library Enumeration ===
[DEBUG] Found module: libssl.so.3 @ 0x7ffff7800000
[DEBUG] Found module: libcrypto.so.3 @ 0x7ffff7a00000

# === Symbol Resolution ===
[DEBUG] Resolved SSL_read @ 0x7ffff7801234
[DEBUG] Resolved SSL_write @ 0x7ffff7801567
[DEBUG] Failed to resolve SSL_get_session (symbol not found)

# === Hook Installation ===
[INFO] Installed SSL_read hook at 0x7ffff7801234
[INFO] Installed SSL_write hook at 0x7ffff7801567

# === Runtime Traffic ===
[INFO] [SSL_read] 192.168.1.100:54321 --> 93.184.216.34:443
[INFO] [SSL_write] 192.168.1.100:54321 --> 93.184.216.34:443
```

### Debug Message Categories

| Prefix | Source | Meaning |
|--------|--------|---------|
| `[DEBUG]` | Agent TypeScript | Detailed internal operations |
| `[INFO]` | Python/Agent | Normal operation messages |
| `[WARNING]` | Python | Non-fatal issues |
| `[ERROR]` | Python/Agent | Failures requiring attention |
| `[CRITICAL]` | Python | Fatal errors |

**Filter by Category**:
```bash
# Show only errors
grep -i "error\|fail\|exception" debug.log

# Show hook installation
grep -i "installed\|resolved\|hook" debug.log

# Show traffic capture
grep -i "ssl_read\|ssl_write" debug.log
```

**Sources**: [friTap/ssl_logger.py:143-152,228-325](), [friTap/friTap.py:291-302]()

---

## Using --list-libraries for Diagnosis

The `--list-libraries` flag is the primary diagnostic tool for library detection issues.

**Implementation**: [friTap/ssl_logger.py:729-803]()

### Output Structure

```bash
fritap --list-libraries firefox
```

**Output Analysis**:

```
=== [ Loaded Libraries ] ===
- libc.so.6 @ 0x7ffff7c00000 (2097152 bytes)
- libssl.so.3 @ 0x7ffff7800000 (1048576 bytes)
- libcrypto.so.3 @ 0x7ffff7900000 (3145728 bytes)

=== [ Libraries with 'ssl' in their name ] ===
- libssl.so.3

=== [ Libraries with TLS/SSL-related exports ] ===
- libssl.so.3 (142 TLS/SSL exports)
  * SSL_read @ 0x7ffff7801234
  * SSL_write @ 0x7ffff7801567
  * SSL_get_session @ 0x7ffff7801890
  * BIO_get_fd @ 0x7ffff7801abc
  [... 138 more exports]

=== [ Known SSL/TLS Library Detection ] ===
✓ OpenSSL detected:
  - libssl.so.3 @ 0x7ffff7800000
  - libcrypto.so.3 @ 0x7ffff7900000
```

### Using Output for Troubleshooting

**1. Calculate Offsets**:
```
Base address: 0x7ffff7800000 (from --list-libraries)
Function address: 0x7ffff7801234 (SSL_read)
Offset = 0x7ffff7801234 - 0x7ffff7800000 = 0x1234
```

**Create offsets.json**:
```json
{
  "openssl": {
    "SSL_read": {
      "address": "0x1234",
      "absolute": false
    }
  }
}
```

**2. Identify Missing Symbols**:

If `--list-libraries` shows library but no exports:
- Binary is stripped
- Use pattern-based hooking

**3. Verify Library Version**:

Library name indicates version (e.g., `libssl.so.3` vs `libssl.so.1.1`), helping identify compatibility issues.

**Sources**: [friTap/ssl_logger.py:729-803](), [docs/api/cli.md:242-288]()

---

## Cleanup and Resource Management

### Proper Shutdown

friTap implements cleanup handlers to ensure resources are released:

```mermaid
graph TD
    subgraph "Shutdown Signals"
        SIGINT["SIGINT<br/>(Ctrl+C)"]
        SIGTERM["SIGTERM<br/>(Kill Signal)"]
        Normal["Normal Exit"]
    end
    
    subgraph "Cleanup Handler"
        SignalHandler["install_signal_handler()<br/>ssl_logger.py:809-831"]
        FinishFriTap["finish_fritap()<br/>ssl_logger.py:834-848"]
    end
    
    subgraph "Resource Cleanup"
        DetachProcess["detach_with_timeout()<br/>ssl_logger.py:850-872"]
        KeylogClose["Close keylog_file"]
        JsonClose["Close json_file"]
        PCAPClose["pcap_cleanup()<br/>ssl_logger.py:887-910"]
        TempClean["cleanup() Named Pipes<br/>ssl_logger.py:913-939"]
        LsassClean["cleanup_lsass_hook()<br/>friTap.py:182-184"]
    end
    
    SIGINT --> SignalHandler
    SIGTERM --> SignalHandler
    Normal --> FinishFriTap
    
    SignalHandler --> FinishFriTap
    FinishFriTap --> DetachProcess
    FinishFriTap --> KeylogClose
    FinishFriTap --> JsonClose
    DetachProcess --> PCAPClose
    PCAPClose --> TempClean
    TempClean --> LsassClean
```

**Cleanup Order** (from [friTap/ssl_logger.py:834-939]()):

1. **Write JSON summary** if `--json` enabled
2. **Close keylog file** (flush buffers)
3. **Close JSON file**
4. **Detach from process** with 5-second timeout
5. **Close PCAP file** and verify integrity
6. **Remove named pipes** (`/tmp/sharkfin`)
7. **Cleanup LSASS hooks** (Windows only)

### Common Cleanup Issues

**1. Zombie Processes**

**Issue**: friTap exits but target process remains suspended

**Diagnostic**:
```bash
ps aux | grep target_app
# target_app  1234  0.0  0.0  12345  678 ?  T  10:30  0:00
# T status = stopped/suspended
```

**Solution**: Manually resume or kill
```bash
kill -CONT 1234  # Resume
# or
kill -9 1234     # Force kill
```

**2. Incomplete PCAP Files**

**Cause**: friTap terminated before PCAP writer flushed buffers

**Prevention**: Always use Ctrl+C (SIGINT) instead of `kill -9`

**Recovery**: Use `editcap` to repair:
```bash
editcap -F pcap incomplete.pcap repaired.pcap
```

**Sources**: [friTap/ssl_logger.py:809-939](), [friTap/friTap.py:378-456]()

---

## Getting Help

When reporting issues, provide the following diagnostic information:

### Issue Template

```bash
#!/bin/bash
# Diagnostic information collection script

echo "=== System Information ===" > diagnostic_report.txt
uname -a >> diagnostic_report.txt
python --version >> diagnostic_report.txt

echo -e "\n=== friTap/Frida Versions ===" >> diagnostic_report.txt
fritap --version >> diagnostic_report.txt
frida --version >> diagnostic_report.txt
pip list | grep -E "(fritap|frida)" >> diagnostic_report.txt

echo -e "\n=== Device Connection ===" >> diagnostic_report.txt
frida-ls-devices >> diagnostic_report.txt 2>&1

echo -e "\n=== Library Detection ===" >> diagnostic_report.txt
fritap --list-libraries "$1" >> diagnostic_report.txt 2>&1

echo -e "\n=== Debug Run ===" >> diagnostic_report.txt
fritap -do -v "$1" 2>&1 | head -100 >> diagnostic_report.txt

echo "Report saved to diagnostic_report.txt"
```

**Usage**:
```bash
chmod +x collect_diagnostics.sh
./collect_diagnostics.sh target_app
```

### Information Checklist

- [ ] Operating system and version
- [ ] friTap version (`fritap --version`)
- [ ] Frida version (`frida --version`)
- [ ] Target application name/package
- [ ] Complete command line used
- [ ] Full debug output (`-do -v` flags)
- [ ] Library detection output (`--list-libraries`)
- [ ] Error messages (complete stack traces)

### Contact and Resources

- **GitHub Issues**: https://github.com/fkie-cad/friTap/issues
- **GitHub Discussions**: https://github.com/fkie-cad/friTap/discussions
- **Email**: daniel.baier@fkie.fraunhofer.de

**Before Opening Issues**:
1. Search existing issues for similar problems
2. Try all troubleshooting steps from this guide
3. Collect diagnostic information using script above
4. Provide minimal reproduction case if possible

**Sources**: [README.md:292-298](), [docs/troubleshooting/common-issues.md:429-501]()

---

## Next Steps

After resolving issues:

- **Verify Installation**: Return to [Installation](#2.1) if needed
- **Learn Patterns**: See [Pattern-Based Hooking](#6.1) for advanced hooking
- **Platform Guides**: Review platform-specific documentation ([Linux](#4.1), [Windows](#4.2), [Android](#4.3), [iOS](#4.4))
- **CLI Reference**: Complete option reference at [Command-Line Interface](#8)