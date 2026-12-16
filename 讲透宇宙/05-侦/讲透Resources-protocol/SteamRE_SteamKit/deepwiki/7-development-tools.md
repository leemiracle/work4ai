<!-- source: DeepWiki mcp.deepwiki.com · repo SteamRE/SteamKit · page 7 Development Tools · fetched 2026-11-16 -->

# Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/steamkit2-build.yaml](.github/workflows/steamkit2-build.yaml)
- [.github/workflows/steamkit2-release.yaml](.github/workflows/steamkit2-release.yaml)
- [.github/workflows/update-protobufs.yaml](.github/workflows/update-protobufs.yaml)
- [Resources/NetHook2/NetHook2/crypto.cpp](Resources/NetHook2/NetHook2/crypto.cpp)
- [Resources/NetHook2/NetHook2/crypto.h](Resources/NetHook2/NetHook2/crypto.h)
- [Resources/NetHook2/NetHook2/logger.cpp](Resources/NetHook2/NetHook2/logger.cpp)
- [Resources/NetHook2/NetHook2/logger.h](Resources/NetHook2/NetHook2/logger.h)
- [Resources/NetHook2/NetHook2/net.cpp](Resources/NetHook2/NetHook2/net.cpp)
- [Resources/NetHook2/NetHook2/net.h](Resources/NetHook2/NetHook2/net.h)
- [Resources/NetHook2/NetHook2/steam/emsg.h](Resources/NetHook2/NetHook2/steam/emsg.h)
- [Resources/NetHook2/NetHook2/steam/net.h](Resources/NetHook2/NetHook2/steam/net.h)
- [Resources/NetHook2/NetHook2/steamclient.h](Resources/NetHook2/NetHook2/steamclient.h)
- [global.json](global.json)
- [readme.md](readme.md)

</details>



This page provides documentation for the development and debugging tools included in the SteamKit repository. These tools are used for protocol analysis, message inspection, and maintaining the library's protocol definitions.

## Tools Overview

SteamKit includes a suite of specialized tools that bridge the gap between the native Steam client's binary communication and the C# entity space used by the library.

