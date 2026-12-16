<!-- source: DeepWiki mcp.deepwiki.com · repo fastfire/deepdarkCTI · page 2 Ransomware Groups Directory · fetched 2026-11-19 -->

# Ransomware Groups Directory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ransomware_gang.md](ransomware_gang.md)

</details>



## Purpose and Scope

The Ransomware Groups Directory is a comprehensive index documenting the operational status and access information for ransomware operations, leak sites, and related monitoring tools. This directory serves as the central intelligence repository for tracking the ransomware threat landscape, containing detailed information on over 450 ransomware group entries, including their status (online/offline), communication channels, and access points.

This page focuses on the structure, organization, and significance of the ransomware tracking directory. For information about dark web platforms where ransomware actors operate, see [Dark Web Platforms](#3), and for intelligence gathering techniques, see [Research Methodology and Tools](#4).

Sources: [ransomware_gang.md:1-477]()

## Directory Structure and Organization

The Ransomware Groups Directory is structured as a markdown table with consistent formatting to enable rapid assessment of the ransomware ecosystem. Each entry contains the following fields:

| Field | Description |
|-------|-------------|
| Name | Ransomware group or service name, often with a link to their site |
| Status | Current operational status (ONLINE/OFFLINE) |
| User:Password | Authentication credentials when applicable |
| Tox ID or other channel | Alternative communication methods (Telegram, Twitter, email) |
| RSS Feed | Availability of automated data feeds |

The directory includes several categories of entries:

1. **Ransomware monitoring services** - Third-party tracking tools
2. **Ransomware group aggregation sites** - Resources that list multiple groups
3. **Active ransomware groups** - Current operational threat actors
4. **Historical ransomware groups** - Previously active but now defunct operations
5. **Victim communication portals** - Sites for ransom negotiation
6. **Data leak repositories** - Platforms hosting stolen data

Sources: [ransomware_gang.md:1-10]()

## Ransomware Ecosystem Structure

### Diagram: Ransomware Directory Organization

```mermaid
flowchart TD
    subgraph "RansomwareGangsDirectory"
        RGD["Ransomware Groups Directory<br>ransomware_gang.md"]
    end

    subgraph "EntryCategories"
        MS["Monitoring Services<br>(RansomChats, RansomFeed)"]
        AG["Aggregation Sites<br>(RANSOMWARE GROUP SITES lists)"]
        ARG["Active Ransomware Groups<br>(LockBit, ALPHV, Medusa, etc.)"]
        HRG["Historical Groups<br>(Conti, REvil, etc.)"]
        VP["Victim Portals<br>(Negotiation sites)"]
        DL["Data Leak Sites<br>(File sharing portals)"]
    end

    subgraph "AccessMethods"
        TOR["TOR/Onion Sites<br>(.onion addresses)"]
        CN["Clearnet Sites<br>(Standard domains)"]
        COM["Communication Channels<br>(Tox IDs, Telegram)"]
    end

    RGD -->|"contains entries for"| MS & AG & ARG & HRG & VP & DL
    ARG -->|"accessed via"| TOR & CN
    ARG -->|"provide"| COM
    VP -->|"accessed via"| TOR
    DL -->|"accessed via"| TOR

    style RGD stroke-width:2px
```

Sources: [ransomware_gang.md:1-477]()

### Diagram: Ransomware Group Infrastructure Components

```mermaid
flowchart LR
    subgraph "RansomwareOperation"
        LS["Leak Site<br>Primary Infrastructure"]
        NP["Negotiation Portal<br>Victim Communication"]
        FS["File Storage<br>Stolen Data Repository"]
        CP["Control Panel<br>Affiliate Management"]
    end

    subgraph "Redundancy"
        M1["Mirror 1<br>Primary .onion"]
        M2["Mirror 2<br>Secondary .onion"]
        M3["Mirror 3<br>Tertiary .onion"]
        CN["Clearnet Mirror<br>Standard domain"]
    end

    subgraph "Communication"
        TOX["Tox ID<br>Encrypted Chat"]
        TG["Telegram<br>Channel/Contact"]
        EM["Email<br>Contact Address"]
        XM["XMPP<br>Jabber ID"]
    end

    LS -->|"duplicated across"| M1 & M2 & M3
    LS -.->|"sometimes mirrored on"| CN
    NP -->|"separate portal for"| M1
    FS -->|"typically on"| M2
    CP -->|"restricted access on"| M3
    LS -->|"provides"| TOX & TG & EM & XM
```

Sources: [ransomware_gang.md:230-267](), [ransomware_gang.md:12-45]()

## Major Ransomware Group Tracking

The directory places particular emphasis on monitoring the most significant ransomware operations, with LockBit being the most extensively tracked group. The evolution of these groups demonstrates the sophistication and resilience of ransomware operations.

### LockBit Evolution Case Study

LockBit exemplifies the complexity of modern ransomware operations, with the directory tracking its evolution across multiple versions (2.0, 3.0, and 4.0), each with numerous mirror sites and specialized infrastructure components:

| LockBit Version | Infrastructure Components | Active Mirrors | Notable Features |
|-----------------|---------------------------|----------------|------------------|
| LockBit 2.0 | Leak site, negotiation | 0 (all seized) | Original operation, now seized |
| LockBit 3.0 | Leak site, file share, private note | 13+ | Multiple redundant mirrors |
| LockBit 4.0 | Control panel, affiliate system | 5+ | New infrastructure after disruption |

The directory tracks not only the primary leak sites but also specialized portals for various functions, including file sharing, negotiation, and affiliate management.

Sources: [ransomware_gang.md:225-271]()

### Diagram: Ransomware Group Infrastructure Evolution

```mermaid
flowchart TD
    subgraph "LockBit2.0"
        LB2["LockBit 2.0<br>Original Infrastructure"]
        LB2_M1["Mirror 1<br>lockbitapt2yfbt7lchxejug47kmqvqqxvvjpqkmevv4l3azl3gy6pyd.onion"]
        LB2_M2["Mirror 2<br>lockbitapt5x4zkjbcqmz6frdhecqqgadevyiwqxukksspnlidyvd7qd.onion"]
    end

    subgraph "LockBit3.0"
        LB3["LockBit 3.0<br>Enhanced Infrastructure"]
        LB3_LEAK["Leaked Data<br>lockbit7z2jwcskxpbokpemdxmltipntwlkmidcll2qirbu7ykg46eyd.onion"]
        LB3_FILE["File Share<br>lockbitfile2tcudkcqqt2ve6btssyvqwlizbpv5vz337lslmhff2uad.onion"]
        LB3_NOTE["Private Note<br>lockbitnotexk2vnf2q2zwjefsl3hjsnk4u74vq4chxrqpjclfydk4ad.onion"]
        LB3_CHAT["Chat System<br>lockbitckxxxxxxx.onion"]
    end

    subgraph "LockBit4.0"
        LB4["LockBit 4.0<br>Post-Disruption"]
        LB4_CP1["Control Panel 1<br>lockbitapyx2kr5b7ma7qn6ziwqgbrij2czhcbojuxmgnwpkgv2yx2yd.onion"]
        LB4_CP2["Control Panel 2<br>lockbitapyum2wks2lbcnrovcgxj7ne3ua7hhcmshh3s3ajtpookohqd.onion"]
    end

    LB2 -->|"Seized by<br>Law Enforcement"| LB3
    LB3 -->|"Components<br>Specialized"| LB3_LEAK & LB3_FILE & LB3_NOTE & LB3_CHAT
    LB3 -->|"Evolution<br>After Disruption"| LB4
    LB4 -->|"New Infrastructure"| LB4_CP1 & LB4_CP2
```

Sources: [ransomware_gang.md:225-271]()

## Ransomware Group Classification

The directory tracks different types of ransomware operations based on their infrastructure, tactics, and market position:

### Diagram: Ransomware Group Classification

```mermaid
graph TD
    subgraph "RansomwareGroupTypes"
        T1["Tier 1<br>Enterprise-scale Operations"]
        T2["Tier 2<br>Mid-sized Operations"]
        T3["Tier 3<br>Emerging/Smaller Operations"]
        RaaS["Ransomware-as-a-Service<br>Affiliate Models"]
        IND["Independent Operators<br>No Affiliate Program"]
        HAC["Hacktivist-Affiliated<br>Political Motivation"]
    end

    subgraph "Examples"
        LB["LockBit<br>Lines 225-271"]
        AL["ALPHV/BlackCat<br>Lines 31-34"]
        MD["Medusa<br>Lines 298-307"]
        RH["RansomHouse<br>Lines 381-383"]
        CL["Clop<br>Lines 102-104"]
        ST["Stormous<br>Lines 431-437"]
    end

    T1 -->|"Examples"| LB & AL & CL
    T2 -->|"Examples"| MD & RH
    T3 -->|"Examples"| ST
    LB -->|"Operates as"| RaaS
    AL -->|"Operates as"| RaaS
    MD -->|"Operates as"| RaaS
    CL -->|"Operates as"| RaaS
    RH -->|"Operates as"| IND
    ST -->|"Some elements of"| HAC
```

Sources: [ransomware_gang.md:225-271](), [ransomware_gang.md:31-34](), [ransomware_gang.md:298-307](), [ransomware_gang.md:381-383](), [ransomware_gang.md:102-104](), [ransomware_gang.md:431-437]()

## Monitoring Methodology

The directory employs a systematic approach to tracking ransomware infrastructure:

### Diagram: Ransomware Status Monitoring System

```mermaid
sequenceDiagram
    participant Researcher
    participant Directory as "Ransomware_gang.md"
    participant Onion as "Onion Site"
    participant Clearnet as "Clearnet Mirror"
    participant Comms as "Communication Channels"

    Researcher->>Onion: Check primary .onion site status
    alt Site accessible
        Onion-->>Researcher: Site available
        Researcher->>Directory: Update status to "ONLINE"
    else Site inaccessible
        Onion-->>Researcher: Site unavailable
        Researcher->>Clearnet: Check clearnet mirror
        alt Mirror accessible
            Clearnet-->>Researcher: Mirror available
            Researcher->>Directory: Update status to "ONLINE"
        else Mirror inaccessible
            Clearnet-->>Researcher: Mirror unavailable
            Researcher->>Comms: Verify communication channels
            alt Comms active
                Comms-->>Researcher: Channel active
                Researcher->>Directory: Document active comms, status "OFFLINE"
            else Comms inactive
                Comms-->>Researcher: Channel inactive
                Researcher->>Directory: Update status to "OFFLINE"
            end
        end
    end
    
    Researcher->>Directory: Document Tox IDs, Telegram handles, other channels
```

Sources: [ransomware_gang.md:1-477]()

## Infrastructure Redundancy Patterns

Ransomware groups employ sophisticated redundancy strategies to maintain operational continuity despite takedown attempts. The directory tracks these patterns across different groups:

| Redundancy Strategy | Implementation | Examples |
|---------------------|----------------|----------|
| Multiple Onion Mirrors | 3-10+ duplicate .onion sites | LockBit, ALPHV, Medusa |
| Clearnet Mirrors | Standard domain duplicating onion content | Akira, ALPHV, APT73 |
| Cross-Network Presence | Presence on both Tor and I2P networks | BIANLIAN |
| Specialized Portals | Separate sites for different functions | LockBit (chat, file sharing) |
| Communication Redundancy | Multiple channels (Tox, Telegram, email) | HELLCAT, APT73 |

Sources: [ransomware_gang.md:16-17](), [ransomware_gang.md:31-34](), [ransomware_gang.md:67-68](), [ransomware_gang.md:230-267]()

## Integration with CTI Workflow

The ransomware directory acts as a central reference point within the broader cyber threat intelligence workflow, connecting to other components of the deepdarkCTI repository:

### Diagram: Ransomware Directory in CTI Workflow

```mermaid
graph TD
    subgraph "ThreatTracking"
        RGD["Ransomware Groups Directory<br>ransomware_gang.md"]
        FRM["Dark Web Forums<br>forum.md"]
        MKT["Underground Markets<br>markets.md"]
        MTD["Research Methods<br>methods.md"]
        SE["Search Engines<br>search_engines.md"]
        OTH["Other Resources<br>others.md"]
    end

    subgraph "IntelligenceGathering"
        MON["Monitoring<br>Status Verification"]
        OSINT["OSINT Collection<br>Data Aggregation"]
        ANAL["Analysis<br>Trend Identification"]
        DOC["Documentation<br>Intelligence Repository"]
    end

    RGD -->|"Primary focus of"| MON
    RGD -->|"Informs"| ANAL
    MON -->|"Updates"| DOC
    OSINT -->|"Feeds into"| RGD
    FRM -->|"Actor activity informs"| RGD
    MKT -->|"Service offerings relate to"| RGD
    MTD -->|"Techniques to monitor"| RGD
    SE -->|"Used to discover"| RGD
    OTH -->|"Supplements"| RGD

    style RGD stroke-width:2px
```

Sources: [ransomware_gang.md:1-477]()

## Usage Scenarios

The ransomware directory supports several key CTI activities:

1. **Operational Intelligence** - Tracking the current state of ransomware operations to understand active threats
2. **Victim Assistance** - Providing access information for victims needing to communicate with attackers
3. **Historical Analysis** - Documenting the evolution of ransomware groups over time
4. **Infrastructure Analysis** - Identifying patterns in how ransomware groups structure their online presence
5. **Attribution** - Supporting efforts to connect different operations through infrastructure overlaps

Sources: [ransomware_gang.md:1-477]()

## Conclusion

The Ransomware Groups Directory represents one of the most comprehensive publicly available tracking resources for ransomware operations. Its structured approach to documenting the ransomware ecosystem provides critical intelligence for security researchers, incident responders, and threat intelligence analysts. As ransomware continues to evolve as a persistent threat, this directory serves as an essential tool for understanding the landscape and tracking threat actor infrastructure.

Sources: [ransomware_gang.md:1-477]()

---

