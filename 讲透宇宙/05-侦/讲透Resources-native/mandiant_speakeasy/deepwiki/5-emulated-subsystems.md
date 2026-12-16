<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/speakeasy · page 5 Emulated Subsystems · fetched 2026-11-16 -->

# Emulated Subsystems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [speakeasy/windows/cryptman.py](speakeasy/windows/cryptman.py)
- [speakeasy/windows/fileman.py](speakeasy/windows/fileman.py)
- [speakeasy/windows/netman.py](speakeasy/windows/netman.py)
- [speakeasy/windows/regman.py](speakeasy/windows/regman.py)
- [speakeasy/windows/sessman.py](speakeasy/windows/sessman.py)
- [speakeasy/winenv/defs/registry/reg.py](speakeasy/winenv/defs/registry/reg.py)

</details>



## Overview

This page provides a high-level overview of the core OS subsystems emulated by Speakeasy. These subsystems work in concert to provide a consistent Windows environment for malware, allowing it to interact with a virtualized file system, registry, network, and session manager without impacting the host system.

Each subsystem is managed by a specific manager class (e.g., `FileManager`, `RegistryManager`) which is typically initialized within the `WindowsEmulator` [speakeasy/windows/winemu.py:106-112]().

## Subsystem Architecture

The following diagram maps the high-level subsystem names to their respective implementation classes in the codebase.

### Subsystem Entity Map
```mermaid
flowchart TD
    subgraph "Logic Space"
        FS["File System"]
        REG["Registry"]
        NET["Network"]
        SESS["Session/UI"]
        CRY["Cryptography"]
    end

    subgraph "Code Entity Space (speakeasy/windows/)"
        FM["FileManager
        (fileman.py)"]
        RM["RegistryManager
        (regman.py)"]
        NM["NetworkManager
        (netman.py)"]
        SM["SessionManager
        (sessman.py)"]
        CM["CryptoManager
        (cryptman.py)"]
    end

    FS --> FM
    REG --> RM
    NET --> NM
    SESS --> SM
    CRY --> CM

    subgraph "Data Objects"
        File["File / Pipe"]
        RegKey["RegKey / RegValue"]
        Socket["Socket / WininetRequest"]
        Window["Window / Desktop"]
    end

    FM -.-> File
    RM -.-> RegKey
    NM -.-> Socket
    SM -.-> Window
```
Sources: [speakeasy/windows/fileman.py:212-216](), [speakeasy/windows/regman.py:92-97](), [speakeasy/windows/netman.py:288-292](), [speakeasy/windows/sessman.py:94-100](), [speakeasy/windows/cryptman.py:47-52]()

---

## File System Emulation
The `FileManager` class handles all I/O operations directed at the file system. It translates Windows paths into virtual file objects and manages file handles.

*   **Virtualization**: It uses a configuration-driven approach to map emulated paths to host files or synthetic data [speakeasy/windows/fileman.py:237-242]().
*   **Memory Mapping**: Supports `MapViewOfFile` logic via `FileMap` and `MapView` classes [speakeasy/windows/fileman.py:30-60]().
*   **Special Objects**: Handles named pipes through the `Pipe` class [speakeasy/windows/fileman.py:191-198]().

For details, see [File System Emulation](#5.1).
Sources: [speakeasy/windows/fileman.py:67-74](), [speakeasy/windows/fileman.py:212-228]()

## Registry Emulation
The `RegistryManager` provides a hierarchical key-value store that mimics the Windows Registry.

*   **Hives**: Initializes standard hives like `HKEY_LOCAL_MACHINE` and `HKEY_CURRENT_USER` [speakeasy/windows/regman.py:104-108]().
*   **Volatility**: Keys can be created dynamically during emulation or pre-populated from the `SpeakeasyConfig` [speakeasy/windows/regman.py:159-176]().
*   **Data Types**: Supports standard types such as `REG_SZ`, `REG_DWORD`, and `REG_BINARY` [speakeasy/winenv/defs/registry/reg.py:7-13]().

For details, see [Registry Emulation](#5.2).
Sources: [speakeasy/windows/regman.py:15-24](), [speakeasy/windows/regman.py:57-65]()

## Network Emulation
The network subsystem captures and responds to network activity, preventing actual traffic from leaving the analysis environment.

*   **Sockets**: Emulates Berkeley-style sockets and Windows Sockets (Winsock) via the `Socket` class [speakeasy/windows/netman.py:31-45]().
*   **High-Level Protocols**: Provides specific handlers for `WinInet` and `WinHTTP` components, allowing for stateful HTTP request/response simulation [speakeasy/windows/netman.py:84-110]().
*   **Kernel Network**: Supports WSK (Winsock Kernel) for drivers [speakeasy/windows/netman.py:75-81]().

For details, see [Network Emulation](#5.3).
Sources: [speakeasy/windows/netman.py:232-234](), [speakeasy/windows/netman.py:288-305]()

## Session and Window Management
The `SessionManager` tracks the interactive state of the emulated Windows environment.

*   **Hierarchy**: Manages the relationship between Sessions, Window Stations, and Desktops [speakeasy/windows/sessman.py:111-123]().
*   **UI Elements**: Tracks registered window classes (`WindowClass`) and active windows (`Window`) [speakeasy/windows/sessman.py:72-91]().
*   **Interactivity**: Provides handles for Device Contexts (DC) used in GDI operations [speakeasy/windows/sessman.py:147-148]().

For details, see [Session and Window Management](#5.4).
Sources: [speakeasy/windows/sessman.py:22-29](), [speakeasy/windows/sessman.py:94-108]()

## Cryptographic Services
The `CryptoManager` manages cryptographic contexts and keys used by `advapi32` and `bcrypt` APIs.

*   **Contexts**: Tracks `CryptContext` objects which store provider information and flags [speakeasy/windows/cryptman.py:14-27]().
*   **Key Management**: Handles the importing and generation of `CryptKey` objects [speakeasy/windows/cryptman.py:4-11]().

Sources: [speakeasy/windows/cryptman.py:47-55](), [speakeasy/windows/cryptman.py:57-62]()

---

## Subsystem Interaction Flow

The following sequence diagram demonstrates how the `WindowsEmulator` coordinates these subsystems when an API is called.

### API to Subsystem Flow
```mermaid
sequenceDiagram
    participant Malware as "Emulated Malware"
    participant Hook as "API Hook (apihook.py)"
    participant Handler as "API Handler (e.g. kernel32.py)"
    participant FM as "FileManager"
    participant OM as "ObjectManager"

    Malware->>Hook: Call CreateFileW()
    Hook->>Handler: Route to CreateFileW
    Handler->>FM: file_open("C:\config.dat")
    FM->>FM: Resolve path & check config
    FM-->>Handler: Return File Object
    Handler->>OM: new_object(FileObject)
    OM-->>Handler: Return Handle (0x80)
    Handler-->>Malware: Return 0x80
```
Sources: [speakeasy/windows/winemu.py:1142-1155](), [speakeasy/windows/fileman.py:255-265](), [speakeasy/windows/objman.py:1-20]() (implied by context of ObjectManager in winemu)

---