| Tool | Purpose |
|------|---------|
| [NetHook2](#7.1) | Native DLL for intercepting and dumping Steam network traffic. |
| [NetHookAnalyzer2](#7.2) | GUI application for parsing and visualizing NetHook2 binary dumps. |
| [ProtobufDumper](#7.3) | Tool for extracting `.proto` definitions from Steam binaries. |
| [Code Generation Tools](#7.4) | Utilities for generating C# code from protocol definitions. |

```mermaid
graph TD
    subgraph "Capture & Analysis"
        A["Steam Client (Native)"] -- "Injects" --> B["NetHook2.dll"]
        B -- "Dumps .bin" --> C["Local Filesystem"]
        C -- "Parses" --> D["NetHookAnalyzer2.exe"]
    end

    subgraph "Protocol Maintenance"
        E["Steam Binaries"] -- "Scan" --> F["ProtobufDumper.exe"]
        F -- "Extract" --> G[".proto Files"]
        G -- "Generate" --> H["ProtobufGen.exe"]
        I[".steamd Files"] -- "Parse" --> J["SteamLanguageParser.exe"]
        H & J -- "C# Code" --> K["SteamKit2 Library"]
    end
```
Sources: [.github/workflows/steamkit2-build.yaml:33-47](), [readme.md:6-7]()

## NetHook2

NetHook2 is a native C++ DLL designed to be injected into the Steam client process. It utilizes function hooking to intercept network traffic before it is encrypted or after it has been decrypted.

- **Hooking Mechanism**: Uses `CSimpleScan` to locate functions in `steamclient.dll` via byte patterns [Resources/NetHook2/NetHook2/crypto.cpp:35-48]() and `CSimpleDetour` to redirect execution [Resources/NetHook2/NetHook2/crypto.cpp:78-79]().
- **Interception Points**:
    - **Encryption**: Hooks `SymmetricEncryptChosenIV` to capture outgoing messages [Resources/NetHook2/NetHook2/crypto.cpp:100-105]().
    - **WebSocket**: Hooks `BBuildAndAsyncSendFrame` for WebSocket traffic [Resources/NetHook2/NetHook2/net.cpp:105-126]().
    - **Connection Manager**: Hooks `RecvPkt` to capture incoming packets [Resources/NetHook2/NetHook2/net.cpp:128-138]().
- **Logging**: Messages are saved as `.bin` files in a session-specific directory within a `nethook` folder [Resources/NetHook2/NetHook2/logger.cpp:21-36](). It automatically handles `k_EMsgMulti` by decompressing and multiplexing the contained messages [Resources/NetHook2/NetHook2/logger.cpp:78-85]().

For details, see [NetHook2](#7.1).

Sources: [Resources/NetHook2/NetHook2/crypto.cpp:32-87](), [Resources/NetHook2/NetHook2/net.cpp:20-87](), [Resources/NetHook2/NetHook2/logger.cpp:15-37]()

## NetHookAnalyzer2

NetHookAnalyzer2 is a GUI application used to inspect the binary dumps produced by NetHook2. It transforms raw bytes back into human-readable structures.

- **Visualization**: Uses `TreeNodeObjectExplorer` to represent complex message hierarchies [Resources/NetHookAnalyzer2/NetHookAnalyzer2/TreeNodeObjectExplorer.cs]().
- **Specialization System**: Implements an `ISpecialization` system to handle specific message types, such as those requiring decompression or decryption beyond the standard layer.
- **Parsing**: Integrates with the generated SteamKit2 protocol classes to provide type-safe inspection of Protobuf and binary messages.

For details, see [NetHookAnalyzer2](#7.2).

Sources: [.github/workflows/steamkit2-build.yaml:104-108](), [Resources/NetHookAnalyzer2/NetHookAnalyzer2/NetHookAnalyzer2.csproj]()

## ProtobufDumper

ProtobufDumper is a reverse-engineering tool used to keep SteamKit2 up-to-date with Steam's evolving protocol.

- **Extraction**: Scans Steam binaries for `FileDescriptorProto` structures embedded by the compiler.
- **Restoration**: Reconstructs valid `.proto` files from the extracted descriptors.
- **Automation**: Part of the CI/CD pipeline to detect protocol changes in the Steam client [Resources/ProtobufGen/update.ps1]().

For details, see [ProtobufDumper](#7.3).

Sources: [.github/workflows/steamkit2-build.yaml:42-43](), [.github/workflows/update-protobufs.yaml:26-29]()

## Code Generation Tools

These tools automate the creation of C# source code from protocol definition files, ensuring the library remains type-safe and performant.

- **SteamLanguageParser**: Processes `.steamd` files (Steam's proprietary domain-specific language) to generate C# enums and serialization logic [Resources/SteamLanguageParser/SteamLanguageParser.csproj]().
- **ProtobufGen**: A wrapper around `protobuf-net` or similar tools to generate C# classes from the `.proto` files extracted by ProtobufDumper [Resources/ProtobufGen/ProtobufGen.sln]().

For details, see [Code Generation Tools](#7.4).

```mermaid
graph LR
    subgraph "Natural Language / Definitions"
        ID1["'LogOn' message definition"]
        ID2["'EMsg' enumeration"]
    end

    subgraph "Code Entity Space"
        ID3["CMsgClientLogon (C# Class)"]
        ID4["EMsg.ClientLogon (C# Enum)"]
    end

    ID1 -- "ProtobufGen" --> ID3
    ID2 -- "SteamLanguageParser" --> ID4
```
Sources: [.github/workflows/steamkit2-build.yaml:36-41](), [.github/workflows/update-protobufs.yaml:26-29]()

---

