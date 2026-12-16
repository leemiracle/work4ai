<!-- source: DeepWiki mcp.deepwiki.com · repo doronz88/pymobiledevice3 · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/markdown-lint.yml](.github/workflows/markdown-lint.yml)
- [AGENTS.md](AGENTS.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/guides/python-api.md](docs/guides/python-api.md)
- [docs/guides/writing-commands-with-service-provider.md](docs/guides/writing-commands-with-service-provider.md)
- [docs/index.md](docs/index.md)
- [docs/installation.md](docs/installation.md)
- [markdownlint-config.json](markdownlint-config.json)
- [misc/RemoteXPC.md](misc/RemoteXPC.md)
- [misc/pyinstaller.md](misc/pyinstaller.md)
- [misc/understanding_idevice_protocol_layers.md](misc/understanding_idevice_protocol_layers.md)
- [pymobiledevice3/bonjour.py](pymobiledevice3/bonjour.py)
- [pymobiledevice3/cli/bonjour.py](pymobiledevice3/cli/bonjour.py)

</details>



This page introduces `pymobiledevice3`, describes its purpose, features, supported platforms, high-level architecture, and provides a map to the rest of this documentation [README.md:11-18](). For installation steps and platform-specific requirements, see [Installation and Platform Requirements](#1.2) [README.md:38](). For project configuration and build details, see [Project Structure and Build System](#1.1) [README.md:45](). For hands-on usage examples, see [Quick Start Guide](#1.3) [README.md:39](). For supplementary deep-dive materials, reference the guides under `docs/guides/` (such as [Python API Guide](docs/guides/python-api.md) [README.md:41]() and [CLI Recipes](docs/guides/cli-recipes.md) [README.md:39]()) and the technical articles under `misc/` (such as [Understanding iDevice Protocol Layers](misc/understanding_idevice_protocol_layers.md) and [RemoteXPC](misc/RemoteXPC.md) [README.md:43]()).

Sources: [README.md:11-45](), [docs/index.md:3-56]()

---

## What Is pymobiledevice3?

`pymobiledevice3` is a pure-Python 3 implementation for interacting with iOS devices (iPhone, iPad, etc.) [README.md:11](). It implements device-side protocols entirely in Python, making it portable across Windows, Linux, and macOS without requiring native Apple frameworks [README.md:11-12]().

The project exposes both a comprehensive command-line tool and a Python API [README.md:11-12](). The CLI is powered by `typer` and `typer-injector`, utilizing dynamic command loading via command groups defined in the codebase [CONTRIBUTING.md:40-41](), [AGENTS.md:32-33]().

It is supported across major operating systems:
*   **Windows**: Uses "Apple Mobile Service" (iTunes) drivers to expose the `usbmuxd` daemon API over TCP port 27015 [misc/understanding_idevice_protocol_layers.md:78-81]().
*   **Linux**: Requires `usbmuxd` (USB only) or `usbmuxd2` (USB and Wi-Fi) [misc/understanding_idevice_protocol_layers.md:82-86]().
*   **macOS**: Uses the built-in `usbmuxd` daemon [misc/understanding_idevice_protocol_layers.md:76]().

Sources: [README.md:11-13](), [CONTRIBUTING.md:40-41](), [AGENTS.md:32-33](), [misc/understanding_idevice_protocol_layers.md:76-86]()

---

## Key Capabilities

| Category | Features |
|---|---|
| **Connectivity** | `usbmux` (USB), `bonjour` (Wi-Fi), TCP port forwarding [README.md:14-16](), [misc/understanding_idevice_protocol_layers.md:29-35]() |
| **Monitoring** | `syslog` and `oslog` streaming, Network sniffing (`pcap`) [README.md:14-16]() |
| **File Access** | `afc` file access, Crash report collection, App management [README.md:14-16]() |
| **Developer Tools** | DDI/DVT instruments, `webinspector` automation, Location simulation [README.md:14-16]() |
| **System Mgmt** | Profile management, SpringBoard options, Activation [README.md:14-16]() |
| **Maintenance** | Firmware update (`restore`), Recovery/DFU workflows, Backup [README.md:14-16]() |

Sources: [README.md:14-16](), [misc/understanding_idevice_protocol_layers.md:13-25]()

---

## High-Level Architecture

The architecture bridges high-level CLI commands and Python API callers to low-level device protocols via a layered stack [README.md:11-18]().

Title: Overall System Architecture

```mermaid
graph TB
    subgraph "User Interface Layer"
    CLI[""pymobiledevice3 CLI"<br/>"Pmd3TyperGroup""]
    PY_API[""Python API""]
    end
    
    subgraph "Connection Methods"
    USB[""usbmuxd daemon"<br/>"usbmux.py""]
    WiFi[""Bonjour mDNS"<br/>"bonjour.py""]
    Tunneld[""Tunnel Service"<br/>"TunneldRunner""]
    end
    
    subgraph "Core Services Layer"
    Lockdown[""LockdownClient"<br/>"Pairing & Session Mgmt""]
    ServiceConn[""ServiceConnection"<br/>"Socket/Plist Protocol""]
    
    subgraph "Specialized Services"
    AFC[""AFC File Access"<br/>"AfcService""]
    DVT[""DVT Instruments"<br/>"DvtProvider" / "DtxServiceProvider""]
    Syslog[""OS Trace"<br/>"OsTraceService""]
    Restore[""Firmware Restore"<br/>"restore" / "irecv""]
    end
    end
    
    subgraph "iOS Device"
    Device[""iOS Device"<br/>"lockdownd", "remoted""]
    end
    
    CLI --> USB
    CLI --> WiFi
    CLI --> Tunneld
    
    USB --> Lockdown
    WiFi --> Lockdown
    Tunneld --> Lockdown
    
    Lockdown --> ServiceConn
    
    ServiceConn --> AFC
    ServiceConn --> DVT
    ServiceConn --> Syslog
    ServiceConn --> Restore
    
    AFC --> Device
    DVT --> Device
    Syslog --> Device
    Restore --> Device
```

**Layer Responsibilities:**
1.  **User Interface Layer**: Typer-based CLI implemented via `InjectingTyper` and command dispatching modules [pymobiledevice3/cli/bonjour.py:5-16](), [AGENTS.md:32-33]().
2.  **Connection Methods**: Handles discovery via `usbmux` [misc/understanding_idevice_protocol_layers.md:29-35]() or `bonjour` [pymobiledevice3/bonjour.py:22-26](). iOS 17+ relies on secure tunneling for developer services [README.md:40-43]().
3.  **Core Services Layer**: `LockdownClient` manages the initial handshake and classic service spawning [misc/understanding_idevice_protocol_layers.md:92-98](). Remote Service Discovery (RSD) handles iOS 17+ service discovery [misc/RemoteXPC.md:43-54]().

Sources: [misc/understanding_idevice_protocol_layers.md:13-110](), [README.md:11-43](), [pymobiledevice3/bonjour.py:22-26](), [pymobiledevice3/cli/bonjour.py:5-16](), [misc/RemoteXPC.md:43-54](), [AGENTS.md:32-33]()

---

## iOS 17+ Tunneling Architecture

Modern iOS versions (17.0+) require a tunnel-based transport for developer services [misc/RemoteXPC.md:17-28](). This involves a complex handshake using Secure Remote Password (SRP), virtual network interfaces, and QUIC/TCP protocols [misc/RemoteXPC.md:17-28](), [misc/RemoteXPC.md:180-187]().

Title: Tunneling Bridge Architecture

```mermaid
graph LR
    subgraph "Host Code Space"
    TCORE[""TunneldCore"<br/>"pymobiledevice3.tunneld.api""]
    RPP[""RemotePairingProtocol"<br/>"SRP Handshake""]
    TUN[""Virtual Interface"<br/>"pytun-pmd3" / "TunTap""]
    end
    
    subgraph "Protocols"
    QUIC[""QUIC Transport"<br/>"qh3""]
    TCP[""TCP Transport"<br/>"sslpsk-pmd3""]
    end
    
    subgraph "Device System Space"
    REMOTED[""remoted Daemon"<br/>"Tunnel Endpoint""]
    RSD[""RemoteServiceDiscoveryService"<br/>"Discovery""]
    end
    
    TCORE --> RPP
    RPP --> QUIC
    RPP --> TCP
    QUIC --> TUN
    TCP --> TUN
    TUN -- "IPv6 Traffic" --> REMOTED
    REMOTED --> RSD
```

**Key Components:**
*   **`tunneld`**: Persistent server monitoring device availability via USB, WiFi, and usbmux to trigger tunnel creation [README.md:40-43]().
*   **`RemotePairingProtocol`**: Implements the SRP-based pairing and key exchange for secure tunnels [misc/RemoteXPC.md:180-187]().
*   **`RemoteServiceDiscoveryService`**: Discovers services available over the established tunnel by connecting to the RSD port [misc/RemoteXPC.md:43-54]().
*   **Userspace Tunneling**: A no-root option using `pymobiledevice3` internal stack to establish tunnels in-process [README.md:40-43](), [docs/guides/python-api.md:23-28]().

Sources: [README.md:40-43](), [misc/RemoteXPC.md:17-54](), [misc/RemoteXPC.md:180-187](), [docs/guides/python-api.md:23-28]()

---

## Documentation Map and Child Pages

For detailed technical specifications, explore the child pages and supplementary guides:

- **1.1. Project Structure and Build System**: For details on build configuration, dependencies, CI/CD, packaging via `pyproject.toml`, PyInstaller executable generation, and GitHub Actions workflows, see Project Structure and Build System and [misc/pyinstaller.md:1-37](), [README.md:45]().
- **1.2. Installation and Platform Requirements**: For installation methods, platform-specific notes (macOS `remoted`, Windows `wintun`, Linux `usbmuxd`), platform utilities (`osu/`), and system requirements, see Installation and Platform Requirements and [README.md:18-22]().
- **1.3. Quick Start Guide**: For quick examples of common operations (listing devices, accessing files, viewing logs), see Quick Start Guide, [README.md:38-41](), and [README.md:24-30]().
- **Supplementary Guides**: Explore Python API Guide (`docs/guides/python-api.md`) for programmatic usage [README.md:41]() and [Understanding iDevice Protocol Layers](misc/understanding_idevice_protocol_layers.md) for deep protocol internals [README.md:43]().

Sources: [README.md:18-45](), [misc/pyinstaller.md:1-37]()

---

