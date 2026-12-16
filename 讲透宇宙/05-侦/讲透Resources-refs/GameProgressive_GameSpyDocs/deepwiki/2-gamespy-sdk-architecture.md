<!-- source: DeepWiki mcp.deepwiki.com · repo GameProgressive/GameSpyDocs · page 2 GameSpy SDK Architecture · fetched 2026-11-16 -->

# GameSpy SDK Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GameSpy Research/Research On GameSpy Protocol.tex](GameSpy Research/Research On GameSpy Protocol.tex)
- [Old/Complete gamespy protocol.txt](Old/Complete gamespy protocol.txt)
- [Old/GameSpy Server Structure.vsd](Old/GameSpy Server Structure.vsd)
- [Old/GameSpy_SDK_UML.drawio](Old/GameSpy_SDK_UML.drawio)
- [Old/Gamespy SDK UML.vsd](Old/Gamespy SDK UML.vsd)
- [Old/Gamespy working flow-process diagram.vsd](Old/Gamespy working flow-process diagram.vsd)
- [Old/Structing the servers.txt](Old/Structing the servers.txt)

</details>



The GameSpy SDK is a modular suite of middleware components designed to provide cross-platform multiplayer services. Its architecture follows a client-server model where individual SDK modules communicate with specialized back-end services. This modularity allows developers to integrate only the necessary services, such as matchmaking, persistent stats, or NAT traversal, into their game titles [GameSpy Research/Research On GameSpy Protocol.tex:25-28]().

## SDK Modular Structure

The GameSpy SDK consists of 16 core modules that handle different aspects of the multiplayer experience [GameSpy Research/Research On GameSpy Protocol.tex:27-46](). These modules are often categorized by their function: discovery, identity, communication, and data persistence.

### Core Modules
*   **Presence & Messaging**: Manages user accounts, login status, and buddy lists.
*   **Server Browser & QR2**: Handles the discovery of game servers and reporting of server status.
*   **NAT Negotiation**: Facilitates peer-to-peer connections behind firewalls.
*   **Stats & Persistent Storage (SAKE/ATLAS)**: Tracks player rankings and stores arbitrary game data.
*   **Chat (PeerChat)**: Provides IRC-based lobby and in-game communication.
*   **CDKey**: Verifies game authenticity during login and server joins.

Sources: [GameSpy Research/Research On GameSpy Protocol.tex:27-46](), [Old/Complete gamespy protocol.txt:8-12](), [Old/Structing the servers.txt:1-20]()

## Back-end Infrastructure

Each SDK module communicates with a corresponding back-end service. These services are typically hosted on subdomains of `gamespy.com` [Old/Complete gamespy protocol.txt:10-12]().

### Back-end Service Mapping
| Service Category | Back-end Server | Common Endpoint |
| :--- | :--- | :--- |
| **Identity** | GPCM (Presence) | `gpcm.gamespy.com:29900` |
| **Search** | GPSP (Search) | `gpsp.gamespy.com:29901` |
| **Discovery** | QR2 (Query & Reporting) | `gamename.master.gamespy.com:27900` |
| **Discovery** | SB (Server Browser) | `ms<index>.gamespy.com:28910` |
| **Data** | GSTATS (Stats) | `gamestats.gamespy.com:29920` |
| **Storage** | SAKE (Storage) | `sake.gamespy.com` (SOAP) |
| **Network** | NatNeg (NAT) | `natneg1.gamespy.com:27901` |

Sources: [GameSpy Research/Research On GameSpy Protocol.tex:48-61](), [Old/Complete gamespy protocol.txt:10-12](), [Old/Complete gamespy protocol.txt:123-127]()

## Client Access Sequence

The interaction between the Client, the Game Server, and the GameSpy back-end follows a standard lifecycle for matchmaking and session initialization [GameSpy Research/Research On GameSpy Protocol.tex:63-64]().

### System Interaction Diagram
This diagram illustrates how the `Client` and `GameServer` interact with back-end entities like `GPCM`, `QR`, and `CDKey`.

```mermaid
graph TD
    subgraph "Back-end Space"
        [GPCM]
        [GPSP]
        [QR_Server]
        [SB_Server]
        [CDKey_Server]
    end

    subgraph "Client Space"
        [Client_SDK]
    end

    subgraph "Host Space"
        [Game_Server_Instance]
    end

    [Client_SDK] -- "1. Available Check" --> [QR_Server]
    [Client_SDK] -- "2. Login Handshake" --> [GPCM]
    [Client_SDK] -- "3. Verify Key" --> [CDKey_Server]
    [Game_Server_Instance] -- "6. Heartbeat" --> [QR_Server]
    [Client_SDK] -- "7. List Request" --> [SB_Server]
    [SB_Server] -- "Query" --> [QR_Server]
    [Client_SDK] -- "8. Join" --> [Game_Server_Instance]
    [Game_Server_Instance] -- "9. Auth Peer" --> [CDKey_Server]
```
Sources: [GameSpy Research/Research On GameSpy Protocol.tex:65-108](), [GameSpy Research/Research On GameSpy Protocol.tex:163-173]()

## Technical Specifications

The SDK modules utilize several shared conventions for data serialization and security.

### Common Protocol Conventions
Most legacy GameSpy protocols use a "String Pattern" based on backslash-delimited key-value pairs (e.g., `\key\value\`) [GameSpy Research/Research On GameSpy Protocol.tex:179-182](). Encryption is handled via the `Enctype` family of XOR-based ciphers [Old/Complete gamespy protocol.txt:93-98]().

For details, see [Common Protocol Conventions](#2.1).

### Architectural Diagrams
The repository contains several legacy UML and flow diagrams (VSD and Draw.io formats) that detail the internal module dependencies and the state machines for NAT negotiation and server browsing [Old/GameSpy_SDK_UML.drawio:1-5]().

For details, see [SDK UML and Architectural Diagrams](#2.2).

### SDK Component to Code Entity Mapping
The following diagram maps high-level SDK components to the specific data structures and constants found in the protocol research.

```mermaid
classDiagram
    class NatNeg_Module {
        +NatNegPacket packet
        +InitPacket Init
        +ConnectPacket Connect
        +ReportPacket Report
        +int cookie
    }
    class Presence_Module {
        +String uniquenick
        +String passwordenc
        +int partnerid
        +int productid
    }
    class QR2_Module {
        +int instance_key
        +String gamename
        +compute_challenge_response()
    }

    NatNeg_Module --|> "UDP 27901"
    Presence_Module --|> "TCP 29900"
    QR2_Module --|> "UDP 27900"
```
Sources: [Old/Complete gamespy protocol.txt:145-190](), [Old/Complete gamespy protocol.txt:49-73](), [Old/Complete gamespy protocol.txt:123-127]()

---

