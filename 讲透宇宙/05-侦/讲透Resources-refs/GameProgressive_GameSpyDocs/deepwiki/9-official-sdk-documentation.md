<!-- source: DeepWiki mcp.deepwiki.com · repo GameProgressive/GameSpyDocs · page 9 Official SDK Documentation · fetched 2026-11-16 -->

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

