# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GameSpy Research/Research On GameSpy Protocol.pdf](GameSpy Research/Research On GameSpy Protocol.pdf)
- [GameSpy Research/Research On GameSpy Protocol.tex](GameSpy Research/Research On GameSpy Protocol.tex)
- [README.md](README.md)

</details>



The **GameSpyDocs** repository is a technical collective dedicated to the reverse-engineering, documentation, and preservation of the GameSpy multiplayer middleware suite. GameSpy was a dominant multiplayer service for over a decade, providing features such as server browsing, persistent statistics, and NAT traversal for thousands of titles before its shutdown. 

The primary goal of this repository is to provide a comprehensive protocol specification to facilitate the creation of open-source server emulators (such as the **RetroSpy** project) and to preserve the historical technical architecture of early-to-mid 2000s online gaming.

### Repository Purpose and Scope
The documentation covers the entire GameSpy ecosystem, including the client-side SDK modules, the wire-level protocols, and the back-end server behaviors. It bridges the gap between official (often lost or incomplete) documentation and the actual implementation observed in retail game binaries.

*   **Reverse Engineering:** Detailed analysis of packet structures, encryption methods (Enctype), and challenge-response handshakes.
*   **Preservation:** Archiving legacy documentation, UML diagrams, and protocol captures (SOAP, IRC, UDP/TCP).
*   **Emulation Support:** Providing the necessary logic for developers to reimplement services like GPCM (Presence), QR2 (Query & Reporting), and Sake (Persistent Storage).

---

### System Architecture
The GameSpy suite is modular, consisting of 16 distinct SDK components that communicate with a variety of specialized back-end servers. The following diagram illustrates the high-level interaction between a game client and the GameSpy infrastructure.

**GameSpy Client-Server Access Sequence**
```mermaid
graph TD
    subgraph "Client Space"
        [Client]
    end

    subgraph "GameSpy Backend"
        [GPCM_Server]
        [GPSP_Server]
        [QR_Server]
        [SB_Server]
        [GSTATS_Server]
        [CDKey_Server]
        [Chat_Server]
    end

    [Client] -- "1. Status Check" --> [QR_Server]
    [Client] -- "2. Login/Auth" --> [GPCM_Server]
    [Client] -- "2. Account Search" --> [GPSP_Server]
    [Client] -- "3. Verify Key" --> [CDKey_Server]
    [Client] -- "4. Join Lobby" --> [Chat_Server]
    [Client] -- "5. Get Stats" --> [GSTATS_Server]
    [Client] -- "7. Find Servers" --> [SB_Server]
    [SB_Server] -- "Query Data" --> [QR_Server]
```
**Sources:**
- [GameSpy Research/Research On GameSpy Protocol.tex:27-46]() (SDK Modules)
- [GameSpy Research/Research On GameSpy Protocol.tex:48-61]() (Back-end Servers)
- [GameSpy Research/Research On GameSpy Protocol.tex:65-108]() (Access Sequence Diagram)
- [GameSpy Research/Research On GameSpy Protocol.tex:163-173]() (Access Sequence Explanation)

---

### Core Components

The repository organizes the GameSpy ecosystem into several critical functional areas:

| Area | Description |
| :--- | :--- |
| **Presence & Auth** | Manages user accounts, profiles, and "buddy" (friend) lists via the `GPCM` and `GPSP` protocols. |
| **Server Discovery** | Handles game server registration via `QR2` (Query & Reporting) and client-side retrieval via `SB` (Server Browser). |
| **NAT Traversal** | Facilitates peer-to-peer connections behind routers using the `NatNeg` (NAT Negotiation) protocol. |
| **Data Persistence** | Manages match results and player progression through `GSTATS` and the modern `Sake` SOAP service. |
| **Communication** | Provides lobby and chat functionality using a customized `IRC` implementation (PeerChat). |

**Sources:**
- [GameSpy Research/Research On GameSpy Protocol.tex:27-46]()
- [GameSpy Research/Research On GameSpy Protocol.tex:179-182]()

---

### Protocol Conventions
Most GameSpy services share a common data format known as the **String Pattern**, which uses backslash-delimited key-value pairs.

**String Pattern Structure**
```mermaid
classDiagram
    class StringPattern {
        +String key
        +String value
        +format "\key\value\"
    }
    class ValueString {
        +Example "\pid\13\"
        +Example "\userid\0\"
    }
    class CommandString {
        +Example "\login\\"
        +Example "\getprofile\\"
    }
    StringPattern <|-- ValueString
    StringPattern <|-- CommandString
```
**Sources:**
- [GameSpy Research/Research On GameSpy Protocol.tex:179-196]()
- [GameSpy Research/Research On GameSpy Protocol.tex:198-213]() (Value String)
- [GameSpy Research/Research On GameSpy Protocol.tex:216-219]() (Command String)

---

### Child Sections

For detailed technical specifications, please refer to the following sub-sections:

#### [1.1 Repository Structure and Document Versions](#)
Explains the organization of the repository, including the `GameSpy Research/` directory for active documentation, the `Old/` directory for legacy versions, and the `Official Docs/` folder containing preserved original manuals.
For details, see [Repository Structure and Document Versions](#1.1).

#### [1.2 Document Authoring and LaTeX Template](#)
A guide for contributors on how to use the custom `retrospy.cls` LaTeX class. This includes documentation on specific environments for requests/responses (`ClientRequest`, `ServerResponse`) and the UML tools used to generate the research PDF.
For details, see [Document Authoring and LaTeX Template](#1.2).

**Sources:**
- [GameSpy Research/Research On GameSpy Protocol.tex:1-15]()
- [README.md:1-9]()

---

# Page: Repository Structure and Document Versions

# Repository Structure and Document Versions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Official Docs/GameSpy SDK.pdf](Official Docs/GameSpy SDK.pdf)
- [Old/Arves Version/GameSpy protocol research and documentation.pdf](Old/Arves Version/GameSpy protocol research and documentation.pdf)
- [Old/Arves Version/GameSpy protocol research and documentation.tex](Old/Arves Version/GameSpy protocol research and documentation.tex)
- [Old/Latex Version/Research On GameSpy Protocol.pdf](Old/Latex Version/Research On GameSpy Protocol.pdf)
- [Old/Latex Version/Research On GameSpy Protocol.tex](Old/Latex Version/Research On GameSpy Protocol.tex)
- [README.md](README.md)

</details>



This page details the organizational layout of the GameSpyDocs repository, tracking the evolution of research materials from legacy LaTeX and PDF formats to the current canonical documentation. It further describes the supporting data captures and official references used to reconstruct the GameSpy multiplayer middleware protocols.

## Repository Layout Overview

The repository is structured to separate active research from historical artifacts and raw data captures.

| Directory / File | Description |
| :--- | :--- |
| `GameSpy Research/` | The current, canonical location for protocol research and technical specifications. |
| `Old/` | Contains legacy versions of the documentation, including the original Arves and LaTeX source files. |
| `SOAP data/` | Raw XML/SOAP captures of persistent storage interactions (primarily Sake service). |
| `IRC protocol/` | Reference RFCs (2810, 2811, 2813) defining the foundation of the GameSpy Chat and Peer modules. |
| `Official Docs/` | Preserved official SDK manuals and dedicated server guides provided by GameSpy Industries. |
| `README.md` | High-level summary of the repository's intent and primary file list [README.md:1-9](). |

### Logical Data Flow: Research Evolution

The following diagram illustrates how raw protocol data and official documentation are synthesized into the canonical research documents.

**Document Synthesis Workflow**
```mermaid
graph TD
    subgraph "Raw Data Space"
        A["SOAP data/"]
        B["IRC protocol/ (RFCs)"]
    end

    subgraph "Official Space"
        C["Official Docs/ (GameSpy SDK.pdf)"]
    end

    subgraph "Legacy Space"
        D["Old/Arves Version/"]
        E["Old/Latex Version/"]
    end

    subgraph "Canonical Space"
        F["GameSpy Research/ (Current)"]
    end

    A -->|Refines Sake Specs| F
    B -->|Defines Chat/Peer| F
    C -->|Validates SDK Modules| F
    D -->|Migrated to| E
    E -->|Transformed to| F
```
**Sources:** [README.md:1-9](), [Old/Arves Version/GameSpy protocol research and documentation.tex:1-39](), [Old/Latex Version/Research On GameSpy Protocol.tex:1-33]().

---

## Canonical Research and Evolution

The documentation has transitioned through several major iterations to improve technical depth and readability.

### 1. The Arves/LaTeX Era (Legacy)
Initially, research was captured in LaTeX documents authored by Arves100 and Xiaojiuwo [Old/Arves Version/GameSpy protocol research and documentation.tex:9](). These versions established the core understanding of the 16 GameSpy SDK components [Old/Arves Version/GameSpy protocol research and documentation.tex:21-39]().

*   **Key Identification:** Established the distinct roles of `User` (Email/Password), `Profile` (Game-specific data), and `UniqueNick` (Namespace-scoped identifiers) [Old/Arves Version/GameSpy protocol research and documentation.tex:59-70]().
*   **Authentication Logic:** Documented the transition from plaintext passwords to the MD5-based "proof" and "response" handshake [Old/Arves Version/GameSpy protocol research and documentation.tex:99-106]().

### 2. Protocol Specification Refinement
The documentation evolved to define the "String Pattern" used across all GameSpy TCP/UDP services, specifically the backslash-delimited key-value pairs [Old/Latex Version/Research On GameSpy Protocol.tex:36-51]().

**String Pattern Representation**
| Pattern | Role | Example |
| :--- | :--- | :--- |
| `\key\value\` | Value Mapping | `\gamename\gbrome\` |
| `\command\\` | Command Initiation | `\login\\` |
| `\final\` | Packet Termination | `\id\1\final\` |

**Sources:** [Old/Latex Version/Research On GameSpy Protocol.tex:36-71]().

---

## Supporting Data and Official Reference

### SOAP Data and Sake
The `SOAP data/` directory contains captures of the Sake Persistent Storage service. This service utilizes SOAP 1.1 over HTTP POST to manage game-defined record sets [Old/Arves Version/GameSpy protocol research and documentation.tex:35](). These captures are critical for understanding how modern GameSpy-integrated titles (like Crysis 2) transitioned away from the legacy GSTATS protocol.

### Official SDK Documentation
The `Official Docs/` folder contains the `GameSpy SDK.pdf` [Official Docs/GameSpy SDK.pdf:1-14](). While the research documents focus on wire-protocol reverse engineering, the official docs provide the "Code Entity Space" context, defining the C-style API calls that generate these network behaviors.

**API to Protocol Mapping**
```mermaid
sequenceDiagram
    participant App as "Game Application"
    participant SDK as "GameSpy SDK (C Code)"
    participant Net as "Network (GPCM/QR2)"

    Note over SDK: Presence & Messaging Module
    App->>SDK: gpCheckUser() / gpLogin()
    SDK->>Net: \login\challenge\... [GPCM:29900]
    Net-->>SDK: \lc\1\response\...
    SDK-->>App: GP_LOGIN_TICKET
```
**Sources:** [Official Docs/GameSpy SDK.pdf:1-14](), [Old/Latex Version/Research On GameSpy Protocol.tex:160-167]().

---

## Versioning and File Integrity
The repository maintains historical PDFs generated from the LaTeX source to ensure visual consistency of diagrams (such as TikZ-based flowcharts) that were used during the early reverse-engineering phases [Old/Latex Version/Research On GameSpy Protocol.pdf:1-30]().

*   **GPCM Handshake:** The login phase was first modeled as a three-step exchange: Server Challenge -> Client Response -> Accept/Reject [Old/Latex Version/Research On GameSpy Protocol.tex:79-92]().
*   **Command Tables:** Comprehensive lists of commands like `\inviteto\\`, `\addbuddy\\`, and `\status\\` were codified during the transition to the LaTeX format [Old/Latex Version/Research On GameSpy Protocol.tex:112-143]().

**Sources:** [Old/Latex Version/Research On GameSpy Protocol.tex:79-143](), [Old/Arves Version/GameSpy protocol research and documentation.pdf:1-32]().

---

# Page: Document Authoring and LaTeX Template

# Document Authoring and LaTeX Template

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GameSpy Research/Definition/retrospy.cls](GameSpy Research/Definition/retrospy.cls)
- [GameSpy Research/Pictures/GameSpylogoindustries.pdf](GameSpy Research/Pictures/GameSpylogoindustries.pdf)
- [GameSpy Research/Pictures/RetroSpyLogoWithText.png](GameSpy Research/Pictures/RetroSpyLogoWithText.png)
- [Old/Arves Version/Definition/retrospy.cls](Old/Arves Version/Definition/retrospy.cls)
- [Old/Latex Version/Definition/retrospy.cls](Old/Latex Version/Definition/retrospy.cls)

</details>



This page details the technical implementation of the `retrospy.cls` LaTeX class, which serves as the foundational template for the GameSpy research documentation. The template standardizes the visual branding, protocol flow visualizations, and data structure tables used across the project to ensure consistency in reverse-engineering reports.

## Core Class Definition and Dependencies

The template is defined as a custom LaTeX class named `retrospy` [GameSpy Research/Definition/retrospy.cls:2](). It inherits from the standard `report` class with `oneside`, `titlepage`, and `a4paper` configurations [GameSpy Research/Definition/retrospy.cls:3]().

### Essential Packages
The class imports several key packages to handle the complex requirements of protocol documentation:
*   **Diagramming:** `tikz` with `positioning`, `fit`, and `calc` libraries for general flowcharts [GameSpy Research/Definition/retrospy.cls:21,27]().
*   **UML:** `pgf-umlsd` and `pgf-umlcd` for sequence and class diagrams [GameSpy Research/Definition/retrospy.cls:29-30]().
*   **Layout:** `fancyhdr` for headers/footers, `titlesec` for section formatting, and `tcolorbox` for code highlighting [GameSpy Research/Definition/retrospy.cls:19,23,25]().
*   **Tables:** `tabularx`, `longtable`, and `array` for multi-page protocol key definitions [GameSpy Research/Definition/retrospy.cls:18,20,28]().

**Sources:** [GameSpy Research/Definition/retrospy.cls:1-30]()

## Visual Branding and Page Layout

The template enforces a specific visual identity through `fancyhdr` and custom title hooks.

### Header and Footer Configuration
The page style is set to `fancy` [GameSpy Research/Definition/retrospy.cls:44](), with the following elements:
*   **Left Header:** The `RetroSpyLogoWithText.png` image [GameSpy Research/Definition/retrospy.cls:47]().
*   **Right Header:** Static text "Research on GameSpy protocol" [GameSpy Research/Definition/retrospy.cls:46]().
*   **Left Footer:** The current page number [GameSpy Research/Definition/retrospy.cls:48]().
*   **Right Footer:** The `RetroSpy_Logo_with_Long_Text.png` branding [GameSpy Research/Definition/retrospy.cls:49]().

### Title Page Implementation
The title page uses `titling` hooks to inject GameSpy-specific branding:
*   `maketitlehooka`: Sets the page style to empty and centers the content [GameSpy Research/Definition/retrospy.cls:80-83]().
*   `maketitlehookc`: Includes the `GameSpylogoindustries.pdf` logo and the "First Edition" label [GameSpy Research/Definition/retrospy.cls:84-86]().

**Sources:** [GameSpy Research/Definition/retrospy.cls:44-50](), [GameSpy Research/Definition/retrospy.cls:80-86]()

## Protocol Documentation Environments

To standardize how requests and responses are documented, the class provides semantic commands and custom boxes.

### Semantic Protocol Markers
These commands provide bold labels for documenting the exchange between clients and servers:
*   `\ClientRequest`: Produces a flush-left **Client request:** label [GameSpy Research/Definition/retrospy.cls:69]().
*   `\ServerResponse`: Produces a flush-left **Server response:** label [GameSpy Research/Definition/retrospy.cls:71]().
*   `\ServerChallenge`: Produces a flush-left **Server challenge:** label [GameSpy Research/Definition/retrospy.cls:73]().

### Data Highlighting
The `mybox` environment is a `tcolorbox` used for code snippets and packet captures. It includes an automatic counter prefixed with "Code" and is scoped within sections [GameSpy Research/Definition/retrospy.cls:75-76]().

### Code Entity Association: Template Elements
The following diagram illustrates how LaTeX macros map to the rendered components of a research document.

**Document Authoring Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Document Section"]
        B["Packet Capture"]
        C["Key-Value Table"]
        D["Sequence Diagram"]
    end

    subgraph "Code Entity Space (retrospy.cls)"
        A --> E["\myparagraph"]
        B --> F["mybox (tcolorbox)"]
        C --> G["newcolumntype A/B/C"]
        D --> H["pgf-umlsd / pgf-umlcd"]
        I["\ClientRequest"]
        J["\ServerResponse"]
    end

    F -- "Uses" --> J
    F -- "Uses" --> I
```
**Sources:** [GameSpy Research/Definition/retrospy.cls:53-76]()

## Table and Diagram Styles

### Custom Column Types
The template defines specialized column types to handle the repetitive nature of GameSpy key-value documentation:
*   `M{width}`: A centered `m` type column [GameSpy Research/Definition/retrospy.cls:60]().
*   `A`: A three-column layout (2cm, 7cm, 1cm) typically used for `Key | Description | Type` tables [GameSpy Research/Definition/retrospy.cls:61]().
*   `B`: A two-column layout (2cm, 8cm) [GameSpy Research/Definition/retrospy.cls:62]().
*   `C`: A two-column layout using standard `m` alignment (2cm, 9cm) [GameSpy Research/Definition/retrospy.cls:63]().

### TikZ Block Styles
For flowcharts, the class defines a standard `block` and `line` style:
*   `block`: Thick border, 3cm width, 1.5cm minimum height, centered text [GameSpy Research/Definition/retrospy.cls:33]().
*   `line`: A standard `-latex` arrow style [GameSpy Research/Definition/retrospy.cls:38]().

### Implementation Logic: Table Column Mapping
The following diagram shows how the LaTeX column definitions facilitate structured protocol documentation.

**Table Layout Logic**
```mermaid
classDiagram
    class ColumnDefinitions {
        +M(width) center_aligned
        +A (2cm|7cm|1cm) protocol_keys
        +B (2cm|8cm) generic_data
        +C (2cm|9cm) left_aligned_data
    }
    class TikZStyles {
        +block thick_border
        +line latex_arrow
    }
    class ProtocolEnvironments {
        +ClientRequest()
        +ServerResponse()
        +ServerChallenge()
    }
    ColumnDefinitions <|-- ProtocolEnvironments : "Used in Tables"
```
**Sources:** [GameSpy Research/Definition/retrospy.cls:33-39](), [GameSpy Research/Definition/retrospy.cls:60-63]()

## Evolution of the Template

The template has evolved through three primary iterations preserved in the repository:
1.  **Legacy LaTeX:** Contained basic `M` and `A` column types but lacked TikZ block styles [Old/Latex Version/Definition/retrospy.cls:40-41]().
2.  **Arves Version:** Utilized a `\KeysTabularStyle` command instead of `newcolumntype` and used `verbatim` instead of `tcolorbox` for code [Old/Arves Version/Definition/retrospy.cls:20,39]().
3.  **Current Version:** Located in `GameSpy Research/Definition/`, this version adds `tcolorbox` for breakable code blocks and full TikZ/UML support [GameSpy Research/Definition/retrospy.cls:23-30]().

**Sources:** [Old/Latex Version/Definition/retrospy.cls:1-53](), [Old/Arves Version/Definition/retrospy.cls:1-52](), [GameSpy Research/Definition/retrospy.cls:1-89]()

---

# Page: GameSpy SDK Architecture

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

# Page: Common Protocol Conventions

# Common Protocol Conventions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GameSpy Research/Research On GameSpy Protocol.tex](GameSpy Research/Research On GameSpy Protocol.tex)
- [Old/Arves Version/GameSpy protocol research and documentation.pdf](Old/Arves Version/GameSpy protocol research and documentation.pdf)
- [Old/Complete gamespy protocol.txt](Old/Complete gamespy protocol.txt)

</details>



This page documents the cross-cutting architectural patterns and data conventions shared across the GameSpy SDK modules and backend services. These conventions ensure interoperability between disparate services like Presence (GPCM), Server Browsing (SB), and Statistics (GSTATS).

## String Pattern (Key-Value Pairs)

The most prevalent convention in GameSpy protocols is the backslash-delimited string pattern. This format is used by GPCM, GPSP, GSTATS, CD-Key, and QR version 1 [GameSpy Research/Research On GameSpy Protocol.tex:181-182]().

### Format Specification
Data is represented as a series of key-value pairs where both the key and the value are wrapped in backslashes (`\`).

| String Component | Description |
| :--- | :--- |
| `\key\value\` | Standard key-value pair where the key is **key** and its value is **value** [GameSpy Research/Research On GameSpy Protocol.tex:191](). |
| `\\command\\` | A double-backslash prefix typically denotes a command name or a server-side response type [Old/Complete gamespy protocol.txt:24-25](). |

### Types of Strings
1.  **Value String**: Represents data attributes (e.g., `\pid\13\`, `\userid\0\`) [GameSpy Research/Research On GameSpy Protocol.tex:198-213]().
2.  **Command String**: Represents an action or request. Commands usually end with `\final\` or a specific delimiter depending on the sub-protocol [GameSpy Research/Research On GameSpy Protocol.tex:216-220]().

## XOR Encryption (Enctype)

GameSpy employs a family of XOR-based stream ciphers known as **Enctype**. These are used to obfuscate traffic, particularly in the Server Browser and GSTATS protocols.

### Enctype Variants
The encryption relies on specific "Engine Strings" or "Secret Keys" to seed the XOR state.

| Enctype | Common Seed String | Usage Context |
| :--- | :--- | :--- |
| **Enctype 0** | No encryption | Plaintext communication. |
| **Enctype 1** | `GameSpy3D` | Standard QR1/SB obfuscation. |
| **Enctype 2** | `Industries` / `ProjectAphex` | Enhanced GSTATS/SB encryption. |

### Implementation Logic
The encryption is generally implemented as a rolling XOR. For example, in GSTATS, certain binary headers are XORed with a fixed 32-bit key `0x70F33A5F` [GameSpy Research/Research On GameSpy Protocol.tex:6.1]().

## Challenge-Response Authentication

Most GameSpy services utilize a non-interactive challenge-response mechanism to verify client authenticity without transmitting passwords in plaintext.

### The Handshake Flow
1.  **Server Challenge**: Upon connection, the server sends a random alphanumeric string (usually 10 characters) [Old/Complete gamespy protocol.txt:41-44]().
2.  **Client Response**: The client computes an MD5 hash using the following components:
    *   MD5 hash of the user's password.
    *   48 spaces (padding).
    *   User identifier (e.g., `uniquenick` or `AuthToken`).
    *   The client's own random challenge.
    *   The server's challenge.
    *   MD5 hash of the password (again).
3.  **Proof**: The server validates the response and sends a `proof` back to the client to prove its own identity [Old/Complete gamespy protocol.txt:78-87]().

### Identity Diagram: Code to Logic
The following diagram bridges the protocol concepts to the data entities found in the SDK.

**Authentication Entity Mapping**
```mermaid
graph TD
    subgraph "Protocol Space"
        A["\challenge\"]
        B["\response\"]
        C["\proof\"]
    end

    subgraph "Code Entity Space (GPCM/GPSP)"
        D["GS_LOGIN_TOKEN"]
        E["MD5_Hash_Function"]
        F["partnerid"]
    end

    A -->|Seeds| E
    D -->|Contains| B
    F -->|Modifies| B
    E -->|Generates| C
```
Sources: [Old/Complete gamespy protocol.txt:40-75](), [Old/Complete gamespy protocol.txt:113-120]()

## Identifiers: gamename and secretKey

Every game integrated with GameSpy is assigned two primary identifiers that appear across almost all protocol headers.

*   **gamename**: A unique string identifying the title (e.g., `gbrome` for Imperivm III, `crysis2` for Crysis 2) [GameSpy Research/Research On GameSpy Protocol.tex:8.1-8.2]().
*   **secretKey**: A private alphanumeric string used for computing HMACs and challenge responses. This key is never sent in plaintext over the wire.
*   **productid**: A numeric identifier used in CD-Key verification and GSTATS [Old/Complete gamespy protocol.txt:66-94]().

## Packet Header Conventions

While TCP-based protocols (GPCM, SB) use the String Pattern, UDP-based protocols (QR2, NatNeg) use fixed-width binary headers.

### NatNeg Packet Structure
The `NatNegPacket` serves as a template for all NAT negotiation traffic.

| Offset | Size | Field | Description |
| :--- | :--- | :--- | :--- |
| 0 | 6 | `magic` | Fixed bytes: `0xFD 0xFC 0x1E 0x66 0x6A 0xB2` [Old/Complete gamespy protocol.txt:193](). |
| 6 | 1 | `version` | Protocol version (typically `0x03`) [Old/Complete gamespy protocol.txt:194](). |
| 7 | 1 | `packettype` | Identifies the sub-packet (Init, Connect, Report) [Old/Complete gamespy protocol.txt:180](). |
| 8 | 4 | `cookie` | A unique integer to match requests/responses [Old/Complete gamespy protocol.txt:181](). |

**Data Flow: Binary Packet Handling**
```mermaid
graph LR
    subgraph "Network Layer"
        UDP["UDP Datagram"]
    end

    subgraph "Code Logic (NatNeg)"
        H["_NatNegPacket Header"]
        P["Packet Union"]
        I["_InitPacket"]
        C["_ConnectPacket"]
        R["_ReportPacket"]
    end

    UDP --> H
    H --> P
    P --> I
    P --> C
    P --> R
```
Sources: [Old/Complete gamespy protocol.txt:145-190]()

## Error Handling

Errors are standardized across GPCM and GPSP using the command string pattern. A fatal error typically includes an error code and a human-readable message.

**Standard Error Format:**
`\error\\err\CODE\fatal\\errmsg\MESSAGE\id\1\final\` [Old/Complete gamespy protocol.txt:35]()

Sources:
* [GameSpy Research/Research On GameSpy Protocol.tex:176-220]()
* [Old/Complete gamespy protocol.txt:21-36]()
* [Old/Complete gamespy protocol.txt:174-194]()

---

# Page: SDK UML and Architectural Diagrams

# SDK UML and Architectural Diagrams

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Old/GameSpy Server Structure.vsd](Old/GameSpy Server Structure.vsd)
- [Old/GameSpy_SDK_UML.drawio](Old/GameSpy_SDK_UML.drawio)
- [Old/Gamespy SDK UML.vsd](Old/Gamespy SDK UML.vsd)
- [Old/Gamespy working flow-process diagram.vsd](Old/Gamespy working flow-process diagram.vsd)
- [Old/Gamespy.vsd](Old/Gamespy.vsd)
- [Old/RetroSpy_UML.xml](Old/RetroSpy_UML.xml)
- [Old/Retrospy UML.vsd](Old/Retrospy UML.vsd)

</details>



This section documents the legacy architectural diagrams and UML models found in the `Old/` directory of the repository. These diagrams represent historical research into the GameSpy SDK's modular structure, connection lifecycles, and internal data flow. They provide a bridge between the natural language protocol descriptions and the specific code entities (classes, functions, and modules) that implement the GameSpy middleware.

## Historical Context and Scope
The repository contains several diagram formats including `.drawio` (XML-based), `.vsd` (Microsoft Visio), and `.xml` (RetroSpy-specific UML). These diagrams were produced during different phases of reverse-engineering to visualize:
*   **Module Dependencies:** How high-level SDKs (e.g., `Peer`) rely on lower-level transports (`gt2`).
*   **Connection Lifecycle:** The sequence of packets required to move from an "Available Check" to a fully authenticated session.
*   **Presence Management:** Interaction between the Client, GPCM (Connection Manager), and GPSP (Search Manager).

### Primary Architectural Files
*   `Old/GameSpy_SDK_UML.drawio`: A comprehensive module dependency map. [Old/GameSpy_SDK_UML.drawio:1-25]()
*   `Old/Gamespy working flow-process diagram.vsd`: Depicts the logic for server discovery and heartbeat reporting. [Old/Gamespy working flow-process diagram.vsd:1-5]()
*   `Old/RetroSpy_UML.xml`: Contains sequence diagrams for the RetroSpy emulator implementation. [Old/RetroSpy_UML.xml:1-10]()

---

## SDK Module Dependency Architecture
The GameSpy SDK is highly modular. Higher-level services like **Peer** and **Server Browser** are built upon common core modules for transport and query reporting. The following diagram bridges the system names to the underlying code modules.

**GameSpy SDK Module Hierarchy**
```mermaid
graph TD
    subgraph "High-Level SDKs"
        [PeerSDK] --> [ServerBrowserSDK]
        [PeerSDK] --> [ChatSDK]
        [SakeSDK]
        [AtlasSDK]
    end

    subgraph "Mid-Level Logic"
        [ServerBrowserSDK] --> [QR2SDK]
        [ChatSDK] --> [TransportSDK_gt2]
        [PresenceSDK_GP] --> [GPCM]
        [PresenceSDK_GP] --> [GPSP]
    end

    subgraph "Core Foundations"
        [QR2SDK] --> [CommonSDK]
        [TransportSDK_gt2] --> [CommonSDK]
        [NatNegSDK] --> [CommonSDK]
        [GSTATS] --> [CommonSDK]
    end

    style [CommonSDK] stroke-dasharray: 5 5
```
**Sources:** `Old/Gamespy SDK UML.vsd` [Old/Gamespy SDK UML.vsd:4-4](), `Old/GameSpy_SDK_UML.drawio` [Old/GameSpy_SDK_UML.drawio:1-10]()

---

## Connection Lifecycle and Process Flow
The "Working Flow" diagrams describe the transition states a client undergoes when joining a multiplayer session. This involves three distinct phases: Availability, Authentication, and Session Establishment.

### 1. Availability and Query Phase
Before any connection is made, the client performs an `Available Check` to ensure the backend services for a specific `gamename` are online.

**Client-to-Master Flow**
| Step | Action | Protocol | Code Entity / Function |
| :--- | :--- | :--- | :--- |
| 1 | Availability Check | UDP | `GSA_AvailableCheck` |
| 2 | Master Server Query | TCP | `ServerBrowserUpdate` |
| 3 | Heartbeat (Host) | UDP | `qr2_heartbeat` |
| 4 | NAT Traversal | UDP | `NNProcess` / `NatNeg` |

**Sources:** `Old/Gamespy working flow-process diagram.vsd` [Old/Gamespy working flow-process diagram.vsd:3-3](), `Old/Gamespy.vsd` [Old/Gamespy.vsd:3-3]()

### 2. Authentication Sequence
The legacy UML depicts the `GP` (General Presence) module's interaction with `GPCM` for logins.

**GPCM Login Sequence**
```mermaid
sequenceDiagram
    participant C as "Client (GP SDK)"
    participant M as "GPCM (gpcm.gamespy.com)"
    
    C->>M: "Establish TCP (Port 29900)"
    M-->>C: "lc=1 (Login Challenge)"
    Note over C: "compute_response(password, challenge)"
    C->>M: "\login\...\response=[MD5_HASH]..."
    alt Success
        M-->>C: "\logininfo\sesskey=[KEY]\lt=[TICKET]"
    else Failure
        M-->>C: "\error\err=[CODE]\errmsg=[MSG]"
    end
```
**Sources:** `Old/RetroSpy_UML.xml` [Old/RetroSpy_UML.xml:1-5](), `Old/Gamespy.vsd` [Old/Gamespy.vsd:3-3]()

---

## Presence and Search Manager Interaction
Historical diagrams in `RetroSpy_UML.xml` and `Retrospy UML.vsd` detail how the Presence system splits responsibilities between connection management and player searching.

### Module Responsibilities
| Module | Code Identifier | Role |
| :--- | :--- | :--- |
| **GPCM** | `gpcm.gamespy.com` | Manages buddy lists, status updates (`\status\`), and active sessions. |
| **GPSP** | `gpsp.gamespy.com` | Handles account creation (`\newuser\`), profile searches (`\search\`), and unique nick checks. |
| **GP SDK** | `gp.h` / `gp.c` | The client-side interface that abstracts both GPCM and GPSP. |

**Presence Data Flow**
```mermaid
graph LR
    subgraph "Client Space"
        [GP_SDK] -- "gpConnect()" --> [GPCM_Client]
        [GP_SDK] -- "gpSearchProfile()" --> [GPSP_Client]
    end

    subgraph "Server Space"
        [GPCM_Client] <--> [GPCM_Service_Port_29900]
        [GPSP_Client] <--> [GPSP_Service_Port_29901]
        [GPCM_Service_Port_29900] --- [UserDatabase]
        [GPSP_Service_Port_29901] --- [UserDatabase]
    end
```
**Sources:** `Old/Retrospy UML.vsd` [Old/Retrospy UML.vsd:4-4](), `Old/RetroSpy_UML.xml` [Old/RetroSpy_UML.xml:1-5]()

---

## Server Discovery Structure
The `GameSpy Server Structure.vsd` file outlines the hierarchy of the master server system, which was designed to handle thousands of concurrent games.

*   **Master Server (MS):** Acts as the central directory. It redirects clients to specific `gamename` lists.
*   **Query & Reporting 2 (QR2):** The protocol used by individual game servers to update their status (players, map, frag limits) to the Master Server.
*   **Server Browser (SB):** The client-side SDK that downloads and filters these lists.

**Server Reporting Architecture**
```mermaid
graph TD
    [Game_Server_Instance] -- "qr2_send_heartbeat()" --> [Master_Server]
    [Master_Server] -- "Key-Value Storage" --> [Server_Database]
    [Client_Browser] -- "ServerBrowserUpdate()" --> [Master_Server]
    [Master_Server] -- "Encrypted List" --> [Client_Browser]
    [Client_Browser] -- "Direct UDP Query" --> [Game_Server_Instance]
```
**Sources:** `Old/GameSpy Server Structure.vsd` [Old/GameSpy Server Structure.vsd:1-2](), `Old/Gamespy working flow-process diagram.vsd` [Old/Gamespy working flow-process diagram.vsd:3-3]()

---

# Page: Presence and Authentication Protocols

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

# Page: GPCM – Presence Connection Manager

# GPCM – Presence Connection Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GameSpy Research/Research On GameSpy Protocol.tex](GameSpy Research/Research On GameSpy Protocol.tex)
- [Old/Arves Version/GameSpy protocol research and documentation.tex](Old/Arves Version/GameSpy protocol research and documentation.tex)
- [Old/Complete gamespy protocol.txt](Old/Complete gamespy protocol.txt)

</details>



The **GameSpy Presence Connection Manager (GPCM)** is the primary service responsible for account authentication, session management, and real-time presence (buddy lists and status updates). It operates as a stateful TCP service on `gpcm.gamespy.com:29900` [Old/Complete gamespy protocol.txt:11-11]().

## 1. Connection Handshake and Authentication
The GPCM authentication flow follows a mutual challenge-response pattern to ensure both the client and server are authentic without transmitting passwords in plain text [Old/Arves Version/GameSpy protocol research and documentation.tex:99-103]().

### 1.1. Server Challenge
Upon accepting a TCP connection, the server immediately sends a `\lc\1` command containing a random 10-character alphanumeric challenge [Old/Complete gamespy protocol.txt:40-44]().

**Server Initial Packet:**
`\lc\1\challenge\ASDFGHJKL1\id\1\`

### 1.2. Client Login Request
The client responds with a `\login\` command. This request includes the client's own challenge and the calculated MD5 `response` [Old/Complete gamespy protocol.txt:46-48]().

| Parameter | Description |
| :--- | :--- |
| `user` | Format: `NICKNAME@EMAIL` (Profile login) [Old/Complete gamespy protocol.txt:57-57]() |
| `uniquenick` | Unique nickname (UniqueNick login) [Old/Complete gamespy protocol.txt:56-56]() |
| `challenge` | Random alphanumeric string generated by the client [Old/Complete gamespy protocol.txt:54-54]() |
| `response` | MD5 hash proving password knowledge [Old/Complete gamespy protocol.txt:63-63]() |
| `gamename` | Identifier for the game (e.g., `gbrome`) [Old/Complete gamespy protocol.txt:67-67]() |
| `sdkrevision` | Bitmask/integer representing the SDK version [Old/Complete gamespy protocol.txt:69-69]() |
| `partnerid` | ID for third-party backends (e.g., 11 for Nintendo) [Old/Complete gamespy protocol.txt:60-62]() |

### 1.3. MD5 Hash Construction
The `response` is an MD5 hash of a concatenated string. If `partnerid` is non-zero, the `user` string is prefixed with `PartnerID@` (except for AuthToken logins) [Old/Complete gamespy protocol.txt:74-76]().

**Construction Pattern:**
`MD5(MD5(password) + [48 spaces] + user_string + client_challenge + server_challenge + MD5(password))` [Old/Complete gamespy protocol.txt:78-86]()

### 1.4. Server Response (Proof)
If successful, the server returns `\lc\2`, providing a `sesskey` and a `proof` [Old/Complete gamespy protocol.txt:103-111](). The `proof` allows the client to verify it is talking to the legitimate GameSpy server.

**Proof Construction:**
`MD5(MD5(password) + [48 spaces] + user_string + server_challenge + client_challenge + MD5(password))` [Old/Complete gamespy protocol.txt:113-120]()

**Sources:** [Old/Complete gamespy protocol.txt:40-120](), [Old/Arves Version/GameSpy protocol research and documentation.tex:99-114]()

---

## 2. Protocol Logic and Entity Mapping

The following diagram maps the GPCM protocol flow to the underlying code logic and session entities.

**GPCM Authentication Flow**
```mermaid
sequenceDiagram
    participant C as "Client (gpcm_client.c)"
    participant S as "GPCM Server (gpcm_server.cpp)"
    
    Note over S: OnConnectionAccepted
    S->>C: "\lc\1\challenge\[server_chal]\id\1\"
    
    Note over C: GpGenerateClientChallenge()
    Note over C: GpComputeResponse(pass, user, s_chal, c_chal)
    C->>S: "\login\user\[nick@email]\challenge\[client_chal]\response\[md5]..."
    
    Note over S: GpVerifyClientResponse()
    Note over S: GpGenerateSessionKey()
    S->>C: "\lc\2\sesskey\12345\proof\[md5_proof]\userid\...\profileid\..."
    
    Note over C: GpVerifyServerProof()
    Note over C: GPI_NEW_LIST_RETRIEVAL_ON_LOGIN
```
**Sources:** [Old/Complete gamespy protocol.txt:40-120](), [GameSpy Research/Research On GameSpy Protocol.tex:155-157]()

---

## 3. Profile Management
Once authenticated, the client uses the established `sesskey` to manage profile data.

### 3.1. getprofile
Retrieves public or private information for a specific `profileid`.
*   **Request:** `\getprofile\\sesskey\12345\profileid\67890\id\1\`
*   **Response:** Returns standard profile keys such as `nick`, `firstname`, `lastname`, and `countrycode`.

### 3.2. updatepro
Updates the attributes of the currently logged-in profile.
*   **Request:** `\updatepro\\sesskey\12345\firstname\John\lastname\Doe\id\1\`
*   **Fields:** Often includes `birthdate`, `zipcode`, and custom game-specific fields.

**Sources:** [Old/Complete gamespy protocol.txt:15-18](), [Old/Arves Version/GameSpy protocol research and documentation.tex:63-65]()

---

## 4. Presence and Buddy Lists
GPCM handles the real-time state of the "Buddy List."

### 4.1. Buddy Retrieval
Modern SDKs use the `GPI_NEW_LIST_RETRIEVAL_ON_LOGIN` flow. Upon login, the server automatically pushes the buddy list to the client using `\bm\` (Buddy Message) or specific status commands.

### 4.2. Status Updates
Clients broadcast their availability using the `\status\` command.
*   **Parameters:**
    *   `s`: Status code (0: Offline, 1: Online, 2: Away, etc.)
    *   `ss`: Status string (e.g., "In Lobby")
    *   `loc`: Location string (e.g., `home://`) [Old/Arves Version/GameSpy protocol research and documentation.tex:56-56]()
    *   `ip`: Local IP address for P2P connectivity.
    *   `port`: Local port for P2P connectivity [Old/Complete gamespy protocol.txt:65-65]().

**Presence State Transition**
```mermaid
stateDiagram-v2
    [*] --> "Disconnected"
    "Disconnected" --> "Authenticating" : TCP 29900
    "Authenticating" --> "Connected" : \lc\2 (Success)
    "Connected" --> "InGame" : \status\s\1\ss\Playing
    "InGame" --> "Away" : \status\s\2
    "Connected" --> [*] : \logout\ or TCP Close
```
**Sources:** [Old/Arves Version/GameSpy protocol research and documentation.tex:55-56](), [Old/Complete gamespy protocol.txt:64-65]()

---

## 5. Error Handling
GPCM uses a standardized error format. Errors can be "fatal" (resulting in immediate disconnection) or non-fatal [Old/Complete gamespy protocol.txt:34-36]().

**Format:**
`\error\\err\[CODE]\fatal\\errmsg\[MESSAGE]\id\[ID]\final\`

| Field | Description |
| :--- | :--- |
| `err` | Numerical error code (e.g., 0x101 for Invalid Login) |
| `fatal` | If present, the connection will be severed [Old/Complete gamespy protocol.txt:35-35]() |
| `errmsg` | Human-readable description of the error |

**Sources:** [Old/Complete gamespy protocol.txt:25-36]()

---

# Page: GPSP – Presence Search Player

# GPSP – Presence Search Player

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GameSpy Research/Research On GameSpy Protocol.tex](GameSpy Research/Research On GameSpy Protocol.tex)
- [Old/Arves Version/GameSpy protocol research and documentation.tex](Old/Arves Version/GameSpy protocol research and documentation.tex)
- [Old/Complete gamespy protocol.txt](Old/Complete gamespy protocol.txt)

</details>



The **GameSpy Presence Search Player (GPSP)** protocol is a TCP-based service operating on port `29901`. It provides the backend functionality for player discovery, account creation, and profile validation [GameSpy Research/Research On GameSpy Protocol.tex:52-52](). While the **GPCM** (Connection Manager) handles the persistent session and buddy messaging, GPSP is primarily a request-response service used for searching the global GameSpy user database and registering new accounts [Old/Arves Version/GameSpy protocol research and documentation.tex:54-58]().

## 1. Protocol Structure and Conventions

GPSP utilizes the standard GameSpy **String Pattern** format, where data is encapsulated between backslashes (`\key\value\`). Commands are initiated by the client and typically follow a `\command\\parameter\value\id\1\` structure [Old/Complete gamespy protocol.txt:21-35]().

### 1.1 PartnerID and Namespace Scoping
The GameSpy database is partitioned using two primary identifiers to manage account scope:
*   **PartnerID**: Identifies a specific backend partner (e.g., Nintendo Wi-Fi Connection is PartnerID 11). A PartnerID of 0 refers to the native GameSpy service [Old/Complete gamespy protocol.txt:60-62]().
*   **NamespaceID**: Defines a specific naming context. A profile can have one `uniquenick` per namespace. Namespace 0 is reserved for GameSpy Arcade [Old/Arves Version/GameSpy protocol research and documentation.tex:67-69]().

## 2. User Creation Flow (`newuser`)

Creating a new account requires the `\newuser\` command. Unlike standard login, sensitive fields like passwords and CD-Keys are obfuscated using a specific XOR-based encoding [Old/Complete gamespy protocol.txt:89-100]().

### 2.1 Password and CD-Key Encoding
The `passwordenc` and `cdkeyenc` fields are generated using the following algorithm:
1.  **XOR Encoding**: The raw string is XORed against a GameSpy-specific seed/key.
2.  **Base64**: The resulting binary data is Base64 encoded for transmission [Old/Complete gamespy protocol.txt:93-98]().

### 2.2 `newuser` Parameters
| Parameter | Description |
| :--- | :--- |
| `email` | The email address for the new User account (must be unique) |
| `nick` | The profile nickname |
| `passwordenc` | XOR + Base64 encoded password |
| `uniquenick` | The unique nickname for the specified namespace |
| `cdkeyenc` | XOR + Base64 encoded CD-Key |
| `productid` | The internal GameSpy ID for the game |
| `gamename` | The string identifier for the game (e.g., `gbrome`) |
| `namespaceid` | The namespace scope for the `uniquenick` |
| `partnerid` | The partner identifier (defaults to 0) |

**Sources:** [Old/Complete gamespy protocol.txt:89-100](), [Old/Arves Version/GameSpy protocol research and documentation.tex:60-70]()

## 3. Search and Validation Commands

GPSP provides several methods to query the user database. These are essential for finding friends to add to a buddy list or checking if a nickname is available.

### 3.1 `search` and `searchunique`
*   **search**: Used to find profiles based on general criteria like `nick` and `email` [Old/Complete gamespy protocol.txt:12-12]().
*   **searchunique**: Specifically targets the `uniquenick` field within a given `namespaceid` [Old/Arves Version/GameSpy protocol research and documentation.tex:83-85]().

### 3.2 `check` Command
The `check` command is used to verify if a specific `nick` or `uniquenick` is already in use within a namespace before attempting registration.

## 4. Architectural Data Flow

The following diagrams illustrate the relationship between the GPSP protocol and the underlying SDK entities.

### 4.1 GPSP Command Mapping
This diagram bridges the protocol commands to the logical entities they interact with in the backend.

```mermaid
graph TD
    subgraph "GPSP Protocol (TCP 29901)"
        CMD_NEW["\newuser\"]
        CMD_SEARCH["\search\"]
        CMD_UNIQ["\searchunique\"]
        CMD_CHECK["\check\"]
    end

    subgraph "Backend Entities"
        USER["User (Email/Pass)"]
        PROFILE["Profile (Nick/Info)"]
        NS["Namespace"]
        UNIQ_NICK["UniqueNick"]
    end

    CMD_NEW --> USER
    CMD_NEW --> PROFILE
    CMD_NEW --> UNIQ_NICK
    CMD_SEARCH --> PROFILE
    CMD_UNIQ --> UNIQ_NICK
    UNIQ_NICK -- "Scoped by" --> NS
    PROFILE -- "Belongs to" --> USER
```
**Sources:** [Old/Arves Version/GameSpy protocol research and documentation.tex:59-70](), [Old/Complete gamespy protocol.txt:89-100]()

### 4.2 Account Registration Sequence
This diagram depicts the flow of a client registering a new account through the GPSP interface.

```mermaid
sequenceDiagram
    participant C as Client (Presence SDK)
    participant GPSP as gpsp.gamespy.com
    participant DB as Account Database

    Note over C: XOR + Base64(Password)
    C->>GPSP: \newuser\\email\...\passwordenc\...\id\1\
    GPSP->>DB: Check Email Uniqueness
    GPSP->>DB: Check UniqueNick in Namespace
    alt Success
        DB-->>GPSP: Created ProfileID/UserID
        GPSP-->>C: \nuc\\userid\123\profileid\456\id\1\
    else Failure
        GPSP-->>C: \error\\err\514\errmsg\User already exists\id\1\
    end
```
**Sources:** [Old/Complete gamespy protocol.txt:35-35](), [Old/Complete gamespy protocol.txt:89-100](), [GameSpy Research/Research On GameSpy Protocol.tex:165-166]()

## 5. Error Handling
GPSP uses a standardized error format for all failed commands. If a search returns no results or a registration fails, the server responds with:
`\error\\err\CODE\fatal\\errmsg\MESSAGE\id\ID\final\`

Common error scenarios include:
*   **User already exists**: Triggered when the `email` is already registered.
*   **UniqueNick taken**: Triggered when the `uniquenick` is already used in the requested `namespaceid`.

**Sources:** [Old/Complete gamespy protocol.txt:35-35]()

---

# Page: Buddy Messaging (BM) and Friend System

# Buddy Messaging (BM) and Friend System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GameSpy Research/Research On GameSpy Protocol.tex](GameSpy Research/Research On GameSpy Protocol.tex)
- [Old/Complete gamespy protocol.txt](Old/Complete gamespy protocol.txt)

</details>



The Buddy Messaging (BM) system is a sub-component of the **GameSpy Presence Connection Manager (GPCM)** protocol. It facilitates real-time communication, friend list management, and presence propagation between authenticated profiles. The system handles friend requests, authorization, status updates, and provides a transport mechanism for NAT traversal signaling between peers.

## Message Types and Data Flow

Buddy operations are initiated via the `\bm\` command over the GPCM TCP connection [Old/Complete gamespy protocol.txt:11-12](). Every message includes a message type (represented by an integer) and a target `profileid`.

### Core Message Types
The following message types are defined within the GPI (GameSpy Presence Interface) layer:

| Type ID | Constant | Description |
| :--- | :--- | :--- |
| 1 | `GPI_BM_MESSAGE` | A standard instant message (chat) sent to a buddy. |
| 2 | `GPI_BM_REQUEST` | A request to add another profile to the buddy list. |
| 3 | `GPI_BM_AUTH` | An authorization response to a buddy request. |
| 4 | `GPI_BM_REVOKE` | Revokes a previously granted buddy authorization. |
| 5 | `GPI_BM_INVITE` | A game-specific invite (often containing connection strings). |
| 6 | `GPI_BM_UTM` | Universal Transport Message (used for NAT traversal/p2p). |

**Sources:** [Old/Complete gamespy protocol.txt:20-31](), [GameSpy Research/Research On GameSpy Protocol.tex:179-196]()

### Buddy Request Flow
When a user attempts to add a friend, the system follows an asynchronous handshake:

1.  **Request:** The requester sends a `\bm\2` message to the server targeting a `profileid`.
2.  **Notification:** If the target is online, the GPCM server forwards the `\bm\2` message to the target. If offline, the server queues it.
3.  **Authorization:** The target responds with `\bm\3` (Authorize) or `\bm\4` (Revoke/Decline).
4.  **Completion:** Upon authorization, both clients receive a status update, and the new buddy appears in their respective lists.

## Status Update Propagation

Presence in GameSpy is not just "Online/Offline" but includes rich metadata. When a client's state changes, it sends a `\status\` command to GPCM.

### Status Parameters
The status update includes several key-value pairs that are propagated to all authorized buddies:

*   **`stat`**: The status integer (e.g., 0: Offline, 1: Available, 2: Away, 3: In-Game).
*   **`msg`**: A string representing a custom status message.
*   **`loc`**: A location string (often used for game-specific data like "In Lobby" or "Map: De_Dust").
*   **`ip`**: The client's local IP address (used for P2P connectivity).
*   **`port`**: The client's listening port.

**Sources:** [Old/Complete gamespy protocol.txt:63-66](), [GameSpy Research/Research On GameSpy Protocol.tex:198-213]()

### Presence Data Flow
The GPCM server acts as a pub/sub hub for status updates.

```mermaid
sequenceDiagram
    participant C1 as Client A (Profile 101)
    participant S as GPCM Server
    participant C2 as Client B (Profile 102)

    Note over C1, C2: Both are Buddies
    C1->>S: \status\1\statstr\Playing\loc\Level1\ip\16843009\port\6500
    S->>S: Lookup Buddies for 101
    S-->>C2: \bm\100\f\101\msg\Playing\loc\Level1\ip\16843009\port\6500
```
**Sources:** [GameSpy Research/Research On GameSpy Protocol.tex:65-108](), [Old/Complete gamespy protocol.txt:40-47]()

## NAT Traversal Signaling (UTM)

The Buddy Messaging system provides a "back-channel" for clients to exchange NAT negotiation data. This is critical for Peer-to-Peer (P2P) gaming when both players are behind restrictive NATs. These messages are identified as `GPI_BM_UTM` (Universal Transport Message).

The GPCM server forwards these messages transparently. The payload typically contains:
1.  **Peer IP/Port**: Public and private addresses discovered via the `NatNeg` process.
2.  **Cookie**: A unique identifier to match the negotiation session.

### Integration with NatNeg
The `bm` sub-system works in tandem with the NatNeg servers (`natneg1.gamespy.com`, etc.) to facilitate the 3-stage handshake (Init, Connect, Report).

```mermaid
graph TD
    subgraph "GPCM Messaging Space"
        A["GPI_BM_UTM"] -- "Forwarded by" --> B["GPCM_Server"]
        B -- "Delivered to" --> C["Target_Buddy"]
    end

    subgraph "Code Entities"
        D["gpcm.gamespy.com:29900"]
        E["gsi_bm_send_utm()"]
        F["gsi_bm_on_message_received()"]
    end

    A <--> E
    B <--> D
    C <--> F
```
**Sources:** [Old/Complete gamespy protocol.txt:123-141](), [Old/Complete gamespy protocol.txt:176-190]()

## Block List Mechanism

The system includes a server-side block list to prevent harassment.
*   **Command**: `\block\` and `\unblock\`.
*   **Behavior**: When Profile A blocks Profile B, the GPCM server drops all `\bm\` and `\status\` messages originating from B intended for A.
*   **Visibility**: Profile B will see Profile A as permanently "Offline," even if Profile A is actually online.

## Implementation Details

### Message Formatting
Buddy messages follow the standard GameSpy backslash-delimited format [GameSpy Research/Research On GameSpy Protocol.tex:179-182]().

**Example Buddy Request:**
`\bm\2\f\123456\msg\Add me as a friend!\final\`
*   `\bm\2`: Message type 2 (Request).
*   `\f`: From profile ID.
*   `\msg`: Optional message text.

**Example Status Update:**
`\status\1\statstr\In Lobby\loc\map_de_dust\ip\192.168.1.5\port\11111\final\`

**Sources:** [Old/Complete gamespy protocol.txt:21-35](), [GameSpy Research/Research On GameSpy Protocol.tex:191-196]()

---

# Page: Server Discovery: Query & Reporting and Server Browser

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

# Page: Query & Reporting 2 (QR2)

# Query & Reporting 2 (QR2)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GameSpy Research/Research On GameSpy Protocol.tex](GameSpy Research/Research On GameSpy Protocol.tex)
- [Old/Arves Version/GameSpy protocol research and documentation.pdf](Old/Arves Version/GameSpy protocol research and documentation.pdf)
- [Old/Complete gamespy protocol.txt](Old/Complete gamespy protocol.txt)

</details>



The Query & Reporting 2 (QR2) protocol is the primary mechanism used by game servers to register their presence, report status, and provide metadata to the GameSpy master server. Operating over UDP on port 27900, it facilitates a "heartbeat" system where servers announce their existence and respond to queries from the master server or clients.

## Protocol Overview

QR2 is a packet-based protocol that uses a challenge-response mechanism to authenticate heartbeats and prevent spoofing. It supports hierarchical data reporting through "keys" (Server, Player, and Team levels).

### Connection Lifecycle
1.  **Available Check**: The client/server sends a `0x09` packet to verify the master server is reachable.
2.  **Initial Heartbeat**: The game server sends a Type 0 heartbeat to `gamename.master.gamespy.com`.
3.  **Challenge-Response**: The master server responds with a challenge. The game server must solve this using its `secretKey`.
4.  **Updates**: The game server sends periodic heartbeats (Type 0) to remain listed.
5.  **Keep-Alive**: The master server sends Type 1 packets to verify the game server is still active.

Sources: `[GameSpy Research/Research On GameSpy Protocol.tex:164-169]()`, `[Old/Complete gamespy protocol.txt:207-215]()`

## Packet Structure

QR2 packets begin with a Type byte followed by an Instance Key.

### Heartbeat Packet (Type 0)
The heartbeat is the core message sent by a game server to the master server.

| Field | Size | Description |
| :--- | :--- | :--- |
| Packet Type | 1 Byte | Always `0x00` for Heartbeat. |
| Instance Key | 4 Bytes | A unique session identifier generated by the SDK. |
| Payload | Variable | Contains the challenge response or server data. |

Sources: `[Old/Complete gamespy protocol.txt:215-225]()`

### Packet Types Reference
| ID | Name | Direction | Purpose |
| :--- | :--- | :--- | :--- |
| 0x00 | Heartbeat | Client -> Server | Register or update server status. |
| 0x01 | Keep-alive | Server -> Client | Request to confirm the server is still alive. |
| 0x02 | Challenge | Server -> Client | Sends a challenge string for authentication. |
| 0x03 | Client Msg | Server -> Client | Message for the client/server (e.g., error). |
| 0x09 | Available | Client -> Server | Check if the master server is online. |

Sources: `[Old/Complete gamespy protocol.txt:215-230]()`

## Challenge-Response Mechanism

To prevent unauthorized servers from registering, QR2 uses a cryptographic challenge. The master server sends a random challenge string, and the client must compute a response using the game's unique `secretKey`.

### The `compute_challenge_response` Process
1.  The server receives a `0x02` Challenge packet.
2.  The SDK retrieves the `secretKey` associated with the `gamename`.
3.  The response is generated by combining the challenge string and the secret key through a proprietary hashing/encryption algorithm.
4.  The response is sent back to the master server in a Type 0 packet.

### CD-Key & NatNeg Routing
QR2 also acts as a router for authentication and NAT traversal. If a game requires CD-Key verification, the QR2 heartbeat may trigger a lookup in the CD-Key backend. Similarly, NAT negotiation (NatNeg) requests are often initiated or coordinated through information exchanged via QR2 metadata.

Sources: `[GameSpy Research/Research On GameSpy Protocol.tex:164-173]()`, `[Old/Complete gamespy protocol.txt:230-240]()`

## Data Reporting & Keys

QR2 uses a key-value system to report server state. Keys are divided into reserved ranges.

### Key Types
*   **Server Keys**: Global server information (e.g., `hostname`, `mapname`, `numplayers`).
*   **Player Keys**: Information per player (e.g., `player_`, `score_`, `ping_`).
*   **Team Keys**: Information per team (e.g., `team_name_`, `team_t_`).
*   **Custom Keys**: Developers can define keys in the range **50–253**.

### Data Flow Diagram: Heartbeat and Registration
This diagram shows how the QR2 module interacts with the Master Server to register a game session.

```mermaid
sequenceDiagram
    participant GS [Game Server (SDK)]
    participant MS [Master Server (27900)]
    participant CD [CD-Key Server]

    Note over GS: SDK initializes QR2
    GS->>MS: Type 0x09 (Available Check)
    MS-->>GS: Type 0x09 (Available Response)
    
    GS->>MS: Type 0x00 (Initial Heartbeat + Instance Key)
    MS->>GS: Type 0x02 (Challenge String)
    
    Note over GS: compute_challenge_response(secretKey)
    GS->>MS: Type 0x00 (Challenge Response)
    
    MS->>CD: Verify CD-Key (If required)
    CD-->>MS: Validated
    
    Note over MS: Server added to Master List
    
    loop Every ~60 seconds
        MS->>GS: Type 0x01 (Keep-alive)
        GS-->>MS: Type 0x00 (Heartbeat Update)
    end
```
Sources: `[GameSpy Research/Research On GameSpy Protocol.tex:110-157]()`, `[Old/Complete gamespy protocol.txt:210-240]()`

## Implementation Details

### Echo and Error Handling
*   **Echo**: Used for LAN discovery and latency testing. A client can send an echo request to a server's QR2 port to receive an immediate response.
*   **Add-Error**: If the master server rejects a heartbeat (e.g., invalid `secretKey` or banned IP), it sends a `0x03` Client Message containing an error string.

### Architectural Mapping
The following diagram bridges the natural language concepts to the code entities typically found in a QR2 implementation.

```mermaid
graph TD
    subgraph "Client/Server SDK"
        QR2_Init["qr2_init()"]
        Heartbeat["qr2_heartbeat()"]
        Process["qr2_process_queries()"]
        KeyReg["qr2_register_key()"]
    end

    subgraph "Data Structures"
        InstKey["Instance Key (uint32)"]
        KeyMap["Key-Value Map (50-253)"]
    end

    subgraph "Network Packets"
        T0["Type 0: Heartbeat"]
        T1["Type 1: Keep-alive"]
        T2["Type 2: Challenge"]
        T9["Type 9: Available"]
    end

    QR2_Init --> InstKey
    Heartbeat --> T0
    Process --> T2
    Process --> T1
    KeyReg --> KeyMap
    T0 --> KeyMap
```
Sources: `[GameSpy Research/Research On GameSpy Protocol.tex:28-46]()`, `[Old/Complete gamespy protocol.txt:215-240]()`

---

# Page: Server Browser (SB)

# Server Browser (SB)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GameSpy Research/Research On GameSpy Protocol.tex](GameSpy Research/Research On GameSpy Protocol.tex)
- [Old/Arves Version/GameSpy protocol research and documentation.pdf](Old/Arves Version/GameSpy protocol research and documentation.pdf)
- [Old/Complete gamespy protocol.txt](Old/Complete gamespy protocol.txt)

</details>



The Server Browser (SB) protocol is the primary mechanism used by GameSpy clients to discover, filter, and retrieve lists of active game servers. It operates over TCP on port 28910 (typically `ms<index>.gamespy.com`) and acts as a query interface for the data collected by the Query & Reporting (QR2) service.

## Protocol Architecture

The SB protocol follows a request-response model where the client submits a structured `SERVER_LIST_REQUEST` and the server responds with an encrypted stream containing server metadata.

### System Data Flow
The following diagram illustrates the interaction between the Client, the SB server, and the QR2 database.

**Diagram: Server Browser Data Flow**
```mermaid
sequenceDiagram
    participant C as Client (SB SDK)
    participant SB as SB Server (ms.gamespy.com)
    participant QR as QR2 Master Database

    C->>SB: TCP Connection (Port 28910)
    C->>SB: SERVER_LIST_REQUEST (Binary Header + Filter + Field List)
    SB->>QR: Query Servers (gamename, filter)
    QR-->>SB: Server Data (IP, Port, Keys)
    SB-->>C: Response Header (Fixed 6-byte)
    SB-->>C: Encrypted Payload (Key List + Server Data)
    C->>C: Decrypt using GOA/QR1 (Secret Key)
```
Sources: [GameSpy Research/Research On GameSpy Protocol.tex:65-108](), [GameSpy Research/Research On GameSpy Protocol.tex:139-143]()

## Request Structure: SERVER_LIST_REQUEST

A request to the SB server is a binary packet containing the game identifier, protocol version, and the specific fields the client wishes to retrieve.

| Field | Type | Description |
| :--- | :--- | :--- |
| Protocol Version | Byte | Typically `0x01` for standard SB requests. |
| Encoding Version | Byte | `0x03` for modern GameSpy games. |
| Game ID | Int32 | The unique ID assigned to the game. |
| Query Gamename | String | The `gamename` to search for. |
| Filter | String | SQL-like string (e.g., `hostname like '%Retro%'`). |
| Field List | String | Backslash-delimited list of keys to return (e.g., `\hostname\mapname\`). |
| Options | Int32 | Bitmask for request behavior (e.g., Push Keys, LAN search). |

Sources: [Old/Complete gamespy protocol.txt:207-213](), [GameSpy Research/Research On GameSpy Protocol.tex:185-196]()

## Response Format and Encryption

The SB server responds with a fixed 6-byte header followed by an encrypted payload.

### Fixed Header
The header contains the public IP of the requesting client as seen by the server.
* **Client IP (4 bytes):** The WAN IP of the client.
* **Server Count (2 bytes):** Number of servers returned in the list.

### GOA/QR1 Encryption
The payload is encrypted using a proprietary XOR-based stream cipher (often referred to as GOA or QR1). The encryption key is derived from the game's `secretKey` combined with a challenge provided during the handshake.

Sources: [GameSpy Research/Research On GameSpy Protocol.tex:242-260](), [GameSpy Research/Research On GameSpy Protocol.tex:323-338]()

## Server Data Organization

The encrypted payload is divided into two main sections: the Key List and the Server Data blocks.

### 1. Key List
Before the server list, the response includes a list of all keys that will be provided for each server. This optimizes the stream by allowing the server to send values in a fixed order without repeating the key names.

### 2. Server Data Flags
Each server entry begins with a flag byte determining the presence of specific data fields:
* **0x01:** Private IP/Port included (for NAT traversal).
* **0x02:** ICMP IP included (for pinging via ICMP instead of UDP).
* **0x04:** Non-standard Port.
* **0x08:** Keys included (standard key-value data).

### 3. Unique Value List
To further compress data, the protocol uses a "Unique Value List." If multiple servers share the same value for a key (e.g., the same `mapname`), the value is sent once in a header list, and subsequent server entries refer to it by an index.

Sources: [Old/Complete gamespy protocol.txt:230-240](), [GameSpy Research/Research On GameSpy Protocol.tex:216-220]()

## AdHoc Data Types

The SB protocol supports several specialized messages for real-time updates and maintenance:

| Message Type | Purpose |
| :--- | :--- |
| **Push Keys** | Server pushes updated keys to the client without a new request. |
| **Server Message** | A message from the master server (MOTD). |
| **Keepalive** | TCP heartbeat to prevent connection timeout. |
| **Delete Server** | Instructs the client to remove a server from its local cache. |
| **Maploop** | Updates the current map rotation for a specific server. |
| **PlayerSearch** | Specialized query for finding a specific profile ID across all servers. |

Sources: [GameSpy Research/Research On GameSpy Protocol.tex:163-173](), [Old/Complete gamespy protocol.txt:63-72]()

## LAN Discovery and ICMP Support

### LAN Discovery (QR2 Echo)
For local network discovery, the SB SDK utilizes UDP broadcasts. The client sends a QR2 Echo request to the broadcast address. Local servers running the QR2 module respond with their heartbeat data, which the SB SDK parses and presents identically to WAN servers.

### ICMP Socket Support
The SB SDK can be configured to use ICMP for pings. This is used when the `Server Info` flag `0x02` is set. The client sends an ICMP Echo Request to the `ICMP IP` provided in the server data to calculate latency, bypassing the need for a dedicated UDP query port for pings.

Sources: [GameSpy Research/Research On GameSpy Protocol.tex:136-137](), [Old/Complete gamespy protocol.txt:129-141]()

## Code Entity Mapping

The following diagram maps protocol concepts to the SDK modules and functions typically responsible for them.

**Diagram: SDK Entity Mapping**
```mermaid
graph TD
    subgraph "Server Browser SDK (Client Side)"
        A["ServerBrowserUpdate"] --> B["SBServerListRequest"]
        B --> C["GOA_Decrypt"]
        D["Public IP / Header"] --> E["SBServer"]
        F["Key List"] --> E
    end

    subgraph "Backend Entities"
        G["ms.gamespy.com:28910"] -- "TCP Stream" --> A
        H["QR2 Master DB"] -- "Server Data" --> G
    end

    subgraph "LAN Discovery"
        I["QR2 Echo Broadcast"] -- "UDP 27900" --> J["Local Server"]
    end
```
Sources: [GameSpy Research/Research On GameSpy Protocol.tex:28-46](), [GameSpy Research/Research On GameSpy Protocol.tex:48-61]()

---

# Page: NAT Negotiation (NatNeg)

# NAT Negotiation (NatNeg)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GameSpy Research/Research On GameSpy Protocol.tex](GameSpy Research/Research On GameSpy Protocol.tex)
- [Old/Arves Version/GameSpy protocol research and documentation.pdf](Old/Arves Version/GameSpy protocol research and documentation.pdf)
- [Old/Complete gamespy protocol.txt](Old/Complete gamespy protocol.txt)

</details>



The **NAT Negotiation (NatNeg)** protocol is a UDP-based service designed to facilitate peer-to-peer (P2P) connectivity between clients residing behind Network Address Translation (NAT) devices. By utilizing a three-stage communication process involving central servers, NatNeg allows clients to determine their NAT characteristics and perform UDP hole-punching to establish direct connections for gameplay or data transfer [Old/Complete gamespy protocol.txt:129-141]().

## Protocol Overview

NatNeg operates on three specific servers: `natneg1.gamespy.com`, `natneg2.gamespy.com`, and `natneg3.gamespy.com` [Old/Complete gamespy protocol.txt:123-125](). All communication occurs over **UDP port 27901** [Old/Complete gamespy protocol.txt:127]().

The protocol relies on a shared binary header that includes a 6-byte "magic" sequence and a cookie-based matching system to pair two clients (Client 0 and Client 1) who wish to connect [Old/Complete gamespy protocol.txt:176-181]().

### Core Packet Structure
Every NatNeg packet begins with a `BASEPACKET` header, followed by a specific payload depending on the `packettype`.

| Offset | Field | Type | Description |
| :--- | :--- | :--- | :--- |
| 0 | `magic` | `byte[6]` | Fixed sequence: `0xFD 0xFC 0x1E 0x66 0x6A 0xB2` |
| 6 | `version` | `byte` | Protocol version (typically `0x03`) |
| 7 | `packettype` | `byte` | Identifies the payload (Init, Connect, Report, etc.) |
| 8 | `cookie` | `int32` | A unique ID used to match two peers |

For a full breakdown of the binary structures and size constants, see the **[NatNeg Packet Reference](#5.1)**.

Sources: [Old/Complete gamespy protocol.txt:174-194]()

## The Negotiation Lifecycle

The NatNeg process is divided into three primary stages that move a client from initial NAT detection to a successful P2P connection.

### 1. Natify (NAT Detection)
The client sends an `InitPacket` (type `0x12`) to the NatNeg servers to determine its external reachability. This stage is crucial for identifying if the client is behind a firewall or a specific type of NAT [Old/Complete gamespy protocol.txt:196-200]().

### 2. Address Check / ERT
The **External Reachability Test (ERT)** uses multiple NatNeg servers to observe how the client's NAT maps internal ports to external ones. By comparing the source IP/port seen by `natneg1` vs `natneg2`, the SDK can determine the `NatMappingScheme` (e.g., Constant, Incremental, or Symmetric) [Old/Complete gamespy protocol.txt:201-205]().

For detailed logic on how NAT types are derived from these tests, see **[External Reachability Test (ERT) and NAT Type Detection](#5.2)**.

### 3. Connection (Hole Punching)
Once the server has gathered information from both peers (matched by the same `cookie`), it sends `ConnectPacket` payloads to both clients. These packets contain the `remoteIP` and `remotePort` of the intended peer [Old/Complete gamespy protocol.txt:165-172](). The clients then begin sending UDP packets directly to each other to "punch" a hole through their respective NATs.

## System Architecture

The following diagram illustrates how the `NatNegPacket` structure facilitates communication between the `Client` SDK and the `NatNeg Server` entities.

### NatNeg Entity Mapping
```mermaid
graph TD
    subgraph "Client SDK Space"
        A["NatNegPacket (Base)"] -- "contains" --> B["InitPacket"]
        A -- "contains" --> C["ConnectPacket"]
        A -- "contains" --> D["ReportPacket"]
    end

    subgraph "Server Space (natneg1/2/3)"
        S["NatNeg Server"]
        M["Cookie Matcher"]
    end

    B -- "packettype 0x12" --> S
    S -- "detects NAT" --> D
    D -- "negResult" --> S
    S -- "sends peer info" --> C
    C -- "remoteIP/Port" --> A
```
Sources: [Old/Complete gamespy protocol.txt:145-190]()

## Negotiation Sequence
This diagram depicts the high-level flow between two clients and the NatNeg infrastructure.

### P2P Negotiation Flow
```mermaid
sequenceDiagram
    participant C0 as Client 0
    participant S as NatNeg Server
    participant C1 as Client 1

    Note over C0, S: Stage 1: Natify / ERT
    C0->>S: InitPacket (Cookie X, PortType 1)
    S-->>C0: ReportPacket (NAT Type Detected)

    Note over C0, C1: Stage 2: Peer Matching
    C0->>S: InitPacket (Cookie X, ClientIndex 0)
    C1->>S: InitPacket (Cookie X, ClientIndex 1)

    Note over S: Server matches Cookie X

    S->>C0: ConnectPacket (C1's Public IP/Port)
    S->>C1: ConnectPacket (C0's Public IP/Port)

    Note over C0, C1: Stage 3: Hole Punching
    C0->>C1: UDP Probe
    C1->>C0: UDP Probe
    C0-->>C1: P2P Connection Established
```
Sources: [Old/Complete gamespy protocol.txt:129-141](), [Old/Complete gamespy protocol.txt:196-205]()

## Child Pages
- **[NatNeg Packet Reference](#5.1)**: Byte-level definitions for `InitPacket`, `ConnectPacket`, and `ReportPacket`.
- **[External Reachability Test (ERT) and NAT Type Detection](#5.2)**: Detailed explanation of the NAT mapping detection algorithm and server-side logic.

---

# Page: NatNeg Packet Reference

# NatNeg Packet Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GameSpy Research/Research On GameSpy Protocol.tex](GameSpy Research/Research On GameSpy Protocol.tex)
- [Old/Complete gamespy protocol.txt](Old/Complete gamespy protocol.txt)

</details>



The NAT Negotiation (NatNeg) protocol is a UDP-based service used to facilitate peer-to-peer connections between clients behind different NAT (Network Address Translation) configurations. This page provides a byte-level reference for the packets used during the discovery, address mapping, and connection phases.

## Base Packet Header

All NatNeg packets share a common 12-byte header. This header is used by the NatNeg servers (`natneg1.gamespy.com`, `natneg2.gamespy.com`, and `natneg3.gamespy.com`) to identify the protocol version, the type of operation being performed, and to track specific negotiation sessions via a cookie.

| Offset | Size | Field | Description |
| :--- | :--- | :--- | :--- |
| 0 | 6 | `magic` | Fixed magic bytes: `0xFD 0xFC 0x1E 0x66 0x6A 0xB2` [Old/Complete gamespy protocol.txt:193-193]() |
| 6 | 1 | `version` | Protocol version (typically `0x03`) [Old/Complete gamespy protocol.txt:194-194]() |
| 7 | 1 | `packettype` | The type of NatNeg packet (e.g., Init, Connect, Report) [Old/Complete gamespy protocol.txt:180-180]() |
| 8 | 4 | `cookie` | A unique integer (Network Byte Order) identifying the session [Old/Complete gamespy protocol.txt:181-181]() |

### Packet Size Constants
*   **BASEPACKET_SIZE**: 12 bytes [Old/Complete gamespy protocol.txt:174-174]()
*   **INITPACKET_SIZE**: 21 bytes (Base + 9) [Old/Complete gamespy protocol.txt:145-152]()
*   **CONNECTPACKET_SIZE**: 20 bytes (Base + 8) [Old/Complete gamespy protocol.txt:165-165]()
*   **REPORTPACKET_SIZE**: 73 bytes (Base + 61) [Old/Complete gamespy protocol.txt:154-154]()

**Sources:** [Old/Complete gamespy protocol.txt:145-194]()

## InitPacket (Type 0x00 / 0x12)

The `InitPacket` is used during the initial "Natify" phase and for address mapping checks. It allows the client to share its internal network configuration with the NatNeg server.

### Field Definitions
| Field | Size | Description |
| :--- | :--- | :--- |
| `porttype` | 1 byte | Indicates which server is being addressed (1 for natneg1, 2 for natneg2, 3 for natneg3) [Old/Complete gamespy protocol.txt:199-199]() |
| `clientindex` | 1 byte | Used to distinguish between the host (0) and the connecting peer (1) [Old/Complete gamespy protocol.txt:148-148]() |
| `usegameport` | 1 byte | Boolean indicating if the client is using the same port for NatNeg as the game itself [Old/Complete gamespy protocol.txt:149-149]() |
| `localip` | 4 bytes | The private/internal IP address of the client (Network Byte Order) [Old/Complete gamespy protocol.txt:150-150]() |
| `localport` | 2 bytes | The private/internal port the client is listening on (Network Byte Order) [Old/Complete gamespy protocol.txt:151-151]() |

**Sources:** [Old/Complete gamespy protocol.txt:145-152](), [Old/Complete gamespy protocol.txt:199-199]()

## ConnectPacket (Type 0x05)

The `ConnectPacket` is sent by the NatNeg server to the clients once a match has been made via the `cookie`. It provides the public IP and port of the remote peer to facilitate UDP hole punching.

### Field Definitions
| Field | Size | Description |
| :--- | :--- | :--- |
| `remoteIP` | 4 bytes | The public/external IP address of the peer [Old/Complete gamespy protocol.txt:168-168]() |
| `remotePort` | 2 bytes | The public/external port of the peer [Old/Complete gamespy protocol.txt:169-169]() |
| `gotyourdata` | 1 byte | A flag indicating the server has received the client's initialization data [Old/Complete gamespy protocol.txt:170-170]() |
| `finished` | 1 byte | Indicates the negotiation for this specific peer is complete [Old/Complete gamespy protocol.txt:171-171]() |

**Sources:** [Old/Complete gamespy protocol.txt:165-172]()

## ReportPacket (Type 0x0D)

The `ReportPacket` is sent by the client to the NatNeg server after the negotiation attempt. It contains the results of the NAT type detection and the success/failure of the connection.

### Field Definitions
| Field | Size | Description |
| :--- | :--- | :--- |
| `porttype` | 1 byte | As defined in `InitPacket` [Old/Complete gamespy protocol.txt:157-157]() |
| `clientindex` | 1 byte | As defined in `InitPacket` [Old/Complete gamespy protocol.txt:158-158]() |
| `negResult` | 1 byte | The result of the negotiation (success/failure code) [Old/Complete gamespy protocol.txt:159-159]() |
| `natType` | 4 bytes | Enum representing the detected NAT type (e.g., Symmetric, Port Restricted) [Old/Complete gamespy protocol.txt:160-160]() |
| `natMappingScheme` | 4 bytes | Enum representing the mapping behavior of the NAT [Old/Complete gamespy protocol.txt:161-161]() |
| `gamename` | 50 bytes | Null-terminated string identifying the game [Old/Complete gamespy protocol.txt:162-162]() |

**Sources:** [Old/Complete gamespy protocol.txt:154-163]()

## Data Flow and Logic

The NatNeg process relies on the server acting as a coordinator to exchange public-facing endpoint information that clients cannot discover themselves.

### Entity Association Diagram
This diagram maps the packet structures defined in the research to the functional roles they play in the `NatNeg` protocol lifecycle.

```mermaid
graph TD
    subgraph "Packet Definitions"
        NNP["_NatNegPacket Header"]
        IP["InitPacket (Type 0x12/0x00)"]
        CP["ConnectPacket (Type 0x05)"]
        RP["ReportPacket (Type 0x0D)"]
    end

    subgraph "Logic & State"
        NC["Natify / Discovery"]
        AC["Address Check / ERT"]
        HP["Hole Punching / Connect"]
        SR["Status Reporting"]
    end

    NNP --> NC
    IP --> NC
    IP --> AC
    CP --> HP
    RP --> SR

    NC -- "Uses" --> NN1["natneg1.gamespy.com"]
    AC -- "Uses" --> NN2["natneg2.gamespy.com"]
    HP -- "Matches via" --> Cookie["cookie (int)"]
```
**Sources:** [Old/Complete gamespy protocol.txt:123-141](), [Old/Complete gamespy protocol.txt:176-190]()

### Negotiation Lifecycle
The following sequence shows how the packet types are utilized by the client to move through the negotiation stages.

```mermaid
sequenceDiagram
    participant Client
    participant NN_Server as NatNeg Server
    participant Peer

    Note over Client, NN_Server: Phase 1: Natify / ERT
    Client->>NN_Server: InitPacket (magic, version, 0x12, cookie)
    NN_Server-->>Client: InitPacket (Reflected Public IP/Port)
    
    Note over Client, NN_Server: Phase 2: Peer Matching
    Client->>NN_Server: InitPacket (type 0x00, localip, localport, cookie)
    Peer->>NN_Server: InitPacket (type 0x00, localip, localport, cookie)

    Note over NN_Server: Server matches cookie
    
    NN_Server->>Client: ConnectPacket (Peer Public IP/Port)
    NN_Server->>Peer: ConnectPacket (Client Public IP/Port)

    Note over Client, Peer: Phase 3: UDP Hole Punching
    Client->>Peer: Direct UDP Data
    Peer->>Client: Direct UDP Data

    Note over Client, NN_Server: Phase 4: Reporting
    Client->>NN_Server: ReportPacket (negResult, natType, gamename)
```
**Sources:** [Old/Complete gamespy protocol.txt:129-141](), [Old/Complete gamespy protocol.txt:196-205]()

---

# Page: External Reachability Test (ERT) and NAT Type Detection

# External Reachability Test (ERT) and NAT Type Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GameSpy Research/Research On GameSpy Protocol.tex](GameSpy Research/Research On GameSpy Protocol.tex)
- [Old/Complete gamespy protocol.txt](Old/Complete gamespy protocol.txt)

</details>



The **External Reachability Test (ERT)** is a critical sub-process of the GameSpy NAT Negotiation (NatNeg) protocol. Its primary purpose is to determine the client's public-facing network characteristics—specifically the NAT type and port mapping scheme—by communicating with three geographically or logically distinct NatNeg servers. This information is essential for the SDK to decide whether a direct UDP hole-punching connection is possible between two peers.

## ERT Sub-Process Overview

The ERT process involves the client sending specific UDP packets to `natneg1.gamespy.com`, `natneg2.gamespy.com`, and `natneg3.gamespy.com` [Old/Complete gamespy protocol.txt:123-125](). By observing how these servers perceive the client's source IP and port, the SDK can deduce the behavior of the client's NAT device.

### Packet Sequence and Identification
The client initiates the test using the `NatNegPacket` structure [Old/Complete gamespy protocol.txt:176-190](). 

1.  **Natify Request (0x12):** The client sends a packet with `packettype` 0x12 to all three servers to check basic reachability [Old/Complete gamespy protocol.txt:196-199]().
2.  **Address Check (Mapping Discovery):** The client sends packets to determine if its local IP/port matches its public-facing mapping.
    *   **PortType:** Set to 1, 2, or 3 depending on which NatNeg server is being addressed [Old/Complete gamespy protocol.txt:199-199]().
    *   **Cookie:** Used to differentiate the specific mapping test:
        *   `0`: `natneg1` (Map1A) [Old/Complete gamespy protocol.txt:204-204]().
        *   `1`: `natneg2` [Old/Complete gamespy protocol.txt:204-204]().
        *   `2`: `natneg3` [Old/Complete gamespy protocol.txt:204-204]().
        *   `3`: `natneg1` second check (Map1B) [Old/Complete gamespy protocol.txt:205-205]().

### Code Entity Space: ERT Data Structures
The following diagram maps the logical ERT concepts to the specific C-style structures defined in the SDK.

**Diagram: NatNeg Packet Structure Mapping**
```mermaid
classDiagram
    class NatNegPacket {
        +unsigned char magic[6]
        +unsigned char version
        +unsigned char packettype
        +int cookie
        +union Packet
    }
    class InitPacket {
        +unsigned char porttype
        +unsigned char clientindex
        +unsigned char usegameport
        +unsigned int localip
        +unsigned short localport
    }
    class ReportPacket {
        +unsigned char porttype
        +unsigned char negResult
        +NatType natType
        +NatMappingScheme natMappingScheme
        +char gamename[50]
    }
    NatNegPacket *-- InitPacket : "Init (0x00/0x12)"
    NatNegPacket *-- ReportPacket : "Report (0x0d)"
```
Sources: [Old/Complete gamespy protocol.txt:145-190]()

## NAT Type and Mapping Scheme Detection

The results of the ERT are encapsulated in the `NatType` and `NatMappingScheme` enumerations within the `ReportPacket` [Old/Complete gamespy protocol.txt:155-163]().

### NAT Type (Reachability)
The `NatType` describes the client's ability to receive unsolicited incoming packets:
*   **Open:** The client is directly connected to the internet or has a 1:1 NAT mapping.
*   **Firewalled:** The client can send outgoing packets but cannot receive incoming packets unless a stateful entry is created.
*   **Restricted:** The NAT only allows incoming packets from IP addresses the client has previously sent packets to.

### NAT Mapping Scheme
The `NatMappingScheme` describes how the NAT device assigns public ports to internal local ports:
1.  **Consistent Port:** The NAT assigns the same public port for all outgoing connections from the same internal IP:port, regardless of the destination.
2.  **Incremental/Predictable:** The NAT assigns ports in a sequence (e.g., 3000, 3001, 3002).
3.  **Symmetric (Random):** The NAT assigns a different, unpredictable public port for every new destination IP or port.

### Detection Logic Flow
The client compares the source port seen by `natneg1` vs `natneg2`. If the ports are identical, the NAT uses a **Consistent Port** scheme, which is highly favorable for negotiation. If the ports differ, the NAT is **Symmetric**.

**Diagram: ERT Execution and Reporting Flow**
```mermaid
sequenceDiagram
    participant Client
    participant NN1 as "natneg1.gamespy.com"
    participant NN2 as "natneg2.gamespy.com"
    participant NN3 as "natneg3.gamespy.com"

    Note over Client: Start ERT (Natify)
    Client->>NN1: InitPacket (Type 0x12, PortType 1, Cookie 0)
    Client->>NN2: InitPacket (Type 0x12, PortType 2, Cookie 1)
    Client->>NN3: InitPacket (Type 0x12, PortType 3, Cookie 2)

    NN1-->>Client: Response (Public IP/Port A)
    NN2-->>Client: Response (Public IP/Port B)
    NN3-->>Client: Response (Public IP/Port C)

    Note over Client: Logic: If Port A == Port B == Port C
    Note over Client: Result: Consistent Mapping

    Note over Client: Send Result to Master
    Client->>NN1: ReportPacket (negResult, NatType, NatMappingScheme)
```
Sources: [Old/Complete gamespy protocol.txt:129-143](), [Old/Complete gamespy protocol.txt:196-205]()

## Influence on Negotiation Strategy

The derived `NatType` and `NatMappingScheme` are reported back to the NatNeg server using a `ReportPacket` [Old/Complete gamespy protocol.txt:155-163](). This information is critical for the `Connect` phase:

1.  **Direct Connection:** If both peers have `NatType_Open`, the server simply exchanges their public IP/ports for a direct connection.
2.  **Hole Punching:** If one or both peers are behind a NAT with `Consistent Port` mapping, the server coordinates a simultaneous UDP burst to open the firewall "holes."
3.  **Negotiation Failure:** If both peers have `Symmetric` NATs, standard hole-punching usually fails because the port used to talk to the NatNeg server will not be the same port used to talk to the peer. In these cases, the `negResult` field in the `ReportPacket` will indicate a failure or the need for a proxy/relay [Old/Complete gamespy protocol.txt:159-159]().

### ReportPacket Data Fields
| Field | Type | Description |
| :--- | :--- | :--- |
| `negResult` | `unsigned char` | The outcome of the NAT detection process. |
| `natType` | `NatType` | Enum representing the firewall behavior (Open, Restricted, etc). |
| `natMappingScheme` | `NatMappingScheme` | Enum representing how ports are allocated (Consistent, Symmetric). |
| `gamename` | `char[50]` | The identifier of the game performing the test [Old/Complete gamespy protocol.txt:162-162](). |

Sources: [Old/Complete gamespy protocol.txt:155-163](), [Old/Complete gamespy protocol.txt:129-141]()

---

# Page: Stats, Tracking, and Persistent Data

# Stats, Tracking, and Persistent Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [GameSpy Research/Research On GameSpy Protocol.tex](GameSpy Research/Research On GameSpy Protocol.tex)
- [Old/Complete gamespy protocol.txt](Old/Complete gamespy protocol.txt)
- [SOAP data/crysis2_soap_structure.txt](SOAP data/crysis2_soap_structure.txt)
- [SOAP data/saketest_soap_structure.txt](SOAP data/saketest_soap_structure.txt)

</details>



This section provides an overview of the GameSpy back-end services responsible for long-term player progression, match result logging, and software maintenance. These services allow developers to store everything from simple XP values to complex match snapshots and binary configuration files.

## Overview of Data Services

GameSpy provides three distinct avenues for managing persistent data and tracking player activity, each catering to different architectural needs:

1.  **GSTATS (Game Stats and Tracking):** A legacy TCP-based service primarily used for match snapshots and "Persistent Storage" (PS). It uses a custom XOR-encrypted protocol for reporting match results and managing player attributes like rank and experience [GameSpy Research/Research On GameSpy Protocol.tex:168-168]().
2.  **Sake:** A modern SOAP-based web service (HTTP) that replaced the older GSTATS persistent data commands. It provides a structured, table-based storage system for arbitrary game data [GameSpy Research/Research On GameSpy Protocol.tex:42-42]().
3.  **Patching and Tracking:** A set of HTTP-based utility services used for version checking, Message of the Day (MOTD) delivery, and basic user activity tracking [GameSpy Research/Research On GameSpy Protocol.tex:39-39]().

### Service Interaction Flow

The following diagram illustrates how a client interacts with these services during a typical session.

**Data Service Access Flow**
```mermaid
graph TD
    subgraph "Client Entity Space"
        Client["Client SDK"]
    end

    subgraph "Service Entity Space"
        GSTATS["GSTATS (TCP 29920)"]
        Sake["Sake (HTTP SOAP)"]
        Patch["Patching/MOTD (HTTP)"]
    end

    Client -- "1. Version Check" --> Patch
    Client -- "2. Retrieve Stats" --> Sake
    Client -- "3. Match Results" --> GSTATS
    Client -- "4. Update Progress" --> Sake
```
Sources: [GameSpy Research/Research On GameSpy Protocol.tex:65-108](), [GameSpy Research/Research On GameSpy Protocol.tex:144-152]()

---

## GSTATS – Game Statistics and Tracking

GSTATS is the traditional engine for match reporting. It operates on a snapshot model where the game server or client sends updates during a match (`updgame`) and a final summary at the end (`endgame`). It also manages "Persistent Data" (PD) through specific commands for games that do not use the newer Sake service.

*   **Protocol:** TCP-based, typically on port 29920.
*   **Security:** Utilizes **Enctype 1** (XOR-based) encryption and a challenge-response handshake involving `CRC32` and the `secretKey` [GameSpy Research/Research On GameSpy Protocol.tex:181-182]().
*   **Data Types:** Supports four distinct persistent data scopes: `pd_private_ro`, `pd_private_rw`, `pd_public_ro`, and `pd_public_rw`.

For the full specification of the GSTATS protocol, encryption, and snapshot commands, see **[GSTATS – Game Statistics and Tracking](#6.1)**.

Sources: [GameSpy Research/Research On GameSpy Protocol.tex:55-55](), [GameSpy Research/Research On GameSpy Protocol.tex:168-168]()

---

## Sake – SOAP Persistent Storage Service

Sake is the modern replacement for GSTATS' persistent data features. It is implemented as a SOAP 1.1 web service, allowing for more complex queries and structured data management. Games like *Crysis 2* use Sake to manage dedicated server statistics and player profiles [SOAP data/crysis2_soap_structure.txt:104-106]().

*   **Interface:** SOAP over HTTP POST.
*   **Operations:** Supports standard CRUD operations including `CreateRecord`, `GetMyRecords`, `SearchForRecords`, and `RateRecord` [SOAP data/saketest_soap_structure.txt:16-16](), [SOAP data/saketest_soap_structure.txt:67-67]().
*   **Authentication:** Requires a `gameid`, `secretKey`, and a `loginTicket` (obtained via GPCM) for every request [SOAP data/saketest_soap_structure.txt:34-42]().

For details on SOAP actions, record field types, and the Sake database model, see **[Sake – SOAP Persistent Storage Service](#6.2)**.

Sources: [SOAP data/saketest_soap_structure.txt:1-167](), [SOAP data/crysis2_soap_structure.txt:71-137]()

---

## Patching and Tracking

These are auxiliary HTTP services designed to keep the game client updated and provide the developer with telemetry on active users.

*   **Version Checking:** The client sends its current version to `vercheck.asp` to receive information about newer builds and FilePlanet download URLs.
*   **Tracking:** Basic telemetry (e.g., MAC address, user ID) is sent to `motd.asp` to track unique users and retrieve the "Message of the Day".
*   **Implementation:** These services are typically consumed using the **GHTTP SDK** module.

For the HTTP request structures and FilePlanet integration details, see **[Patching, Tracking, and FilePlanet Integration](#6.3)**.

Sources: [GameSpy Research/Research On GameSpy Protocol.tex:39-39](), [GameSpy Research/Research On GameSpy Protocol.tex:122-122]()

---

## Code Entity Mapping

The following diagram maps the high-level services to the specific identifiers and endpoints found within the codebase and network captures.

**System to Code Entity Mapping**
```mermaid
graph LR
    subgraph "SDK Modules"
        SDK_GSTATS["GStats SDK"]
        SDK_SAKE["SAKE SDK"]
        SDK_GHTTP["GHTTP SDK"]
    end

    subgraph "Network Entities"
        GSTATS_TCP["gamestats.gamespy.com"]
        SAKE_SOAP["sake.gamespy.net"]
        MOTD_ASP["motd.gamespy.com/vercheck.asp"]
    end

    subgraph "Functions/Commands"
        NEWGAME["\newgame\"]
        GETPD["\getpd\"]
        LOGIN_UNICK["ns1:LoginUniqueNick"]
        SEARCH_REC["ns1:SearchForRecords"]
    end

    SDK_GSTATS --> GSTATS_TCP
    GSTATS_TCP --> NEWGAME
    GSTATS_TCP --> GETPD
    
    SDK_SAKE --> SAKE_SOAP
    SAKE_SOAP --> LOGIN_UNICK
    SAKE_SOAP --> SEARCH_REC

    SDK_GHTTP --> MOTD_ASP
```
Sources: [GameSpy Research/Research On GameSpy Protocol.tex:181-182](), [SOAP data/saketest_soap_structure.txt:16-16](), [SOAP data/crysis2_soap_structure.txt:33-33](), [SOAP data/crysis2_soap_structure.txt:71-79]()

---

# Page: GSTATS – Game Statistics and Tracking

# GSTATS – Game Statistics and Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GameSpy Research/Research On GameSpy Protocol.tex](GameSpy Research/Research On GameSpy Protocol.tex)
- [Old/Arves Version/GameSpy protocol research and documentation.pdf](Old/Arves Version/GameSpy protocol research and documentation.pdf)
- [Old/Complete gamespy protocol.txt](Old/Complete gamespy protocol.txt)

</details>



The **GSTATS** protocol (Game Statistics and Tracking) is a TCP-based service hosted at `gamestats.gamespy.com:29920`. It is primarily responsible for recording match results through a snapshot-based model and managing persistent player data (stats, experience, and levels) for older GameSpy-integrated titles [GameSpy Research/Research On GameSpy Protocol.tex:55-55](), [GameSpy Research/Research On GameSpy Protocol.tex:168-168]().

## Protocol Handshake and Authentication

GSTATS utilizes a challenge-response mechanism combined with a specific XOR encryption layer known as **Enctype 1**.

### Connection Sequence
1.  **Server Challenge**: Upon connection, the server sends a plain-text challenge string [Old/Complete gamespy protocol.txt:240-241]().
2.  **Client Response**: The client responds with a hashed value derived from the challenge and the game's `secretKey`.
    *   **Construction**: `MD5(Challenge + secretKey)` [Old/Complete gamespy protocol.txt:242-243]().
3.  **Encryption Initialization**: Once authenticated, the session transitions to **Enctype 1**. This involves XORing data with a key derived from the `secretKey` and the initial challenge [GameSpy Research/Research On GameSpy Protocol.tex:181-182]().

### Data Flow: Authentication
The following diagram illustrates the handshake between the client and the `GStats` server.

**GSTATS Authentication Flow**
```mermaid
sequenceDiagram
    participant C as Client (SDK)
    participant S as GStats Server

    C->>S: TCP Connect (Port 29920)
    S-->>C: \lc\1\challenge\[CHALLENGE]\id\1\
    Note over C: Generate Response: MD5(CHALLENGE + secretKey)
    C->>S: \auth\\gamename\[NAME]\res\[MD5_HASH]\
    S-->>C: \lc\2\sesskey\[SESSION_ID]\proof\[PROOF]\
    Note over C,S: Session encrypted via Enctype 1 XOR
```
*Sources: [Old/Complete gamespy protocol.txt:40-45](), [Old/Complete gamespy protocol.txt:103-112](), [GameSpy Research/Research On GameSpy Protocol.tex:168-168]()*

---

## The Snapshot Model

GSTATS operates on a "Snapshot" model for match tracking. Instead of streaming every event, the game sends state updates at specific intervals.

| Command | Description |
| :--- | :--- |
| `newgame` | Initializes a new match session on the server. Generates a unique `gameid`. |
| `updgame` | Sends an intermediate snapshot of the current match state (scores, player list). |
| `endgame` | Finalizes the match. The server processes this snapshot to update permanent rankings. |

### Player Authentication within Snapshots
Players are identified within a match using their `profileid` and `cdkey`. The server validates these against the CD-Key replica database to prevent stat padding via spoofed identities [GameSpy Research/Research On GameSpy Protocol.tex:171-172]().

---

## Persistent Data (PD) Management

GSTATS provides commands to retrieve and modify persistent player attributes. Data is categorized into four visibility and permission types:

| Type | Name | Description |
| :--- | :--- | :--- |
| **0** | `pd_private_ro` | Private, Read-Only: Only the server can modify; only the owner can view. |
| **1** | `pd_private_rw` | Private, Read/Write: Owner can read and write (e.g., custom settings). |
| **2** | `pd_public_ro` | Public, Read-Only: Anyone can view; only the server can modify (e.g., Rank). |
| **3** | `pd_public_rw` | Public, Read/Write: Anyone can view; owner can modify. |

### Commands
*   **getpd**: Retrieves data for a specific `profileid`.
*   **setpd**: Updates data fields. The server enforces permissions based on the PD Type.

*Sources: [Old/Complete gamespy protocol.txt:16-18](), [GameSpy Research/Research On GameSpy Protocol.tex:168-168]()*

---

## Statistics File Binary Format

When the SDK saves stats locally or prepares them for transmission, it uses a specific binary structure to ensure integrity.

### Header and Encryption
The file length in the header is obfuscated using a bitwise XOR with the constant `0x70F33A5F`.

### Structure
| Offset | Type | Description |
| :--- | :--- | :--- |
| 0x00 | `uint32` | **CRC32**: Checksum of the data payload. |
| 0x04 | `uint32` | **Obfuscated Length**: `ActualLength ^ 0x70F33A5F`. |
| 0x08 | `byte[]` | **Payload**: The actual game statistics data. |

---

## Code Entity Mapping

This diagram bridges the protocol concepts to the underlying SDK implementation structures.

**GSTATS Entity Mapping**
```mermaid
classDiagram
    class GStats_Module {
        +NewGame()
        +UpdateGame()
        +EndGame()
        +SetPD()
        +GetPD()
    }

    class Protocol_Commands {
        +string NEW_GAME_STR : "newgame"
        +string UPD_GAME_STR : "updgame"
        +string SET_PD_STR : "setpd"
    }

    class Encryption_Enctype1 {
        +XOR_Key : secretKey + challenge
        +EncodeString(data)
    }

    class PersistentData_Types {
        +int PD_PRIVATE_RO : 0
        +int PD_PRIVATE_RW : 1
        +int PD_PUBLIC_RO : 2
        +int PD_PUBLIC_RW : 3
    }

    GStats_Module --> Protocol_Commands : sends
    GStats_Module --> Encryption_Enctype1 : secures
    GStats_Module --> PersistentData_Types : categorizes
```
*Sources: [GameSpy Research/Research On GameSpy Protocol.tex:28-34](), [GameSpy Research/Research On GameSpy Protocol.tex:181-182](), [Old/Complete gamespy protocol.txt:20-31]()*

## Data Flow: Persistent Data Retrieval
The following sequence demonstrates how a client fetches player experience points using the `getpd` command.

**Persistent Data Request**
```mermaid
sequenceDiagram
    participant C as Client
    participant S as GStats Server
    participant DB as Profile DB

    Note over C: Session Authenticated (Enctype 1 Active)
    C->>S: \getpd\\pid\[PROFILE_ID]\keys\exp,level,rank\
    S->>DB: Query keys for ProfileID
    DB-->>S: exp=5000, level=10, rank=1
    S-->>C: \getpd\\pid\[PROFILE_ID]\exp\5000\level\10\rank\1\final\
```
*Sources: [Old/Complete gamespy protocol.txt:35-35](), [GameSpy Research/Research On GameSpy Protocol.tex:168-168]()*

---

# Page: Sake – SOAP Persistent Storage Service

# Sake – SOAP Persistent Storage Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Official Docs/Dedicated Server Document/Crysis2 Multiplayer documentation.pdf](Official Docs/Dedicated Server Document/Crysis2 Multiplayer documentation.pdf)
- [SOAP data/crysis2_soap_structure.txt](SOAP data/crysis2_soap_structure.txt)
- [SOAP data/saketest_soap_structure.txt](SOAP data/saketest_soap_structure.txt)

</details>



The Sake service is GameSpy's second-generation persistent storage system, designed to replace or augment the older GSTATS system with a more flexible, table-based schema. Unlike the custom binary protocols used in GPCM or GSTATS, Sake utilizes **SOAP 1.1** (Simple Object Access Protocol) over **HTTP POST**, allowing for strongly-typed data structures, complex filtering, and granular record management.

## 1. Protocol Architecture

Sake operates as a stateless web service. Clients communicate with a specific subdomain (typically `gamename.sake.gamespy.com`) using standard HTTP/1.1 POST requests.

### 1.1. Endpoint and Routing
All operations are sent to the root path `/` of the Sake host [SOAP data/saketest_soap_structure.txt:2-8](). Routing to specific functions is handled via the `SOAPAction` HTTP header, which follows the format `http://gamespy.net/sake/<MethodName>` [SOAP data/saketest_soap_structure.txt:16]().

### 1.2. Authentication Context
Every Sake request must include an authentication block within the SOAP body to verify the client's identity and permissions. This block consists of:
*   **gameid**: The unique integer identifier for the title [SOAP data/saketest_soap_structure.txt:34-36]().
*   **secretKey**: The game's private key used for HMAC/MD5 calculations in other SDKs [SOAP data/saketest_soap_structure.txt:37-39]().
*   **loginTicket**: A session token obtained via the `LoginUniqueNick` or `LoginTicket` methods from the Authentication service [SOAP data/saketest_soap_structure.txt:40-42]().

### 1.3. Data Flow Diagram
The following diagram illustrates the interaction between a GameSpy client and the Sake backend.

**Sake Request/Response Flow**
```mermaid
sequenceDiagram
    participant C as Game Client
    participant H as Sake HTTP Endpoint
    participant DB as Sake Database

    Note over C: Prepare SOAP Envelope
    C->>H: POST / (SOAPAction: GetMyRecords)
    Note right of H: Validate gameid & loginTicket
    H->>DB: SQL SELECT where ownerid = profileid
    DB-->>H: Result Set
    H-->>C: 200 OK (SOAP XML Response)
```
**Sources:** [SOAP data/saketest_soap_structure.txt:2-48](), [SOAP data/crysis2_soap_structure.txt:94-137]()

---

## 2. Core Operations (CRUD)

Sake provides a full suite of Create, Read, Update, and Delete operations. Data is organized into **Tables** and **Fields** (columns), which are defined server-side per game.

### 2.1. Record Retrieval Methods
Sake offers multiple ways to query data depending on the use case:

| Method | Purpose | Key Parameters |
| :--- | :--- | :--- |
| `GetMyRecords` | Retrieves records owned by the authenticated profile. | `tableid`, `fields` |
| `GetSpecificRecords` | Retrieves specific records by their unique `recordid`. | `recordids` (array) |
| `SearchForRecords` | Advanced filtering and sorting across the table. | `filter`, `sort`, `offset`, `max` |
| `GetRandomRecords` | Retrieves a random sampling of records. | `max`, `fields` |

### 2.2. Search and Filtering
The `SearchForRecords` method uses a SQL-like syntax for its `filter` parameter. For example, Crysis 2 uses `PROFILE = 5` to filter stats for a specific profile [SOAP data/crysis2_soap_structure.txt:107-109]().
*   **Sort**: Determines the order (e.g., `recordid`) [SOAP data/crysis2_soap_structure.txt:110-112]().
*   **Pagination**: Managed via `offset` and `max` fields [SOAP data/crysis2_soap_structure.txt:113-118]().

### 2.3. Record Modification
*   **CreateRecord**: Inserts a new row. The server automatically assigns a `recordid` and `ownerid`.
*   **UpdateRecord**: Modifies existing fields in a record. Requires the `recordid`.
*   **DeleteRecord**: Removes a record. Usually restricted to the record owner.
*   **RateRecord**: A specialized method for social features, allowing users to submit a numerical `rating` (e.g., 1-5 stars) for a specific `recordid` [SOAP data/saketest_soap_structure.txt:84-103]().

**Sources:** [SOAP data/saketest_soap_structure.txt:67-167](), [SOAP data/crysis2_soap_structure.txt:94-135]()

---

## 3. Data Types and Field Structure

Sake is strongly typed. When requesting fields, the client specifies the field names as strings [SOAP data/saketest_soap_structure.txt:157-164](). The server returns values wrapped in type-specific XML tags.

### 3.1. Field Value Mapping
The following code-to-system mapping shows how Sake types are represented in the SOAP XML:

**Sake Type Mapping**
```mermaid
graph TD
    subgraph "SOAP XML Entity"
        XML_Int["<ns1:int>"]
        XML_String["<ns1:string>"]
        XML_Float["<ns1:float>"]
        XML_Binary["<ns1:base64>"]
    end

    subgraph "Code/Logic Entity"
        RecordField["RecordField Value"]
        SakeInt["int (32-bit)"]
        SakeStr["ascii/unicode string"]
        SakeFlt["float (32-bit)"]
        SakeBin["binary blob"]
    end

    RecordField --> SakeInt
    RecordField --> SakeStr
    RecordField --> SakeFlt
    RecordField --> SakeBin

    SakeInt -.-> XML_Int
    SakeStr -.-> XML_String
    SakeFlt -.-> XML_Float
    SakeBin -.-> XML_Binary
```
**Sources:** [SOAP data/saketest_soap_structure.txt:157-164](), [SOAP data/crysis2_soap_structure.txt:127-134]()

---

## 4. Real-World Example: Crysis 2

Crysis 2 (GameID 3300) utilizes Sake extensively for dedicated server statistics and player persistence.

### 4.1. Authentication Flow
Before accessing Sake, the client performs a `LoginUniqueNick` request to the Capricorn authentication service [SOAP data/crysis2_soap_structure.txt:10-53]().
*   **NamespaceID**: 95 [SOAP data/crysis2_soap_structure.txt:40-42]().
*   **PartnerCode**: 95 [SOAP data/crysis2_soap_structure.txt:37-39]().

### 4.2. DEDICATEDSTATS Table
Crysis 2 queries a table named `DEDICATEDSTATS` to retrieve configuration or state data for its multiplayer matches [SOAP data/crysis2_soap_structure.txt:104-106]().
*   **Fields Requested**: `DATA` (a binary or large string blob) and `recordid` [SOAP data/crysis2_soap_structure.txt:127-134]().
*   **Filter**: `PROFILE = 5` [SOAP data/crysis2_soap_structure.txt:108]().

**Crysis 2 Sake Integration Diagram**
```mermaid
graph LR
    subgraph "Crysis 2 Client"
        Auth["LoginUniqueNick"]
        SakeSearch["SearchForRecords"]
    end

    subgraph "GameSpy Backend"
        CAP["capricorn.auth.pubsvs.rspy.cc"]
        SAKE["capricorn.sake.rspy.cc"]
    end

    Auth -- "Login Credentials" --> CAP
    CAP -- "loginTicket" --> Auth
    Auth -- "Ticket + gameid(3300)" --> SakeSearch
    SakeSearch -- "Table: DEDICATEDSTATS" --> SAKE
    SAKE -- "Record Data" --> SakeSearch
```
**Sources:** [SOAP data/crysis2_soap_structure.txt:10-143](), [Official Docs/Dedicated Server Document/Crysis2 Multiplayer documentation.pdf:6]()

---

## 5. Usage Limits and Constraints
The `GetRecordLimit` method allows clients to query the maximum number of records allowed per user for a specific table [SOAP data/saketest_soap_structure.txt:33-46](). This is used by the SDK to prevent overflow or to manage local UI state (e.g., "Save Slots Full").

**Sources:** [SOAP data/saketest_soap_structure.txt:33-46]()

---

# Page: Patching, Tracking, and FilePlanet Integration

# Patching, Tracking, and FilePlanet Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Old/Arves Version/GameSpy protocol research and documentation.pdf](Old/Arves Version/GameSpy protocol research and documentation.pdf)
- [Old/Complete gamespy protocol.txt](Old/Complete gamespy protocol.txt)

</details>



The GameSpy SDK provides a suite of HTTP-based auxiliary services to handle game maintenance and lifecycle tasks. These services include **Game Patching** for version validation, **Game Tracking** for monitoring user activity and Message of the Day (MOTD) delivery, and **FilePlanet Integration** for facilitating secure patch downloads. These services are typically implemented using the `GHTTP` SDK module, which handles the underlying HTTP/1.1 communication with GameSpy's ASP-based back-end.

### 1. Game Patching (Version Check)

The patching service allows a game client to query the GameSpy back-end to determine if a newer version of the software is available. The client sends its current version and product identifiers to `motd.gamespy.com/motd/vercheck.asp`.

#### Data Flow and Parameters
The request is a standard HTTP GET request containing several key-value pairs in the query string:

| Parameter | Description |
| :--- | :--- |
| `productid` | The unique integer ID assigned to the game by GameSpy. |
| `versionuniqueid` | A string representing the current version of the client. |
| `distid` | Distribution ID, used to identify specific retail versions or regions. |

The server responds with an ASP-generated text response. If an update is available, the response contains the following fields:

*   **newver**: The version string of the latest available update.
*   **fpfileid**: The FilePlanet file ID associated with the patch.
*   **dlurl**: A direct download URL for the patch (often pointing to FilePlanet).

#### Implementation Logic
The SDK uses the `GHTTP` module to perform this check asynchronously. The client typically initiates this during the boot sequence or when the user enters the multiplayer menu.

**Patching Workflow Diagram**
```mermaid
sequenceDiagram
    participant Client as "Game Client (GHTTP SDK)"
    participant MOTD as "motd.gamespy.com (vercheck.asp)"
    participant FP as "FilePlanet (dlfileraw.asp)"

    Client->>MOTD: GET /motd/vercheck.asp?productid=X&versionuniqueid=Y
    MOTD-->>Client: HTTP 200 (newver, fpfileid, dlurl)
    Note over Client: Compare versionuniqueid with newver
    Client->>FP: GET /dlfileraw.asp?fileid=[fpfileid]
    FP-->>Client: Redirect to Patch Binary
```
**Sources:** [Old/Arves Version/GameSpy protocol research and documentation.pdf:1-32](), [Old/Complete gamespy protocol.txt:66-69]()

---

### 2. Game Tracking and MOTD

The Tracking service (often referred to as the MOTD service) is used to track unique users and deliver a "Message of the Day" to the game client. This is handled via `motd.gamespy.com/motd/motd.asp`.

#### Request Parameters
The client provides identification metadata to the server:

*   **userid**: The GameSpy UserID of the logged-in player.
*   **uniqueid**: A unique hardware identifier, typically the MAC address or a generated GUID.
*   **gamename**: The internal GameSpy string identifier for the game.

#### Server Response
The server returns a message intended for display in the game's UI. This allows developers to communicate maintenance windows, new features, or community news directly to players. Internally, the server logs the `uniqueid` and `userid` to track active user counts and retention metrics.

**Tracking Entity Mapping**
```mermaid
classDiagram
    class GHTTP_Request {
        +String host: "motd.gamespy.com"
        +String path: "/motd/motd.asp"
        +int productid
        +String gamename
    }
    class TrackingData {
        +int userid
        +String uniqueid
    }
    class MOTD_Response {
        +String messageText
    }
    GHTTP_Request --> TrackingData : carries
    GHTTP_Request ..> MOTD_Response : retrieves
```
**Sources:** [Old/Complete gamespy protocol.txt:58-68](), [Old/Arves Version/GameSpy protocol research and documentation.pdf:1-32]()

---

### 3. FilePlanet Integration

FilePlanet integration provides a standardized way for GameSpy-enabled games to download large files (like patches or maps). The primary endpoint is `www.fileplanet.com/dlfileraw.asp`.

#### The `dlfileraw.asp` Mechanism
Instead of requiring the client to navigate a web interface, the SDK uses the `fpfileid` obtained from the version check to request a direct file stream.

1.  **Request**: The client sends the `fileid` to the `dlfileraw.asp` endpoint.
2.  **Processing**: The FilePlanet back-end validates the ID and checks for available mirrors.
3.  **Download**: The server typically responds with an HTTP 302 Redirect to a physical file mirror, which the `GHTTP` SDK follows to begin the binary download.

#### Key SDK Functions (GHTTP)
The following pseudo-code patterns represent how the SDK interacts with these services:

*   `ghttpGetFile`: Used to download the MOTD text or the version check response.
*   `ghttpSaveFile`: Used to stream the patch binary from FilePlanet directly to the local disk.

**Download Flow Diagram**
```mermaid
graph TD
    subgraph "GameSpy Back-end"
        VC["vercheck.asp"]
    end
    subgraph "FilePlanet"
        DL["dlfileraw.asp"]
        Mirror["Mirror Server (CDN)"]
    end
    
    Client["Client GHTTP SDK"] -->|1. Check Version| VC
    VC -->|2. Return fpfileid| Client
    Client -->|3. Request File| DL
    DL -->|4. HTTP 302 Redirect| Client
    Client -->|5. GET Binary| Mirror
    Mirror -->|6. File Data| Client
```
**Sources:** [Old/Arves Version/GameSpy protocol research and documentation.pdf:1-32](), [Old/Complete gamespy protocol.txt:44-69]()

---

### 4. Implementation Details

#### UniqueID Construction
The `uniqueid` parameter is critical for tracking. In many SDK implementations, this is derived from the primary network interface's MAC address, hashed or formatted as a hex string. For example, a MAC of `00:11:22:33:44:55` might be transmitted as `001122334455`.

#### PartnerID and Distribution
The `distid` (Distribution ID) allows the back-end to serve different patches based on the game's origin (e.g., Steam vs. Retail). If a `partnerid` is present in the login flow, it is often reflected in these HTTP requests to ensure the correct regional MOTD is displayed.

| Field | Source in Code | Purpose |
| :--- | :--- | :--- |
| `productid` | `GP_LOGIN` / `QR2` | Global Game Identifier |
| `userid` | `GPCM` Response | Account Identifier |
| `uniqueid` | System API (MAC) | Hardware Identifier |
| `fpfileid` | `vercheck.asp` | FilePlanet Database Key |

**Sources:** [Old/Complete gamespy protocol.txt:60-72](), [Old/Arves Version/GameSpy protocol research and documentation.pdf:1-32]()

---

# Page: Chat and Peer Services

# Chat and Peer Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [IRC protocol/RFC 2810 - Internet Relay Chat_ Architecture.pdf](IRC protocol/RFC 2810 - Internet Relay Chat_ Architecture.pdf)
- [IRC protocol/RFC 2811 - Internet Relay Chat_ Channel Management.pdf](IRC protocol/RFC 2811 - Internet Relay Chat_ Channel Management.pdf)
- [IRC protocol/RFC 2813 - Internet Relay Chat_ Server Protocol.pdf](IRC protocol/RFC 2813 - Internet Relay Chat_ Server Protocol.pdf)
- [Old/Complete gamespy protocol.txt](Old/Complete gamespy protocol.txt)

</details>



The Chat and Peer services provide the social and matchmaking backbone of the GameSpy SDK. This system is primarily composed of two layers: **PeerChat**, a customized IRC-based service for real-time messaging and lobby management, and the **Peer SDK**, a high-level client module that abstracts IRC complexities into game-centric concepts like lobbies, rooms, and player lists.

## PeerChat and IRC Protocol

PeerChat is the real-time communication service (typically hosted at `peerchat.gamespy.com`) based on the Internet Relay Chat (IRC) protocol. GameSpy utilizes the standard IRC architecture defined in **RFC 2810**, **RFC 2811**, and **RFC 2813** to manage global chat, private messaging, and game lobbies.

In the GameSpy implementation:
*   **Lobbies as Channels:** Every game lobby is represented as an IRC channel. The channel topic typically stores the lobby name or metadata.
*   **Channel Types:** GameSpy uses standard IRC channel prefixes (`#`, `&`, `!`) to define channel scope and persistence.
*   **Operator Roles:** Channel moderation and game starting privileges are mapped to IRC operator (`+o`) and voice (`+v`) statuses.
*   **Topology:** The service supports a spanning tree topology to handle nick collisions and net-splits, ensuring high availability for large player bases.

For technical details on IRC command mapping and channel management, see [PeerChat and IRC Protocol](#7.1).

### Protocol Architecture Mapping
The following diagram illustrates how the logical GameSpy Chat concepts map to the underlying IRC Server entities.

**Diagram: PeerChat to IRC Entity Mapping**
```mermaid
graph TD
    subgraph "GameSpy Logical Space"
        [Lobby] --> [Lobby_Metadata]
        [Player] --> [Player_Identity]
        [Matchmaking_Group]
    end

    subgraph "IRC Protocol Space (Code Entities)"
        [Lobby] -- "Maps to" --> [IRC_Channel]
        [Lobby_Metadata] -- "Stored in" --> [CHANNEL_TOPIC]
        [Player] -- "Maps to" --> [IRC_User]
        [Player_Identity] -- "Uses" --> [NICK/USER_Commands]
        [Matchmaking_Group] -- "Maps to" --> [IRC_Channel_Keys/Modes]
    end

    subgraph "RFC References"
        [IRC_Channel] -- "Defined by" --> [RFC_2811]
        [IRC_User] -- "Defined by" --> [RFC_2810]
        [Server_Sync] -- "Defined by" --> [RFC_2813]
    end
```
**Sources:**
*   [IRC protocol/RFC 2810 - Internet Relay Chat_ Architecture.pdf:1-303]()
*   [IRC protocol/RFC 2811 - Internet Relay Chat_ Channel Management.pdf:1-262]()
*   [IRC protocol/RFC 2813 - Internet Relay Chat_ Server Protocol.pdf:1-47]()

## Peer SDK – Lobby and Matchmaking

The **Peer SDK** is a client-side wrapper that orchestrates multiple GameSpy modules to provide a unified matchmaking experience. It hides the raw IRC string-parsing of PeerChat and integrates with the **Server Browser (SB)** and **Query & Reporting (QR2)** modules.

Key responsibilities of the Peer SDK include:
*   **Auto-Matchmaking:** Automated searching and joining of lobbies based on game-specific criteria.
*   **CD-Key Verification:** Integrating with the CD-Key SDK to ensure peers are authorized before joining a match.
*   **Ping Measurement:** Coordinating with the `gt2` (Transport) module to calculate latencies between peers in a lobby.
*   **Lobby Abstraction:** Providing a simplified API for creating, joining, and listing game rooms without manual IRC command handling.

For details on the SDK integration and module dependencies, see [Peer SDK – Lobby and Matchmaking](#7.2).

### SDK Interaction Flow
This diagram shows how the Peer SDK acts as a coordinator between the transport and discovery layers.

**Diagram: Peer SDK Module Coordination**
```mermaid
sequenceDiagram
    participant App as "Game Application"
    participant Peer as "Peer SDK (peer.lib)"
    participant Chat as "PeerChat (IRC)"
    participant SB as "Server Browser (SB)"
    participant GT2 as "Transport (gt2)"

    App->>Peer: peerCreateLobby()
    Peer->>Chat: JOIN #GSP!gamename!lobby
    Peer->>SB: Register Lobby as Game Server
    App->>Peer: peerStartMatchmaking()
    Peer->>SB: GetServerList (Filter by Room)
    Peer->>GT2: Measure Latency to Peers
    GT2-->>Peer: Ping Results
    Peer-->>App: Match Found / Lobby Ready
```
**Sources:**
*   [Old/Complete gamespy protocol.txt:65-68]() (Peer port and PeerChat identification)
*   [Old/Complete gamespy protocol.txt:95-96]() (Gamename usage in PeerChat)
*   [Old/Complete gamespy protocol.txt:130-141]() (Peer-to-peer connection logic)

## Related Services
*   **GPCM/GPSP:** Used for initial player authentication and buddy list retrieval before joining the PeerChat network.
*   **NatNeg:** Invoked by the Peer SDK to facilitate UDP hole-punching when peers attempt to transition from a lobby to a direct game connection.
*   **QR2:** Used by the Peer SDK to report lobby status to the master server list, allowing lobbies to be discoverable via the Server Browser.

---

# Page: PeerChat and IRC Protocol

# PeerChat and IRC Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [IRC protocol/RFC 2810 - Internet Relay Chat_ Architecture.pdf](IRC protocol/RFC 2810 - Internet Relay Chat_ Architecture.pdf)
- [IRC protocol/RFC 2811 - Internet Relay Chat_ Channel Management.pdf](IRC protocol/RFC 2811 - Internet Relay Chat_ Channel Management.pdf)
- [IRC protocol/RFC 2813 - Internet Relay Chat_ Server Protocol.pdf](IRC protocol/RFC 2813 - Internet Relay Chat_ Server Protocol.pdf)
- [Old/Complete gamespy protocol.txt](Old/Complete gamespy protocol.txt)

</details>



The PeerChat service (`peerchat.gamespy.com`) provides the real-time communication backbone for the GameSpy SDK, facilitating game lobbies, matchmaking coordination, and in-game chat. It is built upon the Internet Relay Chat (IRC) protocol as defined in **RFC 2810**, **RFC 2811**, and **RFC 2813**, with specific extensions to support GameSpy's metadata requirements.

## Protocol Architecture

PeerChat follows the standard IRC client-server and server-server architecture. In the GameSpy ecosystem, the IRC channel serves as the primitive for a "Game Lobby."

### Mapping to RFC Standards
PeerChat implementations are governed by the following specifications:
*   **RFC 2810 (Architecture):** Defines the spanning tree topology where servers act as nodes to minimize latency and distribute load [IRC protocol/RFC 2810 - Internet Relay Chat_ Architecture.pdf:1-303]().
*   **RFC 2811 (Channel Management):** Defines channel lifecycle and access control [IRC protocol/RFC 2811 - Internet Relay Chat_ Channel Management.pdf:1-289]().
*   **RFC 2813 (Server Protocol):** Defines the communication between servers, including nick collision handling and net-split resolution [IRC protocol/RFC 2813 - Internet Relay Chat_ Server Protocol.pdf:1-303]().

### Lobby Abstraction
GameSpy translates IRC entities into gaming concepts:
| IRC Entity | GameSpy Concept | Description |
| :--- | :--- | :--- |
| **Channel** | Lobby | A room where players congregate before a match. |
| **Topic** | Lobby Name | The human-readable name of the game session. |
| **Nick** | Profile Nick | The player's unique or display name. |
| **Channel Mode** | Lobby State | Flags determining if the lobby is private, moderated, or passworded. |

**Sources:** [IRC protocol/RFC 2810 - Internet Relay Chat_ Architecture.pdf:1-303](), [IRC protocol/RFC 2811 - Internet Relay Chat_ Channel Management.pdf:1-289](), [Old/Complete gamespy protocol.txt:67-68]()

## Channel Types and Management

PeerChat supports standard IRC channel prefixes with specific behaviors for game matchmaking.

### Channel Prefixes
*   **`#` (Standard):** Network-wide channels available across all servers in the spanning tree. Used for global game lobbies.
*   **`&` (Local):** Channels local to a specific server.
*   **`!` (Safe):** Channels that use a unique identifier to prevent "takeovers" during net-splits.

### Operator Roles
Lobby management relies on IRC operator (ChanOp) status:
1.  **Founder:** The player who created the lobby; has full control over modes and kicks.
2.  **Operator (`@`):** Players granted administrative rights to moderate the lobby.
3.  **Voice (`+`):** Players allowed to speak in moderated (`+m`) channels.

**Sources:** [IRC protocol/RFC 2811 - Internet Relay Chat_ Channel Management.pdf:132-249](), [IRC protocol/RFC 2813 - Internet Relay Chat_ Server Protocol.pdf:44-48]()

## Implementation and Data Flow

The following diagram illustrates the relationship between the SDK's `Peer` module and the `PeerChat` backend, showing how IRC commands are mapped to lobby actions.

### PeerChat Communication Flow
Title: PeerChat Lobby Join and Synchronization
```mermaid
sequenceDiagram
    participant C as Peer SDK Client
    participant S as PeerChat Server (IRC)
    participant B as Backend Database

    Note over C, S: Connection Handshake
    C->>S: NICK <unique_nick>
    C->>S: USER <profileid> <userid> <hostname> :<realname>
    S->>B: Validate Session (sesskey)
    B-->>S: OK
    S-->>C: 001 (Welcome Message)

    Note over C, S: Lobby Interaction
    C->>S: JOIN #GSP!mygame!lobby1
    S->>S: Process RFC 2811 Channel Logic
    S-->>C: JOIN response
    S-->>C: 332 (TOPIC: "Pro Rocket League Match")
    S-->>C: 353 (NAMES: List of peers in lobby)
```
**Sources:** [IRC protocol/RFC 2811 - Internet Relay Chat_ Channel Management.pdf:1-289](), [Old/Complete gamespy protocol.txt:39-73]()

## Topology and Reliability

PeerChat utilizes a spanning tree topology to manage large-scale player bases. This introduces specific behaviors during network instability.

### Net-Splits and Nick Collisions
When a link between two PeerChat servers fails, a "net-split" occurs. The servers continue to operate independently.
*   **Reconnection:** When the link is restored, servers exchange `NICK` and `SERVICE` messages to resync the state [IRC protocol/RFC 2813 - Internet Relay Chat_ Server Protocol.pdf:44-48]().
*   **Collision Handling:** If two users on different sides of the split claimed the same Nick, the server protocol enforces a "Kill" command on both to ensure consistency [IRC protocol/RFC 2813 - Internet Relay Chat_ Server Protocol.pdf:44-48]().

### PeerChat Server Hierarchy
Title: PeerChat Spanning Tree and Client Mapping
```mermaid
graph TD
    subgraph "PeerChat Network"
        S1["Server_Node_A (Hub)"]
        S2["Server_Node_B (Leaf)"]
        S3["Server_Node_C (Leaf)"]
    end

    S1 --- S2
    S1 --- S3

    subgraph "Clients"
        C1["Peer_SDK_Client_1"]
        C2["Peer_SDK_Client_2"]
        C3["Peer_SDK_Client_3"]
    end

    C1 -.->|TCP 6667| S2
    C2 -.->|TCP 6667| S2
    C3 -.->|TCP 6667| S3

    style S1 stroke-width:4px
    style C1 stroke-dasharray: 5 5
```
**Sources:** [IRC protocol/RFC 2810 - Internet Relay Chat_ Architecture.pdf:1-303](), [IRC protocol/RFC 2813 - Internet Relay Chat_ Server Protocol.pdf:1-303]()

## Technical Reference: Key Parameters

When authenticating with PeerChat via the `Peer` SDK, several GameSpy-specific parameters are embedded in the IRC `USER` and `NICK` commands or sent via private messages (`PRIVMSG`):

| Parameter | Source | Description |
| :--- | :--- | :--- |
| `gamename` | [Old/Complete gamespy protocol.txt:67-68]() | Identifies the game (e.g., `asharon`, `poker`). |
| `profileid` | [Old/Complete gamespy protocol.txt:59]() | The unique GameSpy Profile ID for the user. |
| `sesskey` | [Old/Complete gamespy protocol.txt:106]() | Session key obtained from GPCM for authentication. |
| `uniquenick` | [Old/Complete gamespy protocol.txt:51]() | The global unique identifier for the user's chat identity. |

**Sources:** [Old/Complete gamespy protocol.txt:39-120](), [IRC protocol/RFC 2813 - Internet Relay Chat_ Server Protocol.pdf:44-48]()

---

# Page: Peer SDK – Lobby and Matchmaking

# Peer SDK – Lobby and Matchmaking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Old/Complete gamespy protocol.txt](Old/Complete gamespy protocol.txt)
- [Old/Gamespy SDK UML.vsd](Old/Gamespy SDK UML.vsd)
- [Old/Gamespy working flow-process diagram.vsd](Old/Gamespy working flow-process diagram.vsd)

</details>



The Peer SDK is a high-level orchestration module designed to simplify the integration of multiplayer features by wrapping several lower-level GameSpy protocols. It provides a unified interface for lobby management, automated matchmaking, and peer-to-peer communication by abstracting **PeerChat** (IRC), **Server Browser**, and **Query & Reporting 2 (QR2)**.

## Overview and Purpose

The Peer SDK acts as the primary "glue" between the client application and the GameSpy backend. Its core responsibilities include:
*   **Lobby Abstraction**: Mapping IRC channels to game lobbies where `PeerChat` provides the messaging backbone [Old/Complete gamespy protocol.txt:67-68]().
*   **Matchmaking**: Automating the process of finding and joining games using the `Server Browser` module.
*   **Security**: Integrating CD-Key verification for peers within a session.
*   **Connectivity**: Managing peer-to-peer transport via the `gt2` (Transport) module and handling NAT traversal through `NatNeg` [Old/Gamespy SDK UML.vsd:4]().
*   **State Reporting**: Utilizing `qr2` to report the local client's status to the master server when hosting.

## Architecture and Dependencies

The Peer SDK is positioned at the top of the GameSpy networking stack. It depends on several sub-modules to perform its duties.

### Module Relationship Diagram
The following diagram illustrates how the Peer SDK interacts with other GameSpy modules.

**Peer SDK Dependency Flow**
```mermaid
graph TD
    subgraph "Application Layer"
        APP["Game Client Application"]
    end

    subgraph "Peer SDK"
        PEER["Peer SDK (peer)"]
    end

    subgraph "Supporting Modules"
        PC["PeerChat (IRC)"]
        SB["Server Browser (sb)"]
        QR2["Query & Reporting 2 (qr2)"]
        GT2["Transport (gt2)"]
        NN["NAT Negotiation (natneg)"]
    end

    APP --> PEER
    PEER --> PC
    PEER --> SB
    PEER --> QR2
    PEER --> GT2
    GT2 --> NN
```
Sources: [Old/Gamespy SDK UML.vsd:4](), [Old/Gamespy working flow-process diagram.vsd:3]()

## Key Functionality

### 1. Lobby and Room Management
The Peer SDK uses **PeerChat** as its backend for lobbies. In GameSpy's implementation, an IRC channel is synonymous with a "Room" or "Lobby".
*   **Global Lobby**: Usually a fixed IRC channel where players congregate before joining specific matches.
*   **Room Creation**: When a player creates a "Room", the Peer SDK joins a specific IRC channel (often prefixed with `#GSP!`) and sets the IRC `TOPIC` to a string-pattern encoded representation of the game settings [Old/Complete gamespy protocol.txt:67-68]().

### 2. Matchmaking Logic
Matchmaking is handled by querying the **Server Browser** module. The Peer SDK can filter servers based on specific keys (e.g., `mapname`, `numplayers`, `hostname`) and present them to the user or pick the best fit automatically based on ping.

### 3. Transport and Pinging
The Peer SDK integrates with the **gt2** (Transport) module to manage reliable/unreliable UDP communication between peers. It also uses the **Ping SDK** to measure latency between the local client and potential hosts before joining a match [Old/Gamespy SDK UML.vsd:4]().

### 4. CD-Key Verification
For games requiring authentication, the Peer SDK facilitates peer-to-peer CD-Key verification. This ensures that every player in a lobby has a valid, non-duplicate key by communicating with the GameSpy CD-Key SDK backend.

## Implementation Details

The Peer SDK lifecycle typically follows a specific sequence of initialization and connection.

### Connection and Authentication Flow
This diagram maps the natural language "Login and Join" process to the specific SDK entities and protocols.

**Peer SDK Lifecycle Diagram**
```mermaid
sequenceDiagram
    participant App as "Game Application"
    participant Peer as "Peer SDK (peer)"
    participant GPCM as "Presence (gpcm.gamespy.com)"
    participant PC as "PeerChat (peerchat.gamespy.com)"
    participant SB as "Server Browser (ms.gamespy.com)"

    App->>Peer: peerInitialize(gamename)
    Peer->>GPCM: \login\ (Auth Request)
    GPCM-->>Peer: \lc\2 (sesskey, profileid)
    
    Note over Peer, PC: Connect to IRC for Lobbies
    Peer->>PC: NICK & USER commands
    PC-->>Peer: 001 Welcome (IRC Registered)
    
    App->>Peer: peerStartListingGames()
    Peer->>SB: SERVER_LIST_REQUEST
    SB-->>Peer: [Server List Data]
    
    App->>Peer: peerJoinGame(server)
    Peer->>PC: JOIN #GSP!room_name
```
Sources: [Old/Complete gamespy protocol.txt:39-69](), [Old/Gamespy working flow-process diagram.vsd:5](), [Old/Gamespy SDK UML.vsd:4]()

### Peer SDK Data Structures
The SDK maintains internal state for the local player and known remote players.

| Entity | Code Representation (Logic) | Protocol Mapping |
| :--- | :--- | :--- |
| **Local Player** | `PEERPlayer` | IRC Nickname / GPCM ProfileID |
| **Game Lobby** | `PEERRoom` | IRC Channel (`#`) |
| **Game Session** | `PEERGame` | QR2 Registered Server |
| **Match Filter** | `ServerBrowserFilter` | SB Protocol Keys |

Sources: [Old/Gamespy SDK UML.vsd:4](), [Old/Complete gamespy protocol.txt:21-31]()

## Integration with Transport (gt2)
When a match begins, the Peer SDK transitions from the Chat-based lobby to a **gt2** socket. 
1.  **Host** starts a `qr2` heartbeat to become discoverable [Old/Gamespy SDK UML.vsd:4]().
2.  **Client** receives the Host's IP and Port from the `Server Browser`.
3.  **NatNeg** is invoked if the `ConnectPacket` indicates the host is behind a NAT [Old/Complete gamespy protocol.txt:166-172]().
4.  A `gt2` connection is established for game-state synchronization.

Sources: [Old/Complete gamespy protocol.txt:129-141](), [Old/Gamespy working flow-process diagram.vsd:3]()

---

# Page: Game-Specific Integration Examples

# Game-Specific Integration Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Official Docs/Dedicated Server Document/Crysis2 Multiplayer documentation.pdf](Official Docs/Dedicated Server Document/Crysis2 Multiplayer documentation.pdf)
- [Official Docs/Dedicated Server Document/slidex.tips_crysis-wars-dedicated-server-v.pdf](Official Docs/Dedicated Server Document/slidex.tips_crysis-wars-dedicated-server-v.pdf)
- [Old/Imperivm III - Great battles of rome.txt](Old/Imperivm III - Great battles of rome.txt)
- [SOAP data/crysis2_soap_structure.txt](SOAP data/crysis2_soap_structure.txt)
- [SOAP data/saketest_soap_structure.txt](SOAP data/saketest_soap_structure.txt)

</details>



This section provides an overview of how specific game titles implemented the GameSpy SDK. While the GameSpy middleware provided a standardized suite of protocols, many developers introduced custom extensions, unique encoding schemes, or specific authentication flows to suit their titles.

The following examples serve as reference implementations for developers building emulators or research tools, highlighting the deviations from the standard SDK behavior.

## Implementation Case Studies

The repository documents detailed integration patterns for several high-profile titles. These case studies illustrate the practical application of the protocols discussed in [GameSpy SDK Architecture](#2).

### Imperivm III – Great Battles of Rome
*Imperivm III* (gamename: `gbrome`, productID: `10594`) represents a comprehensive integration of the GameSpy stack, including GPCM, GPSP, QR2, and PeerChat [Old/Imperivm III - Great battles of Rome.txt:8-19](). 

Key characteristics of this integration include:
*   **Encoding Quirk:** The game utilizes Unicode/UTF-16 encoding for several routines, notably within the `Available Check` flow [Old/Imperivm III - Great battles of Rome.txt:29]().
*   **Tournament Logic:** A custom profile naming convention was implemented for tournament logins, automatically appending game-specific identifiers to the user's credentials in the format `GBR358_Nickname@Email` [Old/Imperivm III - Great battles of Rome.txt:42-44]().
*   **Research Methodology:** The protocol details were extracted using DNS redirection and the `RetroSpy Server` to intercept traffic between the client and original backend [Old/Imperivm III - Great battles of Rome.txt:21-28]().

For technical details on packet structures and reverse-engineering findings, see [Imperivm III – Great Battles of Rome](#8.1).

### Crysis 2 and Crysis Wars
The *Crysis* franchise utilized modern GameSpy components, specifically focusing on the Sake storage service and advanced authentication methods.

*   **Sake Usage:** *Crysis 2* utilizes the Sake SOAP service for managing dedicated server statistics, targeting a specific `DEDICATEDSTATS` table [SOAP data/crysis2_soap_structure.txt:104-106]().
*   **Authentication:** The integration employs the `LoginUniqueNick` SOAP action for user validation, utilizing specific `partnercode` and `namespaceid` values (95) [SOAP data/crysis2_soap_structure.txt:33-42]().
*   **Configuration:** Official documentation provides insights into how these games registered with the master server and the specific network ports required for the `secretKey` (`8TTq4M`) handshake [SOAP data/crysis2_soap_structure.txt:98-100]().

For details on the SOAP structures and dedicated server setup, see [Crysis 2 and Crysis Wars Multiplayer](#8.2).

## Protocol-to-Game Mapping

The following diagram illustrates how specific game entities and identifiers map to the underlying GameSpy infrastructure.

### Entity Mapping Diagram
```mermaid
graph TD
    subgraph "Game Logic Space"
        GBR["Imperivm III (gbrome)"]
        C2["Crysis 2 (gameid 3300)"]
    end

    subgraph "SDK / Code Entities"
        GPCM["GPCM (Presence)"]
        GPSP["GPSP (Search)"]
        SAKE["Sake (SOAP Storage)"]
        QR2["QR2 (Reporting)"]
    end

    GBR -->|"Tournament Login"| GPCM
    GBR -->|"UTF-16 AvailableCheck"| QR2
    C2 -->|"LoginUniqueNick"| GPCM
    C2 -->|"DEDICATEDSTATS Table"| SAKE
```
**Sources:** [Old/Imperivm III - Great battles of Rome.txt:8-44](), [SOAP data/crysis2_soap_structure.txt:33-106]().

## Integration Comparison

| Game Title | Gamename | Product ID | Key Components Used | Customization |
| :--- | :--- | :--- | :--- | :--- |
| Imperivm III | `gbrome` | 10594 | GPCM, GPSP, QR2, PeerChat, GSTATS | UTF-16 Encoding, Profile Prefixing |
| Crysis 2 | `crysis2` | 3300 | Sake, GPCM, GHTTP | SOAP-based UniqueNick Login |
| Crysis Wars | `crysiswars` | 3301 | Sake, QR2, GPCM | Dedicated Server Statistics |

## Reverse Engineering Workflow

Documenting these integrations required a combination of static and dynamic analysis. The repository highlights several key tools and techniques used to map these game-specific behaviors.

### Tooling and Environment
```mermaid
graph LR
    subgraph "Client Environment"
        Game["Game Executable"]
        DNS["DNS Redirection"]
    end

    subgraph "Analysis Tools"
        Ghidra["Ghidra (Static)"]
        x64dbg["x64dbg (Dynamic)"]
        Rspy["RetroSpy Server (Proxy)"]
    end

    Game --> DNS
    DNS --> Rspy
    Game -.-> Ghidra
    Game -.-> x64dbg
```
**Sources:** [Old/Imperivm III - Great battles of Rome.txt:21-28]().

### Documentation Resources
In addition to reverse-engineered data, official integration guides are used to verify findings:
*   **Crysis 2 Multiplayer Documentation:** Details dedicated server registration [Official Docs/Dedicated Server Document/Crysis2 Multiplayer documentation.pdf]().
*   **Crysis Wars Dedicated Server Guide:** Details port requirements and SDK initialization [Official Docs/Dedicated Server Document/slidex.tips_crysis-wars-dedicated-server-v.pdf]().

For more information on these source materials, see [Official SDK Documentation](#9).

---
**Sources:**
- [Old/Imperivm III - Great battles of Rome.txt:1-48]()
- [SOAP data/crysis2_soap_structure.txt:1-144]()
- [SOAP data/saketest_soap_structure.txt:1-216]()
- [Official Docs/Dedicated Server Document/Crysis2 Multiplayer documentation.pdf:1-25]()
- [Official Docs/Dedicated Server Document/slidex.tips_crysis-wars-dedicated-server-v.pdf:1-60]()

---

# Page: Imperivm III – Great Battles of Rome

# Imperivm III – Great Battles of Rome

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Old/Complete gamespy protocol.txt](Old/Complete gamespy protocol.txt)
- [Old/Imperivm III - Great battles of rome.txt](Old/Imperivm III - Great battles of rome.txt)

</details>



This page documents the GameSpy integration for *Imperivm III – Great Battles of Rome* (also known as *Imperivm: Great Battles of Rome*). The integration utilizes a broad suite of GameSpy SDK modules for matchmaking, statistics, and presence, with specific quirks regarding character encoding and tournament-specific profile naming conventions.

## Integration Overview

*Imperivm III* (identified by `gamename`: **gbrome** and `productID`: **10594**) integrates the standard GameSpy middleware for its multiplayer functionality. Research indicates that the game was heavily optimized for tournament play, influencing how player profiles are handled during the login sequence.

### Technical Metadata
| Field | Value |
| :--- | :--- |
| **Game Name** | gbrome |
| **Product ID** | 10594 |
| **Encoding** | Unicode / UTF-16 |
| **Primary Identification** | Nickname + Email |

Sources: [Old/Imperivm III - Great battles of rome.txt:8-11](), [Old/Imperivm III - Great battles of rome.txt:29-29](), [Old/Imperivm III - Great battles of rome.txt:46-46]()

## Infrastructure and Servers

The game communicates with several GameSpy backend services. The following table maps the functional requirements to the specific sub-domains used by the `gbrome` client.

### Server Endpoints
| Service | Hostname | Port / Protocol |
| :--- | :--- | :--- |
| **Available Check** | `gbrome.available.gamespy.com` | UDP (Check for service availability) |
| **Server Browser** | `gbrome.msX.gamespy.com` | TCP 28910 (Master Server List) |
| **QR2** | `gbrome.master.gamespy.com` | UDP 27900 (Server Reporting) |
| **GSTATS** | `gamestats.gamespy.com` | TCP 29920 (Hall of Fame / Stats) |
| **GPCM** | `gpcm.gamespy.com` | TCP 29900 (Connection Manager) |
| **GPSP** | `gpsp.gamespy.com` | TCP 29901 (Player Search) |
| **PeerChat** | `peerchat.gamespy.com` | TCP 6667 (Lobby/IRC) |

Sources: [Old/Imperivm III - Great battles of rome.txt:12-19](), [Old/Imperivm III - Great battles of rome.txt:32-38]()

## Protocol Implementation Quirks

### Unicode Encoding
Unlike many contemporary GameSpy-integrated titles that use standard ASCII/ANSI strings for protocol keys and values, *Imperivm III* utilizes **UTF-16/Unicode** encoding. The binary calls several `WideChar` routines, particularly visible during the initial `available` check and subsequent handshakes.

Sources: [Old/Imperivm III - Great battles of rome.txt:29-29]()

### Tournament Login Convention
When the game attempts to log into the "Imperivm Tournament" mode, the client does not use the raw nickname provided by the user. Instead, it follows a strict profile naming convention to segregate tournament participants.

**Naming Pattern:** `GBR358_[Nickname]@[Email]`

This synthesized string is used as the `user` parameter during the `\login\` command in the GPCM handshake.

Sources: [Old/Imperivm III - Great battles of rome.txt:42-45](), [Old/Complete gamespy protocol.txt:57-57]()

## Data Flow and Code Mapping

The following diagrams illustrate the relationship between the game's internal logic and the GameSpy SDK components.

### Connection Lifecycle Diagram
This diagram maps the natural language flow of a multiplayer session to the specific SDK modules and backend commands.

"Game Logic to Code Entity Mapping"
```mermaid
sequenceDiagram
    participant C as GBRome Client (Unicode)
    participant GPCM as GPCM (gpcm.gamespy.com)
    participant QR2 as QR2 (gbrome.master.gamespy.com)
    participant GSTATS as GSTATS (gamestats.gamespy.com)

    Note over C: User selects "Tournament"
    C->>GPCM: \login\ (user: GBR358_Nick@Email)
    GPCM-->>C: \lc\2 (sesskey, profileid)
    
    Note over C: Server Hosting
    C->>QR2: Heartbeat (gamename: gbrome)
    QR2-->>C: Challenge Response
    
    Note over C: Match Completion
    C->>GSTATS: /gbrome/hof.asp (Update Stats)
```
Sources: [Old/Imperivm III - Great battles of rome.txt:32-32](), [Old/Imperivm III - Great battles of rome.txt:42-45](), [Old/Complete gamespy protocol.txt:39-47]()

### Component Interaction Diagram
This diagram bridges the system architecture to the reverse-engineered code entities and server endpoints.

"System Architecture to Code Entity Space"
```mermaid
graph TD
    subgraph "GBRome Binary"
        WIDE["WideChar Routines"]
        LOG["Login Logic (GBR358_ Prefix)"]
    end

    subgraph "GameSpy SDK Modules"
        GP["GPCM/GPSP (Presence)"]
        SB["Server Browser (MS)"]
        STATS["GSTATS (Tracking)"]
    end

    subgraph "Backend Servers"
        GPCM_S["gpcm.gamespy.com:29900"]
        MS_S["gbrome.msX.gamespy.com:28910"]
        HOF["gamestats.gamespy.com/gbrome/hof.asp"]
    end

    WIDE --> GP
    LOG --> GP
    GP --- GPCM_S
    SB --- MS_S
    STATS --- HOF
```
Sources: [Old/Imperivm III - Great battles of rome.txt:12-19](), [Old/Imperivm III - Great battles of rome.txt:29-32](), [Old/Imperivm III - Great battles of rome.txt:42-45]()

## Reverse Engineering Methodology

The documentation for *Imperivm III* was derived using specific tools and techniques to bypass the original GameSpy master servers:

1.  **DNS Redirection**: A custom DNS server was used to redirect all `*.gamespy.com` traffic to a local research environment.
2.  **RetroSpy Server**: Used as a transparent proxy to dump and analyze the plaintext and encrypted packets between the client and the simulated backend.
3.  **Static Analysis**: **Ghidra** was used to identify the `WideChar` routine calls and the hardcoded tournament prefix (`GBR358_`).
4.  **Dynamic Analysis**: **x64dbg** was utilized to monitor the `\login\` string construction in memory before it was passed to the SDK's socket send functions.

Sources: [Old/Imperivm III - Great battles of rome.txt:21-27]()

---

# Page: Crysis 2 and Crysis Wars Multiplayer

# Crysis 2 and Crysis Wars Multiplayer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [GameSpy Research/Pictures/Crysis2error.png](GameSpy Research/Pictures/Crysis2error.png)
- [Official Docs/Dedicated Server Document/Crysis2 Multiplayer documentation.pdf](Official Docs/Dedicated Server Document/Crysis2 Multiplayer documentation.pdf)
- [Official Docs/Dedicated Server Document/slidex.tips_crysis-wars-dedicated-server-v.pdf](Official Docs/Dedicated Server Document/slidex.tips_crysis-wars-dedicated-server-v.pdf)
- [SOAP data/crysis2_soap_structure.txt](SOAP data/crysis2_soap_structure.txt)
- [SOAP data/saketest_soap_structure.txt](SOAP data/saketest_soap_structure.txt)

</details>



This page documents the GameSpy integration for **Crysis 2** and **Crysis Wars**, focusing on the specific protocol implementations, backend service usage, and dedicated server configurations required for multiplayer functionality. Crysis 2 represents a late-stage GameSpy integration, utilizing the Sake SOAP service for persistent data and a specialized authentication flow.

## 1. Integration Metadata

The following identifiers are used by the Crysis 2 client to communicate with GameSpy backend services.

| Parameter | Value | Source |
| :--- | :--- | :--- |
| **Game ID** | 3300 | `[SOAP data/crysis2_soap_structure.txt:96-96]()` |
| **Secret Key** | `8TTq4M` | `[SOAP data/crysis2_soap_structure.txt:99-99]()` |
| **Partner Code** | 95 | `[SOAP data/crysis2_soap_structure.txt:38-38]()` |
| **Namespace ID** | 95 | `[SOAP data/crysis2_soap_structure.txt:41-41]()` |
| **Authentication Host** | `capricorn.auth.pubsvs.rspy.cc` | `[SOAP data/crysis2_soap_structure.txt:10-10]()` |
| **Sake Host** | `capricorn.sake.rspy.cc` | `[SOAP data/crysis2_soap_structure.txt:71-71]()` |

**Sources:** `[SOAP data/crysis2_soap_structure.txt:1-144]()`

---

## 2. Authentication Flow: LoginUniqueNick

Crysis 2 utilizes the `LoginUniqueNick` SOAP action for user authentication. Unlike earlier GameSpy titles that relied heavily on the GPCM/GPSP TCP protocols for login, Crysis 2 wraps authentication in a SOAP request sent via HTTP POST to the Capricorn authentication service.

### 2.1 Authentication Request Structure
The client sends a `LoginUniqueNick` request containing the `uniquenick` and a hashed `password` value.

**Crysis 2 Authentication Sequence**
```mermaid
sequenceDiagram
    participant Client as Crysis 2 Client
    participant Auth as Capricorn Auth (SOAP)
    
    Note over Client: User enters credentials
    Client->>Auth: POST / (LoginUniqueNick)
    Note right of Client: xmlns:ns1="http://gamespy.net/sake"
    Auth-->>Client: 200 OK (loginTicket + profileid)
```

**Key Request Fields:**
* `ns1:uniquenick`: The player's unique nickname `[SOAP data/crysis2_soap_structure.txt:43-45]()`.
* `ns1:password`: A long hex-encoded hash string representing the user's credentials `[SOAP data/crysis2_soap_structure.txt:46-50]()`.

**Sources:** `[SOAP data/crysis2_soap_structure.txt:31-53]()`

---

## 3. Persistent Data: Sake SOAP Service

Crysis 2 uses the **Sake** storage system to manage dedicated server metadata and potentially player statistics. The primary table identified in traffic captures is `DEDICATEDSTATS`.

### 3.1 Table: DEDICATEDSTATS
This table is queried using `SearchForRecords` to retrieve server-side configuration or status data.

**Example Query (SearchForRecords):**
The client filters for records where `PROFILE = 5` and requests the `DATA` and `recordid` fields.

| Field | Value | Source |
| :--- | :--- | :--- |
| **Table ID** | `DEDICATEDSTATS` | `[SOAP data/crysis2_soap_structure.txt:104-106]()` |
| **Filter** | `PROFILE = 5` | `[SOAP data/crysis2_soap_structure.txt:107-109]()` |
| **Fields Requested** | `DATA`, `recordid` | `[SOAP data/crysis2_soap_structure.txt:127-134]()` |

**Sources:** `[SOAP data/crysis2_soap_structure.txt:94-135]()`

---

## 4. Dedicated Server Setup

Official documentation for Crysis 2 and Crysis Wars outlines the requirements for hosting dedicated instances. These servers must register with GameSpy's master server to appear in the in-game browser.

### 4.1 Network Requirements
Dedicated servers require specific ports to be open to facilitate GameSpy heartbeats (QR2) and NAT negotiation.

| Port | Protocol | Purpose |
| :--- | :--- | :--- |
| 64087 | UDP | Default Game Port |
| 27900 | UDP | Master Server Heartbeat (QR2) |
| 28910 | TCP | Server Browser List |
| 29900 | TCP | GP Connection Manager |

**Sources:** `[Official Docs/Dedicated Server Document/Crysis2 Multiplayer documentation.pdf:6-12]()`, `[Official Docs/Dedicated Server Document/slidex.tips_crysis-wars-dedicated-server-v.pdf:55-60]()`

### 4.2 Configuration Parameters
Servers are configured via `.cfg` files or command-line arguments. Key parameters include:
* `sv_servername`: The name displayed in the GameSpy server browser.
* `sv_password`: Sets a private entry requirement.
* `g_gametype`: Defines the ruleset (e.g., InstantAction, TeamInstantAction).

**Sources:** `[Official Docs/Dedicated Server Document/Crysis2 Multiplayer documentation.pdf:16-24]()`

---

## 5. Visual Context and Errors

The repository contains a screenshot `Crysis2error.png` which depicts a common connectivity error during the GameSpy login phase. This typically occurs when the `capricorn.auth.pubsvs.rspy.cc` endpoint is unreachable or returns an invalid `loginTicket`.

**System to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Crysis 2 Client Space"
        UI["Login UI"] -->|Triggers| NetCode["CNetGameSpy::Login"]
        NetCode -->|Constructs| SOAP_Req["ns1:LoginUniqueNick"]
    end

    subgraph "GameSpy Backend Space"
        SOAP_Req -->|HTTP POST| AuthSvc["capricorn.auth.pubsvs.rspy.cc"]
        AuthSvc -->|Query| DB[(Sake DB: DEDICATEDSTATS)]
    end

    style UI stroke-dasharray: 5 5
    style DB stroke-width:2px
```

**Sources:** `[GameSpy Research/Pictures/Crysis2error.png:1-37]()`, `[SOAP data/crysis2_soap_structure.txt:1-20]()`

---

# Page: Official SDK Documentation

# Official SDK Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Official Docs/Dedicated Server Document/Crysis2 Multiplayer documentation.pdf](Official Docs/Dedicated Server Document/Crysis2 Multiplayer documentation.pdf)
- [Official Docs/Dedicated Server Document/slidex.tips_crysis-wars-dedicated-server-v.pdf](Official Docs/Dedicated Server Document/slidex.tips_crysis-wars-dedicated-server-v.pdf)
- [Official Docs/GameSpy SDK.pdf](Official Docs/GameSpy SDK.pdf)

</details>



This section covers the official reference material and configuration guides preserved in the `Official Docs/` directory. While the majority of this repository focuses on reverse-engineered protocol specifications, the official documentation provides the foundational context for the SDK's modular architecture and the intended deployment environment for dedicated servers.

These documents serve as the ground truth for API naming conventions and original service endpoints, helping to bridge the gap between observed network traffic and the internal logic of the GameSpy middleware.

## GameSpy SDK Official Reference

The primary reference is the **GameSpy SDK PDF**, a comprehensive manual covering the integration of the 16 core modules. It defines the standard API patterns, such as the `GHTTP` request lifecycle and the common `qr2` heartbeat mechanisms.

### SDK Module Overview
The documentation categorizes the middleware into functional modules, each targeting a specific aspect of multiplayer infrastructure:

| Module | Purpose | Primary Service Endpoint |
| :--- | :--- | :--- |
| **GPCM / GPSP** | Presence, Buddies, and Account Search | `gpcm.gamespy.com`, `gpsp.gamespy.com` |
| **QR2** | Query & Reporting (Server Heartbeats) | `master.gamespy.com` |
| **SB** | Server Browser (List Retrieval) | `ms.gamespy.com` |
| **SAKE** | SOAP-based Persistent Storage | `sake.gamespy.com` |
| **GSTATS** | Match Statistics and Persistent Data | `gamestats.gamespy.com` |
| **NatNeg** | NAT Traversal and Hole Punching | `natneg.gamespy.com` |

### Architectural Alignment
The official documentation provides the "Natural Language Space" definitions that map to the "Code Entity Space" discovered during research. For instance, the research into the `Sake` service confirms the SOAP operations defined in the SDK manuals [Official Docs/GameSpy SDK.pdf:5-15]().

For detailed analysis of module APIs and service endpoints, see [GameSpy SDK Official Reference](#9.1).

**Sources:**
- [Official Docs/GameSpy SDK.pdf:1-53]()

---

## Dedicated Server Setup Guides

The repository includes specific deployment documentation for **Crysis 2** and **Crysis Wars**. These guides are critical for understanding how the GameSpy SDK is configured in a production environment, specifically regarding network port requirements and server-side authentication.

### Key Configuration Parameters
The dedicated server documents outline the requirements for a server to successfully register with the GameSpy Master Server:
*   **Authentication:** The use of `LoginUniqueNick` and `secretKey` for server identity verification [Official Docs/Dedicated Server Document/Crysis2 Multiplayer documentation.pdf:6-12]().
*   **Networking:** Port forwarding requirements for UDP (Query/Heartbeat) and TCP (Remote Management).
*   **SAKE Integration:** How dedicated servers push match results to the `DEDICATEDSTATS` table via the Sake SOAP interface [Official Docs/Dedicated Server Document/slidex.tips_crysis-wars-dedicated-server-v.pdf:40-60]().

### Integration Logic Diagram
The following diagram illustrates the relationship between a Dedicated Server instance and the GameSpy backend as described in the official setup guides.

**Dedicated Server to GameSpy Backend Mapping**
```mermaid
graph TD
    subgraph "Dedicated Server (Crysis 2/Wars)"
        DS_INIT["Server Initialization"]
        DS_QR2["QR2 Heartbeat Module"]
        DS_SAKE["Sake Statistics Client"]
    end

    subgraph "GameSpy Backend Services"
        MS["Master Server (QR2/SB)"]
        SAKE_SRV["Sake SOAP Service"]
        GPCM_SRV["GPCM (Auth)"]
    end

    DS_INIT -- "Authenticate Server" --> GPCM_SRV
    DS_QR2 -- "Register/Heartbeat (UDP 27900)" --> MS
    DS_SAKE -- "Update DEDICATEDSTATS (SOAP)" --> SAKE_SRV
```

For details on configuration parameters and port requirements, see [Dedicated Server Setup Guides](#9.2).

**Sources:**
- [Official Docs/Dedicated Server Document/Crysis2 Multiplayer documentation.pdf:1-25]()
- [Official Docs/Dedicated Server Document/slidex.tips_crysis-wars-dedicated-server-v.pdf:1-60]()

---

## Bridging Research and Official Docs

The official documentation acts as a Rosetta Stone for the reverse-engineering efforts documented in other sections of this wiki.

### Code Entity Association
The research documents use the naming conventions established in the official PDFs to identify packet structures and function roles.

**Protocol Mapping: Official vs. Research**
```mermaid
graph LR
    subgraph "Official SDK Definition"
        SDK_QR2["QR2 Module"]
        SDK_GSTATS["GStats SDK"]
        SDK_NAT["NatNeg SDK"]
    end

    subgraph "Research Code Entities"
        RES_QR2["qr2_heartbeat_t"]
        RES_ENCTYPE["Enctype 1/2 (XOR)"]
        RES_NAT_PKT["NatNegPacket"]
    end

    SDK_QR2 -.-> RES_QR2
    SDK_GSTATS -.-> RES_ENCTYPE
    SDK_NAT -.-> RES_NAT_PKT
```

| Official Concept | Research Entity / File | Implementation Detail |
| :--- | :--- | :--- |
| **Available Check** | `QR2 (0x09 packet)` | Used to verify if the server is reachable before listing. |
| **Session Key** | `sesskey` | The numeric identifier returned after a successful GPCM login. |
| **Challenge Response** | `compute_challenge_response` | The MD5-based logic used to authenticate against the `secretKey`. |

**Sources:**
- [Official Docs/GameSpy SDK.pdf:8-14]()
- [Official Docs/Dedicated Server Document/Crysis2 Multiplayer documentation.pdf:6-10]()

---

# Page: GameSpy SDK Official Reference

# GameSpy SDK Official Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GameSpy Research/Research On GameSpy Protocol.tex](GameSpy Research/Research On GameSpy Protocol.tex)
- [Official Docs/GameSpy SDK.pdf](Official Docs/GameSpy SDK.pdf)

</details>



This page summarizes the official GameSpy SDK reference materials, focusing on the modular architecture, standardized API conventions, and backend service endpoints. It serves as a bridge between the formal specifications provided to developers during the SDK's active lifecycle and the reverse-engineered findings documented in the research papers.

## SDK Module Architecture

The GameSpy SDK is a collection of approximately 16 distinct modules, each designed to handle a specific aspect of multiplayer functionality. These modules are often categorized into Core services (Presence, Query) and Extended services (Sake, ATLAS).

### Module Listing and Code Associations
The following table maps the functional modules described in the official documentation to their protocol roles and research sections.

| Module Name | Code Entity / Protocol | Primary Function |
| :--- | :--- | :--- |
| **GPCM** | `gpcm.gamespy.com` | Presence Connection Manager: Login and session handling. |
| **GPSP** | `gpsp.gamespy.com` | Presence Search Player: Account creation and buddy search. |
| **QR2** | `gamename.master.gamespy.com` | Query & Reporting: Server heartbeat and status reporting. |
| **SB** | `ms<index>.gamespy.com` | Server Browser: Master list retrieval and filtering. |
| **NatNeg** | `natneg1.gamespy.com` | NAT Negotiation: UDP hole-punching and reachability tests. |
| **GSTATS** | `gamestats.gamespy.com` | Stats & Tracking: Persistent match results and player XP. |
| **SAKE** | `SAKE Storage Service` | SOAP-based persistent storage for custom game data. |
| **Chat** | `PeerChat / IRC` | Lobby and in-game messaging based on IRC. |
| **ATLAS** | `ATLAS Competition` | Advanced tournament and leaderboards (successor to GSTATS). |
| **Patching** | `motd.gamespy.com` | Version checking and Message of the Day (MOTD). |

**Sources:** [GameSpy Research/Research On GameSpy Protocol.tex:28-61](), [GameSpy Research/Research On GameSpy Protocol.tex:164-173]()

## API and Protocol Conventions

The SDK maintains several cross-cutting conventions to ensure interoperability between the C-based client SDK and the distributed backend servers.

### 1. The String Pattern (Backslash Delimited)
Most TCP-based GameSpy protocols (GPCM, GPSP, GSTATS) utilize a key-value pair system delimited by backslashes (`\`).
* **Value String:** `\key\value\` [GameSpy Research/Research On GameSpy Protocol.tex:191-213]()
* **Command String:** Commands typically start with a backslash and end with a specific termination sequence (often `\final\` or a double backslash) [GameSpy Research/Research On GameSpy Protocol.tex:218-220]().

### 2. Authentication and Security
The SDK uses a challenge-response mechanism to verify clients without transmitting passwords in plain text.
* **Challenge Generation:** The server sends a random string (challenge).
* **Response Calculation:** The client computes an MD5 hash using the `secretKey` (assigned per game), the user's password, and the server challenge [GameSpy Research/Research On GameSpy Protocol.tex:225-240]().
* **Encryption (Enctype):** Several XOR-based encryption schemes are used, notably `Enctype 1` (used in GSTATS) and `Enctype 2` (used in QR2/SB), often utilizing hardcoded "encode strings" like `GameSpy3D` or `Industries` [GameSpy Research/Research On GameSpy Protocol.tex:181-182]().

## System Interaction Flow

The official documentation defines a specific sequence for client integration, ensuring that authentication precedes service usage.

### Client Access Sequence
1. **Available Check:** Client queries the QR server to verify backend availability.
2. **Authentication:** Login via GPCM/GPSP; verification of CD-Key via the CDKey server.
3. **Data Retrieval:** Fetching player stats from GSTATS or Sake.
4. **Lobby/Discovery:** Joining PeerChat for matchmaking and querying the SB server for game hosts.
5. **Session:** Connecting to a Game Server, which in turn verifies the client's CD-Key against the GameSpy master.

**Sources:** [GameSpy Research/Research On GameSpy Protocol.tex:64-108](), [GameSpy Research/Research On GameSpy Protocol.tex:163-173]()

### Logical Architecture Diagram
The following diagram bridges the high-level SDK modules with the specific server endpoints they target.

**SDK to Backend Mapping**
```mermaid
graph TD
    subgraph "Client SDK Modules"
        [GP_Module] --> |"TCP 29900/29901"| [GPCM_GPSP_Servers]
        [QR2_Module] --> |"UDP 27900"| [Master_Server]
        [SB_Module] --> |"TCP 28910"| [Master_Server]
        [NN_Module] --> |"UDP 27901"| [NatNeg_Servers]
        [Stats_Module] --> |"TCP 29920"| [GStats_Server]
        [Sake_Module] --> |"HTTP/SOAP"| [Web_Services]
    end

    subgraph "Server Entities"
        [GPCM_GPSP_Servers] --- [Account_DB]
        [Master_Server] --- [Server_List_Registry]
        [NatNeg_Servers] --- [IP_Echo_Service]
        [Web_Services] --- [Sake_SQL_Storage]
    end

    [GP_Module] -.-> [GPCM_Login]
    [GP_Module] -.-> [GPSP_Search]
    [QR2_Module] -.-> [Heartbeat_Packet]
```
**Sources:** [GameSpy Research/Research On GameSpy Protocol.tex:69-104](), [GameSpy Research/Research On GameSpy Protocol.tex:113-156]()

## Official Documentation vs. Research Findings

The official GameSpy SDK documentation (as found in `Official Docs/GameSpy SDK.pdf`) provides the "intended" usage of the C-style headers and library functions. However, the reverse-engineered research documents provide critical insights into the raw wire protocols necessary for server emulation.

### Protocol Comparison Table

| Feature | Official SDK PDF | Research Findings |
| :--- | :--- | :--- |
| **Authentication** | Focuses on `gpLogin()` and `gpConnect()` API calls. | Details the `MD5` hash construction and `\challenge\` string format. |
| **Server Browsing** | Describes filter strings and `ServerBrowserUpdate()`. | Documents the binary `Key List` and `Unique Value List` compression in TCP packets. |
| **Stats** | Describes the `Snapshot` buffer format. | Documents the `Enctype 1` XOR encryption and `CRC32` requirements for `updgame`. |
| **NAT Negotiation** | Explains the state machine (Init, Connect). | Details the `NatNegPacket` structure and `magic bytes` (0xFD 0xFC 0x1E). |

### Data Flow: Game Server Heartbeat
This diagram shows the code-level interaction during server registration.

**Server Registration Flow**
```mermaid
sequenceDiagram
    participant GS as "Game Server (QR2 SDK)"
    participant MS as "Master Server (gamename.master.gamespy.com)"
    
    Note over GS: qr2_init()
    GS->>MS: Heartbeat (Type 0x00)
    MS->>GS: Challenge Request (Type 0x01)
    Note over GS: compute_challenge_response()
    GS->>MS: Challenge Response (Type 0x01)
    Note over MS: Validate via secretKey
    MS->>GS: Keep-alive / Echo
    Note over GS: qr2_send_heartbeat()
```
**Sources:** [GameSpy Research/Research On GameSpy Protocol.tex:99-101](), [GameSpy Research/Research On GameSpy Protocol.tex:169-172]()

---

# Page: Dedicated Server Setup Guides

# Dedicated Server Setup Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Official Docs/Dedicated Server Document/Crysis2 Multiplayer documentation.pdf](Official Docs/Dedicated Server Document/Crysis2 Multiplayer documentation.pdf)
- [Official Docs/Dedicated Server Document/slidex.tips_crysis-wars-dedicated-server-v.pdf](Official Docs/Dedicated Server Document/slidex.tips_crysis-wars-dedicated-server-v.pdf)

</details>



This page documents the official configuration and operational requirements for hosting dedicated servers in Crysis 2 and Crysis Wars. These requirements define the network environment, authentication flows, and registration patterns that GameSpy-compatible emulators must implement to support dedicated server hosting.

## Overview of Server Configuration
Dedicated servers for Crysis 2 and Crysis Wars rely on specific command-line parameters and configuration files to interface with the GameSpy backend. These settings dictate how the server identifies itself to the Master Server and how it handles player authentication.

### Key Configuration Parameters
The following parameters are essential for GameSpy registration:
*   `sv_servername`: The display name of the server in the Server Browser [Official Docs/Dedicated Server Document/Crysis2 Multiplayer documentation.pdf:6-15]().
*   `sv_password`: Sets the password for private servers.
*   `sv_gamerules`: Defines the game mode (e.g., Instant Action, Team Instant Action).
*   `sv_maxplayers`: Limits the concurrent player count, which is reported via QR2.
*   `g_gameRules_SakeDir`: Specifies the directory or table name for Sake-based persistent data [Official Docs/Dedicated Server Document/Crysis2 Multiplayer documentation.pdf:15-16]().

**Sources:**
*   [Official Docs/Dedicated Server Document/Crysis2 Multiplayer documentation.pdf:6-16]()
*   [Official Docs/Dedicated Server Document/slidex.tips_crysis-wars-dedicated-server-v.pdf:55-60]()

---

## GameSpy Registration Requirements
For a dedicated server to appear in the global list, it must successfully complete the Query & Reporting 2 (QR2) handshake and authenticate its identity.

### Server Identity and Authentication
1.  **GameName and SecretKey**: The server uses the hardcoded `gameid` (3300 for Crysis 2) and `secretKey` (`8TTq4M`) to sign heartbeats sent to the Master Server [Official Docs/Dedicated Server Document/Crysis2 Multiplayer documentation.pdf:16-17]().
2.  **LoginUniqueNick**: Servers must log in using a dedicated profile. This involves a challenge-response sequence over the GPCM protocol to establish a session.
3.  **Sake Integration**: Crysis 2 servers interact with the Sake SOAP service to store match statistics in the `DEDICATEDSTATS` table [Official Docs/Dedicated Server Document/Crysis2 Multiplayer documentation.pdf:14-15]().

### Registration Data Flow
The following diagram illustrates the interaction between the Dedicated Server executable and the GameSpy backend components.

**Dedicated Server Registration Sequence**
```mermaid
sequenceDiagram
    participant DS as "Dedicated Server (Crysis2.exe)"
    participant GPCM as "GPCM (gpcm.gamespy.com)"
    participant QR2 as "QR2 (master.gamespy.com)"
    participant Sake as "Sake (sake.gamespy.com)"

    DS->>GPCM: LoginUniqueNick (authtoken, passwordenc)
    GPCM-->>DS: Login Success (sesskey, profileid)
    DS->>QR2: Heartbeat (Type 0, GameID 3300)
    QR2-->>DS: Challenge Packet
    DS->>QR2: Challenge Response (HMAC-MD5)
    Note over DS, QR2: Server now visible in Server Browser
    DS->>Sake: CreateRecord (DEDICATEDSTATS table)
```
**Sources:**
*   [Official Docs/Dedicated Server Document/Crysis2 Multiplayer documentation.pdf:14-17]()
*   [Official Docs/Dedicated Server Document/slidex.tips_crysis-wars-dedicated-server-v.pdf:115-120]()

---

## Network Port Requirements
Hosting a dedicated server requires specific ports to be open to facilitate server discovery, NAT negotiation, and game data transmission.

| Port | Protocol | Service | Description |
| :--- | :--- | :--- | :--- |
| 64087 | UDP | Game Data | Default port for Crysis 2 game traffic. |
| 27900 | UDP | QR2 Heartbeat | Used for reporting server status to the Master Server. |
| 28910 | TCP | Server Browser | Used by clients to query the server list. |
| 29900 | TCP | GPCM | Presence and authentication connection. |
| 27901 | UDP | NatNeg | NAT Negotiation for peer-to-peer and client-server connectivity. |

**Sources:**
*   [Official Docs/Dedicated Server Document/Crysis2 Multiplayer documentation.pdf:24-25]()
*   [Official Docs/Dedicated Server Document/slidex.tips_crysis-wars-dedicated-server-v.pdf:155-158]()

---

## Impact on Emulator Implementation
The official documentation provides the baseline for implementing server replacements. Specifically, emulators must handle the following logic derived from the dedicated server guides:

### QR2 Implementation
The emulator's Master Server must implement the `Available Check` (0x09 packet) to verify the server's reachability before listing it. If the server does not respond to the echo on the game port, the emulator must exclude it from the `SERVER_LIST_REQUEST` results.

### Sake Schema Mapping
Because Crysis 2 servers expect to write to a specific table structure (`DEDICATEDSTATS`), the emulator's Sake implementation must provide a database schema that matches the fields sent in the SOAP `CreateRecord` and `UpdateRecord` requests [Official Docs/Dedicated Server Document/Crysis2 Multiplayer documentation.pdf:14-15]().

### NAT Traversal Logic
The dedicated server guides emphasize the use of the `NatNeg` ports. Emulators must implement the three-stage negotiation (Init, Connect, Report) to ensure that players behind restrictive NATs can connect to servers hosted on home networks [Official Docs/Dedicated Server Document/Crysis2 Multiplayer documentation.pdf:25-26]().

**Emulator Entity Relationship Diagram**
```mermaid
classDiagram
    class "GPMasterServer" {
        +HandleHeartbeat(qr2_packet)
        +VerifyReachability(ip, port)
    }
    class "SakeService" {
        +Table: DEDICATEDSTATS
        +ProcessSOAPRequest(action)
    }
    class "AuthManager" {
        +ValidateUniqueNick(nick, pass)
        +GenerateSessKey()
    }
    
    GPMasterServer --> AuthManager : "Checks sesskey"
    SakeService --> AuthManager : "Validates loginTicket"
```
**Sources:**
*   [Official Docs/Dedicated Server Document/Crysis2 Multiplayer documentation.pdf:14-17]()
*   [Official Docs/Dedicated Server Document/slidex.tips_crysis-wars-dedicated-server-v.pdf:134-135]()

---

# Page: Glossary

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