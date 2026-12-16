<!-- source: DeepWiki mcp.deepwiki.com · repo SteamRE/SteamKit · page 9 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Directory.Build.props](Directory.Build.props)
- [Resources/Misc/emsg_list_detailed.txt](Resources/Misc/emsg_list_detailed.txt)
- [Resources/ProtobufGen/ProtobufGen/ProtobufGen.csproj](Resources/ProtobufGen/ProtobufGen/ProtobufGen.csproj)
- [Resources/SteamLanguage/emsg.steamd](Resources/SteamLanguage/emsg.steamd)
- [Resources/SteamLanguage/enums.steamd](Resources/SteamLanguage/enums.steamd)
- [Resources/SteamLanguage/eresult.steamd](Resources/SteamLanguage/eresult.steamd)
- [Resources/SteamLanguage/gamecoordinator.steamd](Resources/SteamLanguage/gamecoordinator.steamd)
- [Resources/SteamLanguage/header.steamd](Resources/SteamLanguage/header.steamd)
- [Resources/SteamLanguage/netheader.steamd](Resources/SteamLanguage/netheader.steamd)
- [Resources/SteamLanguage/steammsg.steamd](Resources/SteamLanguage/steammsg.steamd)
- [Resources/SteamLanguageParser/SteamLanguageParser.csproj](Resources/SteamLanguageParser/SteamLanguageParser.csproj)
- [SteamKit2/SteamKit2/Base/Generated/SteamLanguage.cs](SteamKit2/SteamKit2/Base/Generated/SteamLanguage.cs)
- [SteamKit2/SteamKit2/Base/Generated/SteamLanguageInternal.cs](SteamKit2/SteamKit2/Base/Generated/SteamLanguageInternal.cs)
- [SteamKit2/SteamKit2/Networking/Steam3/TcpConnection.cs](SteamKit2/SteamKit2/Networking/Steam3/TcpConnection.cs)
- [SteamKit2/SteamKit2/Networking/Steam3/UdpConnection.cs](SteamKit2/SteamKit2/Networking/Steam3/UdpConnection.cs)
- [SteamKit2/SteamKit2/Properties/AssemblyInfo.cs](SteamKit2/SteamKit2/Properties/AssemblyInfo.cs)
- [SteamKit2/SteamKit2/Steam/CMClient.cs](SteamKit2/SteamKit2/Steam/CMClient.cs)
- [SteamKit2/SteamKit2/Steam/SteamClient/AsyncJobManager.cs](SteamKit2/SteamKit2/Steam/SteamClient/AsyncJobManager.cs)
- [SteamKit2/SteamKit2/Steam/SteamClient/Callbacks.cs](SteamKit2/SteamKit2/Steam/SteamClient/Callbacks.cs)
- [SteamKit2/SteamKit2/Steam/SteamClient/SteamClient.cs](SteamKit2/SteamKit2/Steam/SteamClient/SteamClient.cs)
- [SteamKit2/SteamKit2/SteamKit2.csproj](SteamKit2/SteamKit2/SteamKit2.csproj)
- [SteamKit2/SteamKit2/Types/DepotManifest.cs](SteamKit2/SteamKit2/Types/DepotManifest.cs)
- [SteamKit2/SteamKit2/Types/GameID.cs](SteamKit2/SteamKit2/Types/GameID.cs)
- [SteamKit2/SteamKit2/Types/GlobalID.cs](SteamKit2/SteamKit2/Types/GlobalID.cs)
- [SteamKit2/SteamKit2/Types/JobID.cs](SteamKit2/SteamKit2/Types/JobID.cs)
- [SteamKit2/SteamKit2/Types/Manifest.cs](SteamKit2/SteamKit2/Types/Manifest.cs)
- [SteamKit2/SteamKit2/Types/PubFile.cs](SteamKit2/SteamKit2/Types/PubFile.cs)
- [SteamKit2/SteamKit2/Types/SteamID.cs](SteamKit2/SteamKit2/Types/SteamID.cs)
- [SteamKit2/SteamKit2/Util/Utils.cs](SteamKit2/SteamKit2/Util/Utils.cs)
- [SteamKit2/SteamKit2/Util/ValueStopwatch.cs](SteamKit2/SteamKit2/Util/ValueStopwatch.cs)
- [SteamKit2/SteamKit2/changes.txt](SteamKit2/SteamKit2/changes.txt)
- [SteamKit2/Tests/AsyncJobFacts.cs](SteamKit2/Tests/AsyncJobFacts.cs)
- [SteamKit2/Tests/CryptoHelperFacts.cs](SteamKit2/Tests/CryptoHelperFacts.cs)
- [SteamKit2/Tests/DepotManifestFacts.cs](SteamKit2/Tests/DepotManifestFacts.cs)
- [SteamKit2/Tests/Files/depot_440_1118032470228587934.manifest](SteamKit2/Tests/Files/depot_440_1118032470228587934.manifest)
- [SteamKit2/Tests/Files/depot_440_1118032470228587934_decrypted.manifest](SteamKit2/Tests/Files/depot_440_1118032470228587934_decrypted.manifest)
- [SteamKit2/Tests/Files/depot_440_1118032470228587934_v4.manifest](SteamKit2/Tests/Files/depot_440_1118032470228587934_v4.manifest)
- [SteamKit2/Tests/GameIDFacts.cs](SteamKit2/Tests/GameIDFacts.cs)
- [SteamKit2/Tests/Helpers/ConnectedSteamClient.cs](SteamKit2/Tests/Helpers/ConnectedSteamClient.cs)
- [SteamKit2/Tests/NetworkListenerFacts.cs](SteamKit2/Tests/NetworkListenerFacts.cs)
- [SteamKit2/Tests/SteamClientFacts.cs](SteamKit2/Tests/SteamClientFacts.cs)
- [SteamKit2/Tests/SteamIDFacts.cs](SteamKit2/Tests/SteamIDFacts.cs)
- [SteamKit2/Tests/Tests.csproj](SteamKit2/Tests/Tests.csproj)

