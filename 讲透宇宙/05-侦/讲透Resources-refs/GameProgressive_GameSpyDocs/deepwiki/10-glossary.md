<!-- source: DeepWiki mcp.deepwiki.com · repo GameProgressive/GameSpyDocs · page 10 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [GameSpy Research/Research On GameSpy Protocol.pdf](GameSpy Research/Research On GameSpy Protocol.pdf)
- [GameSpy Research/Research On GameSpy Protocol.tex](GameSpy Research/Research On GameSpy Protocol.tex)
- [IRC protocol/RFC 2810 - Internet Relay Chat_ Architecture.pdf](IRC protocol/RFC 2810 - Internet Relay Chat_ Architecture.pdf)
- [IRC protocol/RFC 2811 - Internet Relay Chat_ Channel Management.pdf](IRC protocol/RFC 2811 - Internet Relay Chat_ Channel Management.pdf)
- [IRC protocol/RFC 2813 - Internet Relay Chat_ Server Protocol.pdf](IRC protocol/RFC 2813 - Internet Relay Chat_ Server Protocol.pdf)
- [Old/Arves Version/GameSpy protocol research and documentation.pdf](Old/Arves Version/GameSpy protocol research and documentation.pdf)
- [Old/Complete gamespy protocol.txt](Old/Complete gamespy protocol.txt)
- [Old/Gamespy SDK UML.vsd](Old/Gamespy SDK UML.vsd)
- [SOAP data/crysis2_soap_structure.txt](SOAP data/crysis2_soap_structure.txt)
- [SOAP data/saketest_soap_structure.txt](SOAP data/saketest_soap_structure.txt)

</details>



This page provides definitions for GameSpy-specific terminology, protocol abbreviations, and domain concepts identified during the reverse-engineering of the GameSpy multiplayer middleware. It serves as a technical reference for engineers and developers working on GameSpy protocol emulators or research.

## Core System Terms

### ATLAS (Competition SDK)
A high-level competition and statistics framework used in later GameSpy SDK versions (e.g., Crysis 2) to manage complex leaderboards, tournaments, and persistent player progression [GameSpy Research/Research On GameSpy Protocol.tex:43]().

### Backslash-Delimited String Pattern
The primary data serialization format used across most GameSpy TCP and UDP protocols (GPCM, GPSP, GSTATS, QR1). Data is represented as a series of key-value pairs wrapped in backslashes [GameSpy Research/Research On GameSpy Protocol.tex:189-196]().
*   **Format**: `\key\value\key2\value2\`
*   **Command Strings**: Commands often start with a leading backslash and end with a double backslash, e.g., `\login\\` [GameSpy Research/Research On GameSpy Protocol.tex:218-220]().

### CDKey SDK / Server
A service responsible for validating game-specific CD-Keys during the login phase and when joining a game server [GameSpy Research/Research On GameSpy Protocol.tex:58](). The game server verifies the client's key by communicating with the CDKey backend [GameSpy Research/Research On GameSpy Protocol.tex:172]().

### Enctype
A family of XOR-based encryption schemes used to obfuscate GameSpy traffic.
*   **Enctype 0**: Standard XOR encryption using the `GameSpy3D` or `Industries` engine strings.
*   **Enctype 1**: Used in GSTATS and Server Browser. It involves a handshake where the server sends a challenge and the client responds with a hashed value based on the `secretKey` [GameSpy Research/Research On GameSpy Protocol.tex:181]().
*   **Enctype 2**: A more complex variation used in later SDKs.

### GameName
A unique alphanumeric identifier assigned to every game title using GameSpy services (e.g., `gbrome` for Imperivm III, `crysis2` for Crysis 2) [GameSpy Research/Research On GameSpy Protocol.tex:67]().

### GPCM (Presence Connection Manager)
The TCP service (`gpcm.gamespy.com:29900`) responsible for maintaining a persistent connection for player presence, buddy list management, and instant messaging [GameSpy Research/Research On GameSpy Protocol.tex:51]().

### GPSP (Presence Search Player)
The TCP service (`gpsp.gamespy.com:29901`) used for account-related tasks such as searching for other players, creating new accounts, and checking nickname availability [GameSpy Research/Research On GameSpy Protocol.tex:52]().

### GSTATS (Game Statistics and Tracking)
A TCP-based service (`gamestats.gamespy.com:29920`) used by older GameSpy titles to report match results and store persistent player data (XP, level, etc.) [GameSpy Research/Research On GameSpy Protocol.tex:55]().

### NatNeg (NAT Negotiation)
A UDP-based protocol (`natneg1.gamespy.com:27901`) used to facilitate peer-to-peer connections between clients behind NAT devices using UDP hole-punching [GameSpy Research/Research On GameSpy Protocol.tex:57]().

### QR2 (Query & Reporting 2)
The heartbeat protocol used by game servers to register themselves with the GameSpy Master Server. It uses UDP (port 27900) and a challenge-response mechanism to prevent spoofing [GameSpy Research/Research On GameSpy Protocol.tex:53]().

### Sake
A SOAP-based web service that replaced GSTATS for persistent data storage in modern GameSpy integrations. It allows games to define custom database tables and perform CRUD operations via HTTP POST [SOAP data/saketest_soap_structure.txt:1-48]().

### SB (Server Browser)
The TCP service (`ms<index>.gamespy.com:28910`) used by clients to request lists of active game servers, filtered by specific criteria [GameSpy Research/Research On GameSpy Protocol.tex:54]().

---

## Technical Entities and Data Flow

The following diagrams map natural language concepts to the specific code-level identifiers and server entities used in the GameSpy ecosystem.

### Client Authentication Flow
This diagram illustrates how a `Client` interacts with `GPCM`, `GPSP`, and `CDKey` using specific command identifiers.

```mermaid
sequenceDiagram
    participant C as "Client"
    participant GPCM as "gpcm.gamespy.com (29900)"
    participant GPSP as "gpsp.gamespy.com (29901)"
    participant CDK as "cdkey.gamespy.com"

    Note over C, GPCM: Presence Login
    GPCM->>C: "\lc\1\challenge\..."
    C->>GPCM: "\login\...\response\..."
    GPCM->>C: "\lc\2\sesskey\...\proof\..."

    Note over C, GPSP: Profile Management
    C->>GPSP: "\newuser\...\nick\...\passwordenc\..."
    GPSP->>C: "\nuc\\..."

    Note over C, CDK: Key Verification
    C->>CDK: Verification Request
    CDK->>C: Key Valid/Invalid
