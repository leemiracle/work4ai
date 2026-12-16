<!-- source: DeepWiki mcp.deepwiki.com · repo fkie-cad/friTap · page 11 Troubleshooting · fetched 2026-11-16 -->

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