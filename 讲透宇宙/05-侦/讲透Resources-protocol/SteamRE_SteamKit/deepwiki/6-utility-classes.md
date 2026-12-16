<!-- source: DeepWiki mcp.deepwiki.com · repo SteamRE/SteamKit · page 6 Utility Classes · fetched 2026-11-16 -->

# Utility Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SteamKit2/SteamKit2/Steam/WebAPI/WebAPI.cs](SteamKit2/SteamKit2/Steam/WebAPI/WebAPI.cs)
- [SteamKit2/SteamKit2/Types/KeyValue.cs](SteamKit2/SteamKit2/Types/KeyValue.cs)
- [SteamKit2/SteamKit2/Util/StreamHelpers.cs](SteamKit2/SteamKit2/Util/StreamHelpers.cs)
- [SteamKit2/Tests/CMClientFacts.cs](SteamKit2/Tests/CMClientFacts.cs)
- [SteamKit2/Tests/ClientMsgFacts.cs](SteamKit2/Tests/ClientMsgFacts.cs)
- [SteamKit2/Tests/Helpers/HandlerTestBase.cs](SteamKit2/Tests/Helpers/HandlerTestBase.cs)
- [SteamKit2/Tests/KeyValueFacts.cs](SteamKit2/Tests/KeyValueFacts.cs)
- [SteamKit2/Tests/StreamHelpersFacts.cs](SteamKit2/Tests/StreamHelpersFacts.cs)
- [SteamKit2/Tests/WebAPIFacts.cs](SteamKit2/Tests/WebAPIFacts.cs)

</details>



SteamKit2 provides a collection of utility classes and data structures that support the core functionality of the library. These classes handle common tasks such as data serialization, hierarchical configuration management, Web API interaction, and networking operations.

## Overview of Utility Components

The following diagram illustrates how various utility classes bridge the gap between raw Steam protocol data and high-level C# entities.

```mermaid
graph TD
    subgraph "Data & Serialization"
        KeyValue["KeyValue (Types/KeyValue.cs)"]
        VDF["VDF Parser (KVTextReader)"]
        StreamHelpers["StreamHelpers (Util/StreamHelpers.cs)"]
    end

    subgraph "Web & Discovery"
        WebAPI["WebAPI (Steam/WebAPI/WebAPI.cs)"]
        SmartCM["SmartCMServerList"]
    end

    subgraph "Hardware & System"
        HardwareUtils["HardwareUtils"]
        NetHelpers["NetHelpers"]
    end

    subgraph "Core SteamKit2 Handlers"
        SteamClient["SteamClient"]
        SteamUser["SteamUser"]
    end

    KeyValue -->|Parses| VDF
    StreamHelpers -->|Reads/Writes| KeyValue
    WebAPI -->|Returns| KeyValue
    SmartCM -->|Provides| ConnectionEndpoints["CM Endpoints"]
    ConnectionEndpoints --> SteamClient
    HardwareUtils -->|Identifies| SteamUser
```

Sources: [SteamKit2/SteamKit2/Types/KeyValue.cs:220-221](), [SteamKit2/SteamKit2/Steam/WebAPI/WebAPI.cs:21-22](), [SteamKit2/SteamKit2/Util/StreamHelpers.cs:8-9]()

---

## KeyValue

The `KeyValue` class is a fundamental data structure in SteamKit2, used to represent the hierarchical "Valve Data Format" (VDF). It is used for everything from app metadata (PICS) to local configuration files.

*   **Hierarchical Structure**: Each `KeyValue` node contains a `Name`, a `Value`, and a collection of `Children` `[SteamKit2/SteamKit2/Types/KeyValue.cs:244-247]()`.
*   **Type-Safe Conversion**: Provides helper methods like `AsInteger()`, `AsBoolean()`, and `AsFloat()` to safely parse string values into .NET types `[SteamKit2/Tests/KeyValueFacts.cs:133-181]()`.
*   **Serialization**: Supports both the human-readable VDF text format and Valve's compact binary KeyValue format.

