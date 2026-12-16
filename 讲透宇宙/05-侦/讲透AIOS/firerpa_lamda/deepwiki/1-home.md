<!-- source: DeepWiki mcp.deepwiki.com · repo firerpa/lamda · page 1 Home · fetched 2026-11-16 -->

# Home

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DISCLAIMER.TXT](DISCLAIMER.TXT)
- [README.md](README.md)
- [lamda/__init__.py](lamda/__init__.py)

</details>



LAMDA (Licensed Android Modular Device Automation) is a professional Android automation and reverse engineering framework designed to simplify mobile device control, application testing, and security analysis. This framework provides comprehensive programmatic access to Android devices through a client-server architecture, offering extensive capabilities for UI automation, application management, network traffic interception, and system control.

## Introduction

LAMDA is a robust Android automation solution that supports Android versions 6.0 through 15 across various environments including physical devices, emulators, and cloud platforms. The framework is built with a focus on stability, compatibility, and large-scale deployment scenarios.

```mermaid
graph TD
    subgraph "Overview"
        Client["Python Client<br>(User's Computer)"]
        Server["LAMDA Server<br>(Android Device)"]
        Features["Core Capabilities"]
    end
    
    Client <--> |"gRPC Protocol"| Server
    Server --> Features
    
    Features --> UI["UI Automation"]
    Features --> App["Application Management"]
    Features --> Net["Network Tools"]
    Features --> Sys["System Control"]
    Features --> Ext["Extensions"]
```

Sources: [README.md:24-26](), [README.md:31-33]()

## Key Features

LAMDA provides a comprehensive toolset for Android device automation and analysis:

| Category | Capabilities |
|----------|-------------|
| UI Automation | Element selection, clicking, swiping, screenshots, hierarchy inspection |
| Application Management | Installation, launching, permissions control, instrumentation |
| Network Analysis | MITM proxy, OpenVPN integration, global proxy, DNS proxying |
| System Control | Shell command execution, system properties, settings management |
| Security Tools | SELinux manipulation, certificate installation, Frida integration |
| Extensions | HTTP extensions, MCP (Model Context Protocol) support |

The framework is built to be simple to set up while providing advanced functionality for complex automation scenarios and security testing requirements.

Sources: [README.md:31-33]()

## System Architecture

LAMDA follows a client-server architecture where a Python client communicates with a server component running on an Android device.

```mermaid
flowchart TB
    subgraph "Client Side (Python)"
        PythonSDK["LAMDA Python SDK<br>v8.22"]
        Device["Device Class<br>(Main Entry Point)"]
        Stubs["Service Stubs"]
    end
    
    subgraph "Communication"
        gRPC["gRPC Protocol"]
    end
    
    subgraph "Server Side (Android)"
        LAMDAServer["LAMDA Server"]
        Services["Core Services"]
    end

    PythonSDK --> Device
    Device --> Stubs
    Stubs --> gRPC
    gRPC --> LAMDAServer
    LAMDAServer --> Services
    
    Services --> UiAutomator["UiAutomator Service"]
    Services --> AppMgmt["Application Service"]
    Services --> FileOps["File Operations Service"]
    Services --> Settings["Settings Service"]
    Services --> ShellExec["Shell Execution Service"]
    Services --> ProxySvc["Proxy Service"]
    Services --> DebugSvc["Debug Service"]
    Services --> WifiSvc["WiFi Service"]
```

Sources: [lamda/__init__.py:5](), [README.md:17-19]()

## Client-Server Communication

The client and server components communicate through a secure gRPC channel, with the client sending requests and the server executing commands on the Android device.

```mermaid
sequenceDiagram
    participant Client as Python Client
    participant Server as LAMDA Server
    participant Android as Android System
    
    Client->>Server: Send gRPC request
    Server->>Android: Execute command
    Android-->>Server: Return result
    Server-->>Client: Send gRPC response
    
    Note over Client,Server: Communication secured with TLS
```

This architecture allows for efficient, structured communication between client scripts and the Android device, enabling complex automation workflows.

Sources: [README.md:31-33]()

## Core Components

### Python Client API

The Python SDK provides a comprehensive API for interacting with Android devices programmatically. The `Device` class serves as the main entry point to access various services through specialized stubs.

For detailed documentation on the Python client API, see [Client API](#3.1).

### UI Automation

LAMDA offers powerful UI automation capabilities through its UiAutomator service, allowing precise control over UI elements for testing and automation scenarios.

For more information on UI automation features, see [UI Automation](#3.2).

### Application Management

The framework provides extensive application management features including installation, launching, permission control, and more.

For details on application management, see [Application Management](#3.3).

### Network Features

LAMDA includes various network tools for traffic interception, analysis, and modification, making it valuable for security research and testing.

For comprehensive documentation on network capabilities, see [Network Features](#3.4).

Sources: [README.md:31-33]()

## Technical Requirements

- Python 3.6 or higher
- Android device with root access (Android 6.0-15)
- Supports emulators, physical devices, and cloud platforms

Note that LAMDA requires root access on the target Android device to provide its full range of capabilities.

Sources: [README.md:7-11](), [DISCLAIMER.TXT:6-8]()

## Legal and Security Considerations

LAMDA is designed for legitimate security analysis, testing, and automation tasks. Users should be aware of potential risks and legal implications when using the framework:

- Root access requirement increases security risks
- The tool should be used on dedicated testing devices without sensitive data
- Users must comply with all applicable laws and regulations
- The tool should only be used for authorized testing and analysis

For complete information on security and legal considerations, see [Security and Legal](#7).

Sources: [DISCLAIMER.TXT:1-34]()

## Getting Started

To begin using LAMDA for your Android automation needs, refer to the following resources:

- [Getting Started](#2) - Overview of initial setup and basic usage
- [Installation](#2.1) - Detailed installation instructions
- [Configuration](#2.2) - Configuration guide for the LAMDA system

## Integration with AI and RPA Systems

LAMDA supports the Model Context Protocol (MCP), enabling integration with AI systems for automated task generation and execution. This makes it suitable for Robotic Process Automation (RPA) workflows on mobile platforms.

The FireRPA extension further enhances AI-driven automation capabilities.

For more information on AI integration, see [FireRPA Extension](#5.1).

Sources: [README.md:14-15](), [README.md:19-20]()

---

