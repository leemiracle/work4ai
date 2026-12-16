<!-- source: DeepWiki mcp.deepwiki.com · repo GameProgressive/GameSpyDocs · page 3 Presence and Authentication Protocols · fetched 2026-11-16 -->

# Presence and Authentication Protocols

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GameSpy Research/Research On GameSpy Protocol.tex](GameSpy Research/Research On GameSpy Protocol.tex)
- [Old/Complete gamespy protocol.txt](Old/Complete gamespy protocol.txt)

</details>



The GameSpy Presence system is a multi-service architecture designed to manage user identities, player profiles, and real-time social features such as buddy lists and instant messaging. It primarily consists of two TCP-based protocols: **GPCM** (Presence Connection Manager) for active session management and **GPSP** (Presence Search Player) for account discovery and creation.

### Account Model Hierarchy

GameSpy employs a hierarchical identity model that separates the physical user account from the in-game persona. This allows a single set of credentials to manage multiple game-specific identities.

*   **User**: The top-level entity defined by an Email and Password. A User can own multiple profiles [Old/Complete gamespy protocol.txt:15-15]().
*   **Profile**: A specific persona containing metadata such as `nick` (display name), `firstname`, `lastname`, and `birthdate` [Old/Complete gamespy protocol.txt:16-18]().
*   **Namespace**: A scoping mechanism (e.g., `namespaceid`) used to isolate profiles, often used for platform-specific segregations like Nintendo Wi-Fi Connection [Old/Complete gamespy protocol.txt:60-62, 70-70]().
*   **UniqueNick**: A globally unique identifier for a profile within a namespace, often used as a login credential in modern GameSpy integrations [Old/Complete gamespy protocol.txt:51-51, 109-109]().

**Sources:** [Old/Complete gamespy protocol.txt:15-18, 51-51, 60-70, 109-109]()

### Authentication Lifecycle

The authentication process follows a challenge-response pattern to ensure password security. The client interacts with GPCM to establish a persistent session and GPSP to perform account-level operations.

#### Presence System Overview
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Account"]
        Session["Active Session"]
        Search["Account Search"]
    end

    subgraph "Code Entity Space"
        GPCM["GPCM (Port 29900)"]
        GPSP["GPSP (Port 29901)"]
        LoginCmd["\login\"]
        NewUserCmd["\newuser\"]
        SessKey["sesskey"]
    end

    User -->|Authenticates via| GPCM
    GPCM --> LoginCmd
    LoginCmd -->|Returns| SessKey
    User -->|Manages via| GPSP
    GPSP --> NewUserCmd
    Search --> GPSP
```
**Sources:** [GameSpy Research/Research On GameSpy Protocol.tex:51-52, 65-69](), [Old/Complete gamespy protocol.txt:11-12, 47-47, 89-89, 106-106]()

### Component Overview

#### [GPCM – Presence Connection Manager](#3.1)
GPCM is the primary stateful service. Once a client connects, the server issues a `\lc\1` challenge [Old/Complete gamespy protocol.txt:40-44](). The client responds with a `\login\` command containing a cryptographic hash (`response`) derived from the user's password and the server's challenge [Old/Complete gamespy protocol.txt:78-86](). Upon success, the server returns a `sesskey` and a `login ticket (lt)` [Old/Complete gamespy protocol.txt:106-110]().

For details, see [GPCM – Presence Connection Manager](#3.1).

#### [GPSP – Presence Search Player](#3.2)
GPSP handles stateless account operations. This includes `\newuser\` for registration, where passwords and CD-Keys are obfuscated using the `passwordenc` and `cdkeyenc` XOR-based encoding [Old/Complete gamespy protocol.txt:89-98](). It also facilitates player searches (`\search\`) and unique nick availability checks (`\check\`).

For details, see [GPSP – Presence Search Player](#3.2).

#### [Buddy Messaging (BM) and Friend System](#3.3)
The Buddy system is an extension of the GPCM protocol. It manages the `\addbuddy\` and `\delbuddy\` workflows and propagates real-time status updates (e.g., "Away", "Playing Crysis 2"). It also handles the routing of Buddy Messages (`BM`), which can include plain text or structured data for NAT traversal and game invites.

For details, see [Buddy Messaging (BM) and Friend System](#3.3).

### Connection Flow
The following diagram illustrates the sequence from initial connection to established presence.

```mermaid
sequenceDiagram
    participant C as Client
    participant GPCM as GPCM (29900)
    participant GPSP as GPSP (29901)

    Note over C, GPCM: Authentication Phase
    GPCM->>C: \lc\1\challenge\[server_challenge]
    C->>GPCM: \login\user\[email]\response\[hash]
    GPCM->>C: \lc\2\sesskey\[id]\proof\[hash]

    Note over C, GPSP: Account Management (Optional)
    C->>GPSP: \search\nick\[target]\id\1
    GPSP->>C: \search\\results...
```
**Sources:** [GameSpy Research/Research On GameSpy Protocol.tex:110-157](), [Old/Complete gamespy protocol.txt:40-63, 103-112]()

| Service | Port | Protocol | Primary Function |
| :--- | :--- | :--- | :--- |
| **GPCM** | 29900 | TCP | Session login, buddy lists, status updates |
| **GPSP** | 29901 | TCP | Account creation, profile search, nick validation |

**Sources:** [Old/Complete gamespy protocol.txt:10-12]()

---

