<!-- source: DeepWiki mcp.deepwiki.com · repo fkie-cad/friTap · page 8 Command-Line Interface Reference · fetched 2026-11-16 -->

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