</details>



This glossary defines codebase-specific terms, jargon, and domain concepts used throughout SteamKit2. It serves as a technical reference for onboarding engineers to understand how Steam's network concepts map to the library's implementation.

## Core Domain Terms

### EMsg (Steam Message)
The fundamental unit of communication in the Steam network. Every packet sent to or from Steam has an `EMsg` header value indicating its purpose.
*   **Implementation**: Defined as a large enum in [SteamKit2/Base/Generated/SteamLanguage.cs:12-103000]().
*   **Routing**: The `SteamClient` uses these values to dispatch messages to the appropriate `ClientMsgHandler` [SteamKit2/Steam/SteamClient/SteamClient.cs:173-185]().

### CM (Connection Manager)
A backend server in Valve's infrastructure that clients connect to. CMs act as gateways to the rest of the Steam network.
*   **Implementation**: Handled by the `CMClient` class [SteamKit2/Steam/CMClient.cs:23-24]().
*   **Discovery**: Managed via `SmartCMServerList` [SteamKit2/Steam/CMClient.cs:38-38]().

### Callback
A data structure representing an event or a response from the Steam network. Unlike standard C# events, SteamKit2 callbacks are queued and processed by the user.
*   **Queue**: Backed by a `BufferBlock<CallbackMsg>` in the `SteamClient` [SteamKit2/Steam/SteamClient/SteamClient.cs:31-31]().
*   **Retrieval**: Dequeued using `GetCallback` or `WaitForCallbackAsync` [SteamKit2/changes.txt:92-92]().

### AsyncJob
A pattern used for request-response operations where a client sends a message and expects a specific response identified by a `JobID`.
*   **Management**: Handled by `AsyncJobManager` [SteamKit2/Steam/SteamClient/SteamClient.cs:33-33]().
*   **Lifecycle**: Jobs are cancelled or failed instantly if the client disconnects [SteamKit2/changes.txt:44-45]().

---

## Technical Mapping: Network to Code

The following diagram illustrates how network-level concepts (Natural Language Space) map to specific classes and entities within the SteamKit2 codebase (Code Entity Space).

