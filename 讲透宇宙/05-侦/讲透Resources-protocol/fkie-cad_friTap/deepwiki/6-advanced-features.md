<!-- source: DeepWiki mcp.deepwiki.com · repo fkie-cad/friTap · page 6 Advanced Features · fetched 2026-11-16 -->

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