For details, see [KeyValue](#6.1).

Sources: [SteamKit2/SteamKit2/Types/KeyValue.cs:15-215](), [SteamKit2/Tests/KeyValueFacts.cs:84-108]()

---

## WebAPI

The `WebAPI` utility provides a flexible way to interact with Steam's HTTP-based services. It uses a dynamic pattern to allow calling any Web API interface without requiring pre-generated method stubs.

*   **Dynamic Interfaces**: The `WebAPI.Interface` class overrides `DynamicObject` to allow syntax like `webInterface.GetPlayerSummaries(steamids: "...")` `[SteamKit2/SteamKit2/Steam/WebAPI/WebAPI.cs:63-65]()`.
*   **Configuration Integration**: Integrates with `SteamConfiguration` to manage API keys and base addresses `[SteamKit2/Tests/WebAPIFacts.cs:33-44]()`.
*   **Response Handling**: Wraps results in `WebAPIResponse<T>` and provides `KeyValue` representations of JSON/VDF responses `[SteamKit2/SteamKit2/Steam/WebAPI/WebAPI.cs:26-48]()`.

For details, see [WebAPI](#6.2).

Sources: [SteamKit2/SteamKit2/Steam/WebAPI/WebAPI.cs:98-114](), [SteamKit2/Tests/WebAPIFacts.cs:131-163]()

---

## Server Discovery

The server discovery system ensures that SteamKit2 can always find a Connection Manager (CM) to connect to, even if hardcoded addresses are blocked or outdated.

*   **SmartCMServerList**: Tracks server quality and latency to prioritize the best available CMs.
*   **Multi-tiered Fallback**: Attempts to resolve servers via the Web API, then local cache providers, and finally built-in defaults.
*   **IServerListProvider**: An interface allowing developers to customize how server lists are persisted (e.g., to a database or file).

For details, see [Server Discovery](#6.3).

---

## Stream and Network Helpers

These low-level utilities handle the heavy lifting of binary I/O and network address manipulation.

*   **StreamHelpers**: Extension methods for `System.IO.Stream` that handle Steam-specific patterns like null-terminated UTF-8 strings and little-endian primitive reading `[SteamKit2/SteamKit2/Util/StreamHelpers.cs:10-167]()`.
*   **NetHelpers**: Utilities for converting IP addresses between `uint`, `string`, and `IPAddress` formats, and parsing port numbers.
*   **DateUtils**: Helpers for converting between Steam's Unix timestamps and .NET `DateTime` objects.

For details, see [Stream and Network Helpers](#6.4).

Sources: [SteamKit2/SteamKit2/Util/StreamHelpers.cs:68-95](), [SteamKit2/Tests/StreamHelpersFacts.cs:17-60]()

---

## Hardware Identification

Steam uses hardware identifiers to track "authorized devices" and for Steam Guard security.

*   **HardwareUtils**: Generates a unique `MachineID` based on system components.
*   **IMachineInfoProvider**: An abstraction layer that allows SteamKit2 to gather system information across Windows, macOS, and Linux.
*   **Platform Support**: Includes logic to detect OS versions and hardware capabilities to populate the `CStore_GetDiskSpace_Request` and logon messages.

For details, see [Hardware Identification](#6.5).

---

## Utility Integration Summary

| Utility Area | Key Class | Primary Responsibility |
| :--- | :--- | :--- |
| **Data** | `KeyValue` | Hierarchical VDF parsing and type conversion. |
| **Web** | `WebAPI` | Dynamic Steam Web API request execution. |
| **Networking** | `NetHelpers` | IP address and endpoint manipulation. |
| **I/O** | `StreamHelpers` | Binary serialization of protocol primitives. |
| **System** | `HardwareUtils` | Generation of unique hardware identifiers. |

Sources: [SteamKit2/SteamKit2/Types/KeyValue.cs:220]() , [SteamKit2/SteamKit2/Steam/WebAPI/WebAPI.cs:21](), [SteamKit2/SteamKit2/Util/StreamHelpers.cs:8]()

---