**Concept to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Network Message"]
        B["Server Gateway"]
        C["User Event"]
        D["Request/Response Pair"]
    end

    subgraph "Code Entity Space"
        A1["EMsg (Enum)"]
        B1["CMClient (Class)"]
        C1["CallbackMsg (Class)"]
        D1["AsyncJob (Class)"]
    end

    A --> A1
    B --> B1
    C --> C1
    D --> D1

    A1 -.->|"Parsed by"| B1
    B1 -.->|"Produces"| C1
    B1 -.->|"Tracks via JobID"| D1
```
Sources: [SteamKit2/Base/Generated/SteamLanguage.cs:12-15](), [SteamKit2/Steam/CMClient.cs:23-35](), [SteamKit2/Steam/SteamClient/SteamClient.cs:31-33]().

---

## Protocol Concepts

### SteamLanguage (`.steamd`)
A domain-specific language used by SteamKit2 to define Steam's binary structures and enums. These files are parsed to generate C# code.
*   **Definitions**: Found in the `Resources/SteamLanguage/` directory (e.g., `emsg.steamd`, `enums.steamd`).
*   **Generator**: `SteamLanguageParser` project [Resources/SteamLanguageParser/SteamLanguageParser.csproj:1-10]().

### ProtobufWrapped
A specific `EMsg` type (value 2) indicating that the message body is a serialized Protocol Buffer rather than a legacy Steam binary structure.
*   **Definition**: [SteamKit2/Base/Generated/SteamLanguage.cs:16-16]().
*   **Usage**: Most modern Steam features (Unified Messages, modern LogOn) use this format.

### Unified Messages
A newer RPC-style interface provided by Steam using Protobufs. It allows calling "Service" methods (e.g., `Player.GetGameBadgeLevels`).
*   **Handler**: `SteamUnifiedMessages` [SteamKit2/Steam/SteamClient/SteamClient.cs:96-96]().
*   **Evolution**: In version 3.0.0, these became reflection-free for better performance [SteamKit2/changes.txt:105-112]().

---

## Data Flow Architecture

The following diagram shows the lifecycle of a message from the physical wire through the different connection types and into the application's callback queue.

**Message Processing Pipeline**
```mermaid
sequenceDiagram
    participant Net as "IConnection (TcpConnection/UdpConnection)"
    participant CM as "CMClient"
    participant SC as "SteamClient"
    participant Hand as "ClientMsgHandler (e.g. SteamUser)"
    participant Queue as "BufferBlock<CallbackMsg>"

    Net->>CM: Raw Bytes
    CM->>CM: Decrypt & Decompress (Multi)
    CM->>SC: Dispatch(IPacketMsg)
    SC->>Hand: HandleMsg(packet)
    Hand->>Queue: Post(Callback)
    Note over Queue: Application calls RunCallbacks()
```
Sources: [SteamKit2/Networking/Steam3/TcpConnection.cs:129-137](), [SteamKit2/Networking/Steam3/UdpConnection.cs:188-198](), [SteamKit2/Steam/CMClient.cs:151-155](), [SteamKit2/Steam/SteamClient/SteamClient.cs:83-101]().

---

## Glossary Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **CellID** | A numerical ID representing a geographic "cell" for Steam's routing and CDN selection. | [SteamKit2/Steam/CMClient.cs:93-96]() |
| **Depot** | A logical grouping of files for a specific application/game. | [SteamKit2/Types/DepotManifest.cs:1-10]() |
| **Manifest** | A signed list of files and chunks that make up a specific version of a Depot. | [SteamKit2/Types/Manifest.cs:1-5]() |
| **SessionID** | A volatile ID assigned by the CM upon successful LogOn. | [SteamKit2/Steam/CMClient.cs:99-103]() |
| **Universe** | The Steam environment (Public, Beta, Internal, Dev). | [Resources/SteamLanguage/enums.steamd:2-10]() |
| **SmartCMServerList** | A self-updating list of CM endpoints with quality tracking. | [SteamKit2/Steam/CMClient.cs:38-38]() |
| **VDF / KeyValue** | Valve's proprietary text/binary format for hierarchical data. | [SteamKit2/changes.txt:8-8]() |

Sources: [SteamKit2/Steam/CMClient.cs:38-103](), [Resources/SteamLanguage/enums.steamd:2-10](), [SteamKit2/changes.txt:8-92]().