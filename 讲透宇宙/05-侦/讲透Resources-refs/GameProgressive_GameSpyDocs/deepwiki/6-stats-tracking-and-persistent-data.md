<!-- source: DeepWiki mcp.deepwiki.com · repo GameProgressive/GameSpyDocs · page 6 Stats, Tracking, and Persistent Data · fetched 2026-11-16 -->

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

