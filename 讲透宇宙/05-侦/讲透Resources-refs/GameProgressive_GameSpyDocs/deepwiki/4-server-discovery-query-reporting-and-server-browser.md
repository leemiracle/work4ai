<!-- source: DeepWiki mcp.deepwiki.com · repo GameProgressive/GameSpyDocs · page 4 Server Discovery: Query & Reporting and Server Browser · fetched 2026-11-16 -->

# Server Discovery: Query & Reporting and Server Browser

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GameSpy Research/Research On GameSpy Protocol.tex](GameSpy Research/Research On GameSpy Protocol.tex)
- [Old/Complete gamespy protocol.txt](Old/Complete gamespy protocol.txt)

</details>



Server discovery in the GameSpy SDK is a two-part ecosystem that allows game servers to advertise their presence and clients to locate and filter them. The **Query & Reporting 2 (QR2)** protocol handles the "upstream" flow (server to master), while the **Server Browser (SB)** protocol handles the "downstream" flow (master to client).

## System Overview

The discovery process follows a specific lifecycle where the Game Server and the Master Server maintain a persistent relationship via UDP heartbeats, which the Master Server then indexes for Client retrieval via TCP.

### Discovery Lifecycle
1.  **Heartbeat (QR2):** The Game Server sends a "heartbeat" to the Master Server (e.g., `gamename.master.gamespy.com:27900`) to register its existence [GameSpy Research/Research On GameSpy Protocol.tex:169-169]().
2.  **Validation (QR2):** The Master Server performs a challenge-response to verify the server's authenticity and may perform an "Available Check" to ensure the server is reachable [GameSpy Research/Research On GameSpy Protocol.tex:164-164]().
3.  **Indexing:** The Master Server updates its internal database with the server's metadata (hostname, map, players, etc.).
4.  **Query (SB):** A Client connects to the Server Browser (e.g., `ms1.gamespy.com:28910`) and requests a list of servers matching specific criteria [GameSpy Research/Research On GameSpy Protocol.tex:170-170]().
5.  **Direct Connection:** The Client uses the information provided by the SB (IP and Port) to connect directly to the Game Server [GameSpy Research/Research On GameSpy Protocol.tex:171-171]().

### Component Interaction Diagram
The following diagram illustrates how the QR2 and SB modules interact with the GameSpy backend.

**Discovery Flow: QR2 and SB**
```mermaid
sequenceDiagram
    participant GS as Game Server (QR2 SDK)
    participant MS as Master Server (QR2/SB Backend)
    participant CL as Client (SB SDK)

    Note over GS, MS: Query & Reporting 2 (UDP)
    GS->>MS: Heartbeat (Type 0) [0x00]
    MS->>GS: Challenge Request [0x01]
    GS->>MS: Challenge Response [0x01]
    Note right of MS: Server Registered

    Note over CL, MS: Server Browser (TCP)
    CL->>MS: SERVER_LIST_REQUEST
    MS->>CL: Encrypted Server List (Enctype 2)
    Note left of CL: List Parsed

    Note over CL, GS: Game Session
    CL->>GS: Direct Join / NAT Neg
```
Sources: [GameSpy Research/Research On GameSpy Protocol.tex:65-108](), [GameSpy Research/Research On GameSpy Protocol.tex:110-157]()

---

## Query & Reporting 2 (QR2)

The **QR2** module is responsible for announcing a game server's status to the GameSpy Master Server. It uses a UDP-based protocol to minimize overhead. Unlike its predecessor (QR1), QR2 uses a binary format for heartbeats but maintains the "String Pattern" (key-value pairs) for metadata.

*   **Heartbeat Mechanism:** Servers send periodic UDP packets to `gamename.master.gamespy.com` on port `27900` [Old/Complete gamespy protocol.txt:208-208]().
*   **Challenge-Response:** To prevent spoofing, the Master Server issues a challenge that the game server must sign using its `secretKey`.
*   **Key Types:** Data is reported using standardized keys (e.g., `hostname`, `numplayers`) or custom keys defined by the developer.

For full technical details on packet structures and the authentication handshake, see **[Query & Reporting 2 (QR2)](#4.1)**.

---

## Server Browser (SB)

The **Server Browser** module allows clients to browse the global list of active servers. It communicates with the Master Server via TCP on port `28910` [Old/Complete gamespy protocol.txt:209-209]().

*   **Filtering:** The protocol supports server-side filtering (e.g., "only show servers with players") to reduce bandwidth.
*   **Encryption:** Responses are typically encrypted using **Enctype 2**, requiring the client to know the `gamename` and `secretKey` to decrypt the list.
*   **Data Formats:** The browser retrieves a "Key List" followed by "Server Data," where each server's attributes are mapped to the indices provided in the key list.

For full technical details on the TCP request structure and decryption methods, see **[Server Browser (SB)](#4.2)**.

---

## Code Entity Mapping

The following diagram bridges the high-level protocol names to the internal SDK structures and identifiers found in the research documentation.

**Entity Mapping: QR2 and SB**
```mermaid
graph TD
    subgraph "QR2 (UDP 27900)"
        QR2_PKT["Heartbeat Packet"]
        QR2_CHAL["compute_challenge_response"]
        QR2_KEYS["Key Types (0-253)"]
    end

    subgraph "SB (TCP 28910)"
        SB_REQ["SERVER_LIST_REQUEST"]
        SB_ENC["Enctype 2 (GOA)"]
        SB_HDR["Fixed Header (6 bytes)"]
    end

    subgraph "Shared Identifiers"
        GN["gamename"]
        SK["secretKey"]
    end

    QR2_CHAL --> SK
    SB_ENC --> SK
    QR2_PKT --> GN
    SB_REQ --> GN
```
Sources: [GameSpy Research/Research On GameSpy Protocol.tex:181-182](), [Old/Complete gamespy protocol.txt:208-210]()

## Comparison of QR2 and SB

| Feature | Query & Reporting 2 (QR2) | Server Browser (SB) |
| :--- | :--- | :--- |
| **Role** | Server Registration & Status | Server Discovery & Filtering |
| **Protocol** | UDP [Old/Complete gamespy protocol.txt:208]() | TCP [Old/Complete gamespy protocol.txt:209]() |
| **Port** | 27900 | 28910 |
| **Primary Actor** | Game Server | Game Client |
| **Encryption** | Challenge-Response (MD5/SecretKey) | XOR Stream (Enctype 2/GOA) |
| **Data Format** | Binary + String Pattern | Fixed Header + Key-Indexed Values |

Sources: [GameSpy Research/Research On GameSpy Protocol.tex:40-41](), [Old/Complete gamespy protocol.txt:208-210]()

---

