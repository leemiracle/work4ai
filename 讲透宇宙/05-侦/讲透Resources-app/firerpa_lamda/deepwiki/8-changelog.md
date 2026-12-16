<!-- source: DeepWiki mcp.deepwiki.com · repo firerpa/lamda · page 8 Changelog · fetched 2026-11-16 -->

# Changelog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.txt](CHANGELOG.txt)
- [lamda/__init__.py](lamda/__init__.py)

</details>



## Overview

This document provides a comprehensive history of all version updates to the LAMDA framework, tracking feature additions, bug fixes, performance improvements, and compatibility enhancements. Understanding the evolution of LAMDA helps users anticipate future development directions and identify when specific capabilities were introduced.

The current version of LAMDA is 8.22 as specified in [lamda/__init__.py:5]().

## Version Release Timeline

```mermaid
timeline
    title LAMDA Version Evolution
    section Recent Versions (8.x)
        8.0 : Multiple app instance support
            : Remote desktop clipboard sharing
            : YAML Frida script persistence
        8.5 : Android 15 support
            : Frida script crash logs
        8.20 : Official MCP plugin
             : Optimized Frida compatibility
        8.22 : New SQLite implementation
             : Enhanced remote desktop features
    section Major Versions (5.x-7.x)
        5.0 : Security vulnerability fixes
            : TLS for all remote services
            : Internal permission restructuring
        7.50 : Android 13/14 support
             : Fixed emulator compatibility 
        7.80 : Persistent Hook scripts
             : Data reporting capabilities
    section Early Versions (3.x)
        3.0 : Initial major release
            : Python 3.11 support
        3.150 : Interface control improvements
              : 4G proxy while on WiFi
```

Sources: [CHANGELOG.txt:1-369]()

## Feature Evolution Map

The following diagram shows how key features in LAMDA have evolved across major versions:

```mermaid
graph TD
    A["Core Framework"] --> B["UI Automation"]
    A --> C["Network Features"]
    A --> D["Application Management"]
    
    B --> E["Enhanced UI Controls\n(v3.x-5.x)"]
    C --> F["Proxy and VPN\n(v3.x-5.x)"]
    D --> G["App Installation\n(v3.x-5.x)"]
    
    E --> H["Multi-device Support\n(v5.x-7.x)"]
    F --> I["Advanced Networking\n(v5.x-7.x)"]
    G --> J["Security Features\n(v5.x-7.x)"]
    
    H --> K["Multi-app Support\n(v7.x-8.x)"]
    I --> L["Proxy Improvements\n(v7.x-8.x)"]
    J --> M["Frida Integration\n(v7.x-8.x)"]
    
    K --> N["Plugin System\n(v8.x+)"]
    L --> N
    M --> N
```

Sources: [CHANGELOG.txt:1-369]()

## Version 8.x (Current Series)

### 8.22 (Latest)
* Updated SQLite implementation
* Added coordinate and RGB display in remote desktop view
* Improved plugin setup logic

Sources: [CHANGELOG.txt:1-5](), [lamda/__init__.py:5]()

### 8.20
* Added official MCP plugin
* Optimized Frida compatibility
* Improved MCP protocol implementation
* Fixed self-recovery logic

Sources: [CHANGELOG.txt:6-11]()

### 8.18
* Rolled back Frida version with known bugs
* Added support for MCP and HTTP extension plugins

Sources: [CHANGELOG.txt:12-15]()

### 8.15
* Fixed service availability issues
* Added support for calling exported scripts using jsonrpc
* Fixed SSH user directory issues
* Updated various submodules

Sources: [CHANGELOG.txt:16-21]()

### 8.12
* Fixed touch input issues
* Added tool scripts
* Enhanced stability

Sources: [CHANGELOG.txt:22-26]()

### 8.10
* Optimized self-recovery logic
* Improved touch input compatibility

Sources: [CHANGELOG.txt:27-30]()

### 8.9
* Fixed parsing errors

Sources: [CHANGELOG.txt:31-33]()

### 8.8
* Added AMQP support for Frida data reporting
* Fixed certificate issues caused by upstream library changes
* Fixed resource release issues during service restart

Sources: [CHANGELOG.txt:34-38]()

### 8.5
* Optimized clipboard sharing logic
* Added Frida script crash logs
* Added support for Android 15

Sources: [CHANGELOG.txt:39-43]()

