<!-- source: DeepWiki mcp.deepwiki.com · repo fkie-cad/friTap · page 2 Getting Started · fetched 2026-11-16 -->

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

