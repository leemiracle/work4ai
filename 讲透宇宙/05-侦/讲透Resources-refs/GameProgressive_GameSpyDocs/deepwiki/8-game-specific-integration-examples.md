<!-- source: DeepWiki mcp.deepwiki.com · repo GameProgressive/GameSpyDocs · page 8 Game-Specific Integration Examples · fetched 2026-11-16 -->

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