### 8.0
* Added full support for multiple app instances
* Added clipboard sharing in remote desktop
* Added configuration fixes for opening apps on certain device models
* Added persistent Frida scripts using YAML
* Fixed compatibility with Android 6.0 and other lower versions
* Fixed automation-related issues on higher Android versions
* Removed/renamed several methods
* Updated underlying implementation

Sources: [CHANGELOG.txt:44-53]()

## Version 7.x Series

### 7.90
* Added spawn mode support for persistent scripts
* Added log output support for persistent scripts
* Fixed `dump_window_hierarchy` method
* Fixed Frida instance retrieval logic

Sources: [CHANGELOG.txt:54-59]()

### 7.85
* Added mDNS service broadcasting
* Added support for selecting all elements matching a selector
* Added automatic retry mechanism in client
* Fixed Bound comparison logic error
* Added support for loading certificates remotely

Sources: [CHANGELOG.txt:60-66]()

### 7.80
* Improved remote screen sharing smoothness
* Added persistent Hook script support
* Added Hook RPC support
* Added data reporting support

Sources: [CHANGELOG.txt:67-72]()

### 7.76 - 7.50
Key improvements in this range:
* Enhanced OCR recognition interface
* Fixed emulator compatibility issues (Leida/Nox)
* Optimized H.264 real-time screen sharing
* Added network subscription service without requiring Frp/OpenVPN
* Added support for multi-user apps
* OpenVPN IPv6 support

Sources: [CHANGELOG.txt:73-140]()

### 7.30 - 7.15
Notable changes:
* Added toast message display interface
* DNS traffic proxying support
* Android 14 (SDK 34) support
* Fixed UI automation functions like scrolling and dragging
* Remote desktop improvements with up to 60fps support
* Improved system file operations

Sources: [CHANGELOG.txt:141-177]()

## Version 5.x Series

### 5.6 - 5.0
Version 5.0 marked a significant security update:
* Fixed a critical security vulnerability
* Implemented TLS for all remote desktop and RPC services
* Restructured internal permissions to minimize non-privileged user risk
* Added Magisk module configuration enhancements
* Added Debian subsystem support
* Improved layout export functionality

Sources: [CHANGELOG.txt:178-214]()

## Version 3.x Series

The 3.x series contained numerous incremental improvements:
* Added UI element highlighting in interface inspection
* Remote desktop touch support and English character input
* Network proxy improvements (HTTP, SOCKS5, DNS)
* Support for dual-finger zooming
* File system operation enhancements
* WebView node discovery improvements
* Added child/sibling selector support

Sources: [CHANGELOG.txt:215-369]()

## Component Update Frequency

The following diagram shows which components of the LAMDA system receive the most frequent updates across versions:

```mermaid
graph TD
    subgraph "Frequently Updated Components"
        F1["UI Automation"]
        F2["Frida Integration"]
        F3["Remote Desktop"]
        F4["Network Proxying"]
    end
    
    subgraph "Moderately Updated Components"
        M1["System Certificates"]
        M2["File Operations"]
        M3["Application Management"]
        M4["Shell Tools"]
    end
    
    subgraph "Less Frequently Updated Components"
        L1["Core Framework"]
        L2["Security Policy"]
        L3["System Settings"]
    end
```

Sources: [CHANGELOG.txt:1-369]()

## Key Feature Introduction Points

The table below shows when significant features were introduced in LAMDA:

| Version | Feature Added |
|---------|---------------|
| 8.22    | Remote desktop coordinate and RGB display |
| 8.20    | Official MCP plugin |
| 8.18    | MCP and HTTP extension plugins |
| 8.5     | Android 15 support |
| 8.0     | Multiple app instance support, YAML Frida scripts |
| 7.85    | mDNS service broadcasting |
| 7.80    | Persistent Hook scripts |
| 7.75    | OCR recognition interface |
| 7.50    | Network subscription without Frp/OpenVPN |
| 7.28    | DNS traffic proxying |
| 7.15    | Android 14 support |
| 5.0     | TLS for all remote services |
| 3.153   | Remote desktop touch support |
| 3.50    | Child/sibling selectors |

Sources: [CHANGELOG.txt:1-369]()

## Version Naming Convention

LAMDA follows a semantic versioning approach with `MAJOR.MINOR` format. Major version changes (e.g., 3.x to 5.x to 7.x to 8.x) typically indicate significant architectural changes or important security updates, while minor version updates introduce new features or fix bugs without breaking compatibility.

Sources: [CHANGELOG.txt:1-369](), [lamda/__init__.py:5]()

---