```
**Sources:** [GameSpy Research/Research On GameSpy Protocol.tex:110-157](), [Old/Complete gamespy protocol.txt:37-120]()

### Server Discovery and Reporting
This diagram maps the `QR2` heartbeat process and the `SB` (Server Browser) list retrieval to their respective network entities.

```mermaid
graph TD
    GS["Game Server Instance"]
    QR["gamename.master.gamespy.com (QR2)"]
    SB["ms.gamespy.com (Server Browser)"]
    CL["Client Application"]

    GS -- "UDP Heartbeat (Type 0x00)" --> QR
    QR -- "compute_challenge_response" --> GS
    GS -- "Server Info Keys" --> QR
    
    CL -- "SERVER_LIST_REQUEST" --> SB
    SB -- "Internal Query" --> QR
    SB -- "Encrypted Server List" --> CL
```
**Sources:** [GameSpy Research/Research On GameSpy Protocol.tex:65-108](), [Old/Complete gamespy protocol.txt:207-220]()

---

## Glossary Table

| Term | Definition | Code/Protocol Context |
| :--- | :--- | :--- |
| `sesskey` | Session Key | A unique integer returned by GPCM after a successful `\login\` to identify the session [Old/Complete gamespy protocol.txt:106](). |
| `lt` | Login Ticket | A token used for cross-service authentication, notably in Sake SOAP requests [SOAP data/saketest_soap_structure.txt:40-42](). |
| `partnerid` | Partner ID | Identifies third-party providers (e.g., Nintendo WiFi is ID 11) [Old/Complete gamespy protocol.txt:60-62](). |
| `passwordenc` | Encoded Password | A password obfuscated using a GameSpy-specific XOR seed and Base64 encoding [Old/Complete gamespy protocol.txt:93](). |
| `challenge` | Server Challenge | A random string (usually 10 chars) sent by the server to initiate the MD5-based handshake [Old/Complete gamespy protocol.txt:44](). |
| `proof` | Server Proof | An MD5 hash sent by the server to the client to prove the server knows the user's password [Old/Complete gamespy protocol.txt:111-120](). |
| `uniquenick` | Unique Nickname | A globally unique identifier for a profile, distinct from the display name [Old/Complete gamespy protocol.txt:16-18](). |
| `cookie` | NatNeg Cookie | A 4-byte integer used to match two peers attempting to negotiate a connection [Old/Complete gamespy protocol.txt:181](). |

**Sources:** [Old/Complete gamespy protocol.txt:1-220](), [SOAP data/saketest_soap_structure.txt:1-168](), [GameSpy Research/Research On GameSpy Protocol.tex:176-220]()