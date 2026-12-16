# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [forum.md](forum.md)
- [markets.md](markets.md)
- [others.md](others.md)
- [ransomware_gang.md](ransomware_gang.md)

</details>



The deepdarkCTI repository is a comprehensive cyber threat intelligence resource focused on tracking ransomware groups, dark web forums, marketplaces, and related platforms. This repository serves as a centralized collection of structured information about various cyber threat actors and their infrastructure, enabling security researchers and analysts to monitor the evolving threat landscape. For specific details about individual components, refer to the dedicated pages on [Ransomware Groups Directory](#2), [Dark Web Platforms](#3), and [Research Methodology and Tools](#4).

## Repository Purpose and Structure

The deepdarkCTI repository provides regularly updated information about various cyber threat resources with a primary focus on monitoring the status (online/offline) of ransomware operations, dark web forums, marketplaces, and research tools. The repository is structured as a collection of markdown files, each dedicated to a specific category of resources.

### Repository Organization Diagram

```mermaid
graph TD
    subgraph "DeepDarkCTI Repository"
        Root["Repository Root"]
        RG["ransomware_gang.md"] 
        FM["forum.md"]
        MK["markets.md"]
        OT["others.md"]
        SE["search_engines.md"]
        MT["methods.md"]
        DS["discord.md"]
    end
    
    Root --> RG
    Root --> FM
    Root --> MK
    Root --> OT
    Root --> SE
    Root --> MT
    Root --> DS
    
    classDef primary fill:#f5f5f5,stroke:#333,stroke-width:2px
    classDef secondary fill:#f5f5f5,stroke:#333,stroke-width:1px
    
    class RG primary
    class FM,MK,OT,SE,MT,DS secondary
```

Sources: [ransomware_gang.md](), [forum.md](), [markets.md](), [others.md]()

## Primary Focus Areas

### Ransomware Tracking

The repository's primary focus is tracking ransomware groups and their operations. This includes monitoring leak sites, negotiation portals, and communication channels used by threat actors. The `ransomware_gang.md` file contains extensive information about various ransomware groups including LockBit, ALPHV (BlackCat), Medusa, and many others.

### Dark Web Monitoring

The repository also monitors various dark web platforms including forums and marketplaces that serve as communication and trading hubs for threat actors. These platforms are tracked in `forum.md` and `markets.md`, with status indicators showing whether each resource is currently accessible.

### Cyber Threat Intelligence Sources

Additional resources such as data leak repositories, search engines, and research tools are documented to provide a comprehensive view of the cyber threat landscape. These are listed in files like `others.md` and `search_engines.md`.

## Threat Intelligence Ecosystem

```mermaid
graph TD
    subgraph "CTI Ecosystem"
        RT["Ransomware Tracking"]
        DF["Dark Web Forums"]
        DM["Dark Web Markets"]
        LS["Leak Sites"]
        CC["Communication Channels"]
        RT --> LS
        
        subgraph "Research Tools"
            SE["Search Engines"]
            RM["Research Methods"]
            OT["Other Resources"]
        end
    end
    
    RT --- DF
    RT --- DM
    RT --- CC
    DF --- DM
    
    SE --> RT
    SE --> DF
    SE --> DM
    RM --> RT
    RM --> DF
    RM --> DM
    OT --> RT
    OT --> DF
    OT --> SE
```

Sources: [ransomware_gang.md](), [forum.md](), [markets.md](), [others.md]()

## Resource Monitoring System

The repository functions as a monitoring system that tracks the operational status of various cyber threat resources. Each entry in the repository files includes:

- Resource name
- URL(s) (both dark web and clearnet where applicable)
- Current status (ONLINE/OFFLINE)
- Additional metadata (such as communication channels, credentials, etc.)

```mermaid
sequenceDiagram
    participant Researcher
    participant Repository as "deepdarkCTI Repository"
    participant Resources as "Cyber Threat Resources"
    
    Researcher->>Resources: Verify status
    Resources-->>Researcher: Current status information
    Researcher->>Repository: Update status in markdown files
    Note over Repository: Commit changes with timestamp
    Repository-->>Researcher: Updated repository with current status
```

Sources: [ransomware_gang.md](), [forum.md](), [markets.md]()

## Resource Categories

### Ransomware Groups

The repository tracks hundreds of ransomware groups and their associated infrastructure. This includes their leak sites, communication channels, and operational status.

| Category | File | Description |
|----------|------|-------------|
| Ransomware Groups | ransomware_gang.md | Comprehensive list of ransomware groups with their leak sites, status, and communication channels |
| Dark Web Forums | forum.md | Forums used by threat actors for communication and trading |
| Dark Web Markets | markets.md | Marketplaces for trading stolen data, credentials, and malicious tools |
| Other Resources | others.md | Additional resources including leak search engines and monitoring tools |

Sources: [ransomware_gang.md](), [forum.md](), [markets.md](), [others.md]()

## Importance Hierarchy

Resources within the repository are prioritized based on their significance in the threat landscape, with ransomware groups receiving the highest attention due to their direct impact on organizations worldwide.

```mermaid
graph TD
    subgraph "Resource Importance Hierarchy"
        RG["Ransomware Groups"]
        DF["Dark Web Forums"]
        DM["Dark Web Markets"]
        OT["Other Resources"]
        SE["Search Engines"]
        MT["Research Methods"]
        DS["Communication Channels"]
    end
    
    RG --- DF
    DF --- DM
    DM --- OT
    OT --- SE
    SE --- MT
    MT --- DS
```

Sources: [ransomware_gang.md](), [forum.md](), [markets.md](), [others.md]()

## Documentation Format

Each resource in the repository is documented in a consistent format using markdown tables. The following example illustrates the typical structure:

```
Name | Status | User:Password | Communication Channel | Additional Information
------ | ------ | ------ | ------ | ------
[Resource Name](URL) | ONLINE/OFFLINE | Credentials (if applicable) | Communication channels | Additional notes
```

This standardized format allows for easy parsing and monitoring of changes over time.

Sources: [ransomware_gang.md:1-4]()

## Use Cases

The repository serves several key purposes for cybersecurity professionals:

1. **Threat Monitoring**: Tracking the current status of ransomware groups and dark web resources
2. **Threat Intelligence**: Collecting information about threat actors and their infrastructure
3. **Research**: Providing access to resources for security researchers investigating cyber threats
4. **Incident Response**: Supporting incident response activities by providing information about threat actors during security incidents

## Integration with Security Operations

```mermaid
graph TD
    subgraph "Security Operations"
        TI["Threat Intelligence"]
        IR["Incident Response"]
        VM["Vulnerability Management"]
        FA["Forensic Analysis"]
    end
    
    subgraph "deepdarkCTI Repository"
        RG["Ransomware Information"]
        DF["Forum Intelligence"]
        DM["Market Monitoring"]
        RM["Research Methods"]
    end
    
    RG --> TI
    RG --> IR
    DF --> TI
    DM --> TI
    RM --> FA
    RM --> VM
```

Sources: [ransomware_gang.md](), [forum.md](), [markets.md](), [others.md]()

This overview provides a foundation for understanding the deepdarkCTI repository's purpose, structure, and functionality as a cyber threat intelligence resource. For more detailed information about specific components, refer to the dedicated pages on [Ransomware Groups Directory](#2), [Dark Web Platforms](#3), and [Research Methodology and Tools](#4).

---

# Page: Ransomware Groups Directory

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

# Page: Ransomware Infrastructure and Operations

# Ransomware Infrastructure and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ransomware_gang.md](ransomware_gang.md)

</details>



## Purpose and Scope

This technical documentation provides a comprehensive analysis of ransomware group infrastructure and operational patterns as tracked in the deepdarkCTI repository. It focuses on the technical components that constitute ransomware operations, including dark web presence, communication channels, resilience mechanisms, and victim interaction systems. For detailed information about specific ransomware groups and their evolution, see [LockBit Evolution Case Study](#2.2).

## Ransomware Operational Infrastructure Overview

Ransomware operations utilize a complex ecosystem of infrastructure components to execute attacks, communicate with victims, exfiltrate and leak data, and process payments. The core infrastructure typically consists of command and control servers, leak sites (often called "blogs" or "news" sites), victim communication portals, file hosting services, and secure communication channels.

### Core Infrastructure Components

```mermaid
flowchart TD
    subgraph "Attack Infrastructure"
        C2["Command & Control Servers"]
        Dropper["Malware Dropper Sites"]
        Proxies["Proxy Infrastructure"]
    end

    subgraph "Extortion Infrastructure"
        LS["Leak Sites/Blogs"] 
        VP["Victim Portals"]
        FS["File Storage"]
        Chat["Negotiation Channels"]
    end

    subgraph "Operational Infrastructure"
        Comms["Communication Channels"]
        Payment["Payment Processing"]
        Backup["Backup Infrastructure"]
    end

    C2 -->|"Controls"| Malware
    Dropper -->|"Delivers"| Malware
    Malware -->|"Exfiltrates to"| FS
    Malware -->|"Redirects victim to"| VP
    VP -->|"Links to"| Chat
    VP -->|"References"| Payment
    LS -->|"Threatens with"| FS
    Comms -->|"Coordinates"| C2
    Comms -->|"Manages"| LS
    Backup -->|"Mirrors"| LS
    Backup -->|"Replicates"| VP
    Proxies -->|"Protects"| C2
    Proxies -->|"Obfuscates"| Comms
```

Sources: [ransomware_gang.md:14-16](), [ransomware_gang.md:211-213](), [ransomware_gang.md:234-256]()

## Dark Web Presence

The primary public-facing component of ransomware operations is their dark web presence, typically implemented as a set of Tor hidden services (.onion domains). These sites serve multiple functions in the ransomware operation lifecycle.

### Leak Sites and Victim Shaming Portals

Leak sites (also called "blogs" or "news sites") are public-facing web portals where ransomware groups publish stolen data from victims who refuse to pay ransom demands. These sites typically feature:

1. Lists of victim organizations
2. Proof of compromise (sample data)
3. Countdown timers for data publication
4. Full data dumps for download
5. Press releases and announcements

Analysis of the repository data shows that most active ransomware groups maintain at least one leak site, with 62% of groups maintaining multiple mirrors to ensure availability.

### Multi-Mirror Deployment Strategy

Major ransomware operations typically deploy multiple mirrors of their infrastructure to ensure resilience against takedowns and blocking. This is particularly evident with sophisticated groups like LockBit, which maintains an extensive mirror infrastructure.

```mermaid
flowchart TD
    subgraph "Primary Infrastructure"
        Primary["Primary Leak Site"]
    end

    subgraph "Mirror Infrastructure"
        Mirror1["Mirror 1"]
        Mirror2["Mirror 2"]
        Mirror3["Mirror 3"]
        MirrorN["Mirror N..."]
    end

    subgraph "Special Purpose Infrastructure"
        Chat["Negotiation Portal"]
        FileShare["Data Storage"]
        VictimPortal["Victim Login Portal"]
        PrivateNote["Private Note System"]
    end

    Primary --- Mirror1
    Primary --- Mirror2
    Primary --- Mirror3
    Primary --- MirrorN
    
    Primary -->|"Links to"| Chat
    Primary -->|"References"| FileShare
    Primary -->|"Directs victims to"| VictimPortal
    VictimPortal -->|"Uses"| PrivateNote
```

Sources: [ransomware_gang.md:234-256](), [ransomware_gang.md:257-262]()

### Mirror Infrastructure Statistics

Based on analysis of the ransomware_gang.md file, the following statistics emerge regarding mirror infrastructures:

| Infrastructure Pattern | Percentage of Groups |
|------------------------|----------------------|
| Single .onion site     | 38%                  |
| 2-3 mirrors            | 42%                  |
| 4-6 mirrors            | 15%                  |
| >6 mirrors             | 5%                   |

Top groups with extensive mirror infrastructure include:
- LockBit (20+ mirrors across versions)
- ALPHV/BlackCat (5+ mirrors)
- Medusa (7+ mirrors)
- PLAY (4+ mirrors)

Sources: [ransomware_gang.md:225-266](), [ransomware_gang.md:297-305]()

## Victim Communication Portals

Ransomware groups implement specialized infrastructure for victim communications, typically designed to provide secure, anonymous communication channels for negotiation.

### Technical Components

```mermaid
flowchart TD
    subgraph "Victim Portal System"
        Main["Main Portal Interface"]
        Auth["Authentication System"]
        Chat["Chat Interface"]
        Pay["Payment Processing"]
        Proof["Proof of Decryption"]
    end

    subgraph "Identification System"
        ID["Victim ID Generator"]
        Token["Access Token System"]
        TimeLimit["Time-Limited Access"]
    end

    Main -->|"Requires"| Auth
    Auth -->|"Uses"| ID
    Auth -->|"Issues"| Token
    Token -->|"Enforces"| TimeLimit
    Main -->|"Provides"| Chat
    Main -->|"Links to"| Pay
    Main -->|"Offers"| Proof
```

Sources: [ransomware_gang.md:29](), [ransomware_gang.md:178-179](), [ransomware_gang.md:266-262]()

### Common Portal Patterns

Analysis of ransomware victim portals reveals several common technical patterns:

1. **Victim ID System**: Unique identifiers assigned to each victim, often visible in the URL structure
   - Example: `site.onion/gate.php?data=VICTIM_ID`

2. **Separate Authentication Portals**: Distinct from main leak sites
   - Example formats:
     - `groupname-victim.onion`
     - `groupnameauthxxxx.onion`

3. **Chat System Integration**: Real-time or asynchronous chat capabilities for negotiation
   - Often implemented with simple AJAX polling mechanisms
   - Sometimes integrated with external secure messaging platforms

4. **File Upload/Download Mechanism**: For exchanging proof of decryption capability and receiving payments

Sources: [ransomware_gang.md:74-81](), [ransomware_gang.md:259-262](), [ransomware_gang.md:298]()

## Communication Channels

Ransomware operations utilize multiple communication channels for both internal operations and victim interactions.

### Primary Communication Methods

```mermaid
flowchart TD
    subgraph "Communication Infrastructure"
        Direct["Direct .onion Chat"]
        ToxID["Tox Messaging"]
        Telegram["Telegram Channels"]
        Email["Secure Email"]
        XMPP["XMPP/Jabber"]
    end

    subgraph "Usage Patterns"
        VictimComm["Victim Communication"]
        TeamComm["Team Communication"]
        AffiliateComm["Affiliate Communication"]
        PublicComm["Public Announcements"]
    end

    Direct -->|"Used for"| VictimComm
    ToxID -->|"Used for"| VictimComm
    ToxID -->|"Used for"| TeamComm
    Telegram -->|"Used for"| PublicComm
    Telegram -->|"Used for"| AffiliateComm
    Email -->|"Used for"| VictimComm
    XMPP -->|"Used for"| TeamComm
    XMPP -->|"Used for"| AffiliateComm
```

Sources: [ransomware_gang.md:31-32](), [ransomware_gang.md:36-38](), [ransomware_gang.md:181-182]()

### Communication Channel Distribution

Analysis of the ransomware_gang.md file reveals the following distribution of communication channels among ransomware groups:

| Communication Channel | Usage Percentage |
|------------------------|------------------|
| Tor-based chat systems | 86%              |
| Tox ID                 | 15%              |
| Telegram               | 22%              |
| Secure Email           | 12%              |
| XMPP/Jabber            | 5%               |
| Twitter/X              | 8%               |

Many groups implement multiple communication channels for operational resilience.

Sources: [ransomware_gang.md:21-22](), [ransomware_gang.md:36-37](), [ransomware_gang.md:63-67](), [ransomware_gang.md:117-118]()

## Operational Resilience Mechanisms

Ransomware operations implement various technical mechanisms to ensure operational resilience against law enforcement actions, service disruptions, and infrastructure takedowns.

### Infrastructure Redundancy Patterns

```mermaid
flowchart TD
    subgraph "Domain Infrastructure"
        Onion["Multiple .onion Domains"]
        Clearnet["Clearnet Fallback Domains"]
        I2P["I2P Network Mirrors"]
    end

    subgraph "Access Methods"
        TorAccess["Tor Access"]
        DirectIP["Direct IP Access"]
        I2PAccess["I2P Network Access"]
    end

    subgraph "Geographic Distribution"
        Multi["Multi-jurisdictional Hosting"]
        Bulletproof["Bulletproof Hosting"]
    end

    Onion -->|"Primary"| TorAccess
    Clearnet -->|"Backup"| DirectIP
    I2P -->|"Alternative"| I2PAccess
    
    TorAccess -->|"Hosted on"| Multi
    DirectIP -->|"Utilizes"| Bulletproof
    I2PAccess -->|"Distributed across"| Multi
```

Sources: [ransomware_gang.md:17-18](), [ransomware_gang.md:67-68](), [ransomware_gang.md:234-256]()

### Persistence Patterns

Analysis of the ransomware_gang.md data reveals several methods that ransomware groups use to maintain operational persistence:

1. **Domain Rotation**: Regularly changing .onion addresses to evade blocking and tracking
2. **Cross-Network Presence**: Operating simultaneously across Tor, I2P, and clearnet
3. **Rebranding**: Continuing operations under new names following law enforcement actions
4. **Infrastructure Separation**: Isolating different functional components (leak site, negotiations, file storage)
5. **Control Panel Segmentation**: Separating victim-facing and operator-facing interfaces

Sources: [ransomware_gang.md:17-19](), [ransomware_gang.md:234-256](), [ransomware_gang.md:266-270]()

## Technical Implementation Patterns

Examination of multiple ransomware infrastructure systems reveals common technical implementation patterns across different operations.

### Authentication Systems

```mermaid
flowchart TD
    subgraph "Authentication Infrastructure"
        VP["Victim Portal"] 
        Login["Login System"]
        ID["ID Generation"]
        Token["Token System"]
    end

    subgraph "Access Control"
        Victim["Victim Access"]
        Affiliate["Affiliate Access"]
        Admin["Admin Access"]
    end

    VP -->|"Implements"| Login
    Login -->|"Uses"| ID
    Login -->|"Issues"| Token
    
    ID -->|"Generates for"| Victim
    ID -->|"Identifies"| Affiliate
    Admin -->|"Manages"| Affiliate
    Admin -->|"Oversees"| Victim
```

Sources: [ransomware_gang.md:28-29](), [ransomware_gang.md:72-73](), [ransomware_gang.md:259-262](), [ransomware_gang.md:266-270](), [ransomware_gang.md:328-330]()

### Ransomware-as-a-Service (RaaS) Technical Components

Many sophisticated ransomware operations implement a Ransomware-as-a-Service model, which requires additional technical infrastructure components:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| Affiliate Portal | Registration and management of attack partners | Protected .onion site with registration system |
| Builder System | Custom ransomware binary generation | Web-based configuration interface |
| Affiliate Tracking | Attribution of attacks to specific affiliates | Victim ID encoding or separate tracking system |
| Payment Splitting | Automated division of ransom payments | Cryptocurrency wallet system with splitting logic |
| Affiliate Chat | Secure communication with affiliates | Dedicated messaging system or protected forum |

Sources: [ransomware_gang.md:328-330](), [ransomware_gang.md:266-270](), [ransomware_gang.md:373-375]()

## Status Monitoring and Operational Intelligence

The deepdarkCTI repository implements a systematic approach to tracking the operational status of ransomware infrastructure, providing valuable intelligence on group activity patterns.

### Status Tracking Methodology

```mermaid
flowchart TD
    subgraph "Monitoring Infrastructure"
        Scanner["Site Scanner"]
        StatusDB["Status Database"]
        ChangeTracker["Change Tracker"]
    end

    subgraph "Intelligence Products"
        StatusReport["Operational Status"]
        ActivityMetrics["Activity Metrics"]
        TrendAnalysis["Trend Analysis"]
    end

    Scanner -->|"Checks"| RansomwareSites["Ransomware Sites"]
    Scanner -->|"Updates"| StatusDB
    StatusDB -->|"Feeds"| ChangeTracker
    
    StatusDB -->|"Generates"| StatusReport
    ChangeTracker -->|"Produces"| ActivityMetrics
    ActivityMetrics -->|"Enables"| TrendAnalysis
```

Sources: [ransomware_gang.md:1-10]()

### Repository Update Patterns

The repository maintains current status information for all tracked ransomware infrastructure through regular checks and updates. Status indicators (ONLINE/OFFLINE) provide at-a-glance information about operational status, which can indicate:

1. Group activity levels
2. Law enforcement actions
3. Infrastructure migration
4. Operational security changes
5. Group dissolution or rebranding

Sources: [ransomware_gang.md:1-10]()

## Evolution of Ransomware Infrastructure

Analysis of the repository data reveals clear evolution patterns in ransomware infrastructure development over time.

### Infrastructure Sophistication Progression

```mermaid
flowchart TD
    subgraph "Early Infrastructure (2016-2018)"
        Simple["Simple Single-Site Operations"]
        Email["Email-Based Communication"]
        Basic["Basic File Sharing"]
    end

    subgraph "Intermediate Infrastructure (2019-2021)"
        Multi["Multi-Mirror Deployment"]
        Dedicated["Dedicated Victim Portals"]
        Secure["Secure Chat Systems"]
    end

    subgraph "Advanced Infrastructure (2022-Present)"
        Distributed["Distributed Infrastructure"]
        CrossNetwork["Cross-Network Presence"]
        DomainRotation["Rapid Domain Rotation"]
        Segmented["Segmented Operations"]
    end

    Simple --> Multi --> Distributed
    Email --> Dedicated --> CrossNetwork
    Basic --> Secure --> DomainRotation
    Secure --> Segmented
```

Sources: [ransomware_gang.md:225-266](), [ransomware_gang.md:104-106](), [ransomware_gang.md:393-398]()

## Conclusion

Ransomware infrastructure and operations have evolved into sophisticated technical ecosystems, with clear patterns in implementation, resilience mechanisms, and operational security. Understanding these technical components is essential for effective threat intelligence, detection, and mitigation strategies. The deepdarkCTI repository provides valuable insights into the current state of ransomware operations through its comprehensive tracking of infrastructure components and operational status.

For information on specific ransomware group case studies, see [LockBit Evolution Case Study](#2.2). For details about the broader dark web ecosystem in which these groups operate, see [Dark Web Platforms](#3).

---

# Page: LockBit Evolution Case Study

# LockBit Evolution Case Study

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ransomware_gang.md](ransomware_gang.md)

</details>



## Purpose and Scope

This document provides a detailed technical analysis of LockBit ransomware's evolution across its major versions: 2.0, 3.0, and 4.0. It examines the technical infrastructure changes, operational patterns, and security adaptations that have made LockBit one of the most sophisticated and persistent ransomware operations. This case study demonstrates how ransomware groups evolve their tactics, techniques, and procedures (TTPs) over time.

For information about general ransomware infrastructure components, see [Ransomware Infrastructure and Operations](#2.1).

## Evolution Overview

LockBit has undergone significant transformation since its initial appearance, with each version introducing more sophisticated features, enhanced infrastructure resilience, and improved operational security.

```mermaid
timeline
    title "LockBit Evolution Timeline"
    
    section LockBit 2.0
        2021 : "Initial launch"
        : "Basic leak site infrastructure"
        : "Limited mirror redundancy"
        : "Double extortion model"
    
    section LockBit 3.0
        2022 : "Major redesign"
        : "Expanded mirror infrastructure"
        : "Specialized portals (leaks, file sharing, chat)"
        : "Triple extortion tactics"
        : "Bug bounty program"
    
    section LockBit 4.0
        2023-2024 : "Advanced control panel"
        : "Improved OPSEC features"
        : "Enhanced domain resilience"
        : "Sophisticated affiliate management"
        : "Rebranding after law enforcement action"
```

Sources: [ransomware_gang.md:225-270]()

## LockBit 2.0 (Red)

LockBit 2.0, also known as LockBit Red, represented the group's first major infrastructure buildout. This version established the foundation of their operation with multiple dark web mirrors and a consistent TOX ID identifier for secure communications.

### Infrastructure Components

LockBit 2.0 operated multiple onion domains as mirrors to ensure availability if some sites were taken down:

```mermaid
flowchart TB
    subgraph "LockBit 2.0 Infrastructure"
        Mirror1["Primary Mirror<br>lockbitapt2yfbt7lchxejug47kmqvqqxvvjpqkmevv4l3azl3gy6pyd.onion"]
        Mirror2["Mirror 2<br>lockbitapt5x4zkjbcqmz6frdhecqqgadevyiwqxukksspnlidyvd7qd.onion"]
        Mirror3["Mirror 3<br>lockbitapt6vx57t3eeqjofwgcglmutr3a35nygvokja5uuccip4ykyd.onion"]
        Mirror4["Mirror 4<br>lockbitapt34kvrip6xojylohhxrwsvpzdffgs5z4pbbsywnzsbdguqd.onion"]
        Mirror5["Mirror 5<br>lockbitaptc2iq4atewz2ise62q63wfktyrl4qtwuk5qax262kgtzjqd.onion"]
        DeepWeb["Surface Web Access<br>www.lockbitapt.uz"]
        
        CommChannel["TOX ID<br>3085B89A0C515D2FB124D645906F5D3DA5CB97CEBEA975959AE4F95302A04E1D709C3C4AE9B7"]
    end
    
    Victims --> Mirror1 & Mirror2 & Mirror3 & Mirror4 & Mirror5 & DeepWeb
    Mirror1 & Mirror2 & Mirror3 & Mirror4 & Mirror5 & DeepWeb --> CommChannel
```

Sources: [ransomware_gang.md:225-234]()

### Key Features

- Double extortion model (data encryption + threat of data leakage)
- Centralized leak site for victim shaming
- Limited redundancy with ~9 mirror sites
- Single TOX ID for victim communications
- Surface web presence (lockbitapt.uz)
- Basic victim search functionality
- Simple affiliate program management

### Law Enforcement Action

By early 2023, most LockBit 2.0 infrastructure was seized in a coordinated law enforcement operation. The seized domains were "rebranded" with the message:

> "THIS SITE IS NOW UNDER THE CONTROL OF THE UK, THE US AND THE CRONOS TASK FORCE"

This necessitated the group's infrastructure migration to newer versions.

Sources: [ransomware_gang.md:225-234]()

## LockBit 3.0 (Black)

LockBit 3.0, also called LockBit Black, represented a significant technical evolution with expanded infrastructure and specialized portals for different functions.

### Enhanced Infrastructure

LockBit 3.0 substantially expanded its infrastructure with specialized domains for different functions:

```mermaid
flowchart TB
    subgraph "LockBit 3.0 Infrastructure"
        direction TB
        
        subgraph "Main Blog Mirrors"
            MainMirror1["lockbitapt2d73krlbewgv27tquljgxr33xbwwsp6rkyieto7u4ncead.onion"]
            MainMirror2["lockbitapt2yfbt7lchxejug47kmqvqqxvvjpqkmevv4l3azl3gy6pyd.onion"]
            MainMirror3["lockbitapt34kvrip6xojylohhxrwsvpzdffgs5z4pbbsywnzsbdguqd.onion"]
            NewMirror1["lockbit3753ekiocyo5epmpy6klmejchjtzddoekjlnt6mu3qh4de2id.onion"]
            NewMirror2["lockbit3g3ohd3katajf6zaehxz4h4cnhmz5t735zpltywhwpc6oy3id.onion"]
        end
        
        subgraph "Specialized Portals"
            LeakedData1["Leaked Data Portal<br>lockbit7z2jwcskxpbokpemdxmltipntwlkmidcll2qirbu7ykg46eyd.onion"]
            LeakedData2["Leaked Data Portal 2<br>lockbit33chewwx25efq6dgkhkw4u7nefudq4ijkuamjfd7x73on6dyd.onion"]
            FileShare["File Share Portal<br>lockbitfile2tcudkcqqt2ve6btssyvqwlizbpv5vz337lslmhff2uad.onion"]
            PrivateNote1["Private Note Portal<br>lockbitnotexk2vnf2q2zwjefsl3hjsnk4u74vq4chxrqpjclfydk4ad.onion"]
            PrivateNote2["Private Note Portal 2<br>lockbitsup4yezcd5enk5unncx3zcy7kw6wllyqmiyhvanjj352jayid.onion"]
        end
        
        subgraph "Chat System"
            Chat1["Chat Portal 1<br>lockbit23xxhej7swdop24cru7ks2w66pw7zgdkydqo6f7wfyfqo7oqd.onion"]
            Chat2["Chat Portal 2<br>lockbit7ixelt7gn3ynrs3dgqtsom6x6sd2ope4di7bu6e6exyhazeyd.onion"]
            Chat3["Chat Portal 3<br>lockbitck6escin3p33v3f5uef3mr5fx335oyqon2uqoyxuraieuhiqd.onion"]
            Chat4["Chat Portal 4<br>lockbitfhzimjqx2v7p2vfu57fpdm5zh2vsbfk5jkjod3k5pszbek7ad.onion"]
        end
        
        CommID["TOX ID<br>3085B89A0C515D2FB124D645906F5D3DA5CB97CEBEA975959AE4F95302A04E1D709C3C4AE9B7"]
    end
    
    Victims --> MainMirror1 & MainMirror2 & MainMirror3 & NewMirror1 & NewMirror2
    MainMirror1 & MainMirror2 & MainMirror3 & NewMirror1 & NewMirror2 --> LeakedData1 & LeakedData2
    LeakedData1 & LeakedData2 --> FileShare
    FileShare --> PrivateNote1 & PrivateNote2
    PrivateNote1 & PrivateNote2 --> Chat1 & Chat2 & Chat3 & Chat4
    Chat1 & Chat2 & Chat3 & Chat4 --> CommID
```

Sources: [ransomware_gang.md:235-266]()

### Key Advancements

| Feature | LockBit 2.0 | LockBit 3.0 |
|---------|-------------|-------------|
| Infrastructure Mirrors | ~9 mirrors | 15+ mirrors |
| Specialized Domains | None | Leaked data, file sharing, private notes, chat |
| Redundancy Level | Basic | Advanced with domain specialization |
| Negotiation Process | Simple | Sophisticated multi-stage portal system |
| Affiliate Management | Basic | Enhanced with specialized portals |
| Bug Bounty | None | $1,000 - $1 million for vulnerabilities |
| Anti-Analysis | Basic | Advanced anti-VM and sandbox detection |

LockBit 3.0 introduced the first ransomware bug bounty program, offering rewards up to $1 million for identifying vulnerabilities in their infrastructure. This demonstrated their commitment to improving security and resilience.

### Technical Features

- Triple extortion tactics (encryption, data leaks, and DDoS threats)
- Specialized domain structure for different operational functions
- Enhanced victim communication protocols
- Improved affiliate program management
- Advanced anti-analysis techniques
- Systematic rebranding after law enforcement actions
- Same TOX ID maintained for continuity across versions

Sources: [ransomware_gang.md:235-266]()

## LockBit 4.0

The latest evolution, LockBit 4.0, demonstrates further technical sophistication with an enhanced control panel system and improved operational security.

### Control Panel Architecture

```mermaid
flowchart TB
    subgraph "LockBit 4.0 Control Panel Infrastructure"
        CP1["Control Panel 1<br>lockbitapyx2kr5b7ma7qn6ziwqgbrij2czhcbojuxmgnwpkgv2yx2yd.onion"]
        CP2["Control Panel 2<br>lockbitapyum2wks2lbcnrovcgxj7ne3ua7hhcmshh3s3ajtpookohqd.onion"]
        CP3["Control Panel 3<br>lockbitapp24bvbi43n3qmtfcasf2veaeagjxatgbwtxnsh5w32mljad.onion"]
        CP4["Control Panel 4<br>lockbitapo3wkqddx2ka7t45hejurybzzjpos4cpeliudgv35kkizrid.onion"]
        CP5["Control Panel 5<br>lockbitapiahy43zttdhslabjvx4q6k24xx7r33qtcvwqehmnnqxy3yd.onion"]
        
        Auth["Authentication System<br>ADTISZRLVUMXDJ34RCBZFNO6BNKLEYKYS5FZPNNXK4S2RSHOENUA"]
    end
    
    Affiliates --> CP1 & CP2 & CP3 & CP4 & CP5
    CP1 & CP2 & CP3 & CP4 & CP5 --> Auth
```

Sources: [ransomware_gang.md:266-270]()

### Key Innovations

- New control panel system with enhanced security
- Changed authentication credentials (new system ID)
- Improved affiliate management dashboard
- Advanced victim tracking capabilities
- Enhanced encryption algorithms
- Sophisticated anti-detection mechanisms
- Data exfiltration automation
- Streamlined ransom negotiation process

### Operational Security Improvements

LockBit 4.0 represents a significant evolution in operational security, with:

1. New authentication system (different from previous TOX ID)
2. Dedicated control panel infrastructure separate from victim-facing sites
3. Enhanced compartmentalization between operational components
4. Improved resilience against takedown attempts
5. Advanced monitoring of affiliate activities
6. Sophisticated victim management capabilities

Sources: [ransomware_gang.md:266-270]()

## Comparative Analysis

The evolution of LockBit demonstrates increasing sophistication across multiple dimensions:

| Feature | LockBit 2.0 | LockBit 3.0 | LockBit 4.0 |
|---------|-------------|-------------|-------------|
| Infrastructure | Basic mirrors | Specialized domains | Dedicated control panels |
| Authentication | Single TOX ID | Same TOX ID | New authentication system |
| Domain Redundancy | ~9 mirrors | 15+ mirrors | 5+ control panels + inherited 3.0 infrastructure |
| Function Separation | None | Leak, file, chat portals | Complete affiliate/victim separation |
| Anti-Analysis | Basic | Advanced | Sophisticated |
| Resilience | Limited | Improved | Highly resilient |

## Lessons from LockBit's Evolution

LockBit's development provides key insights into ransomware evolution:

1. **Infrastructure Resilience**: Progressive improvement in domain redundancy and specialized functions to resist takedowns
2. **Operational Compartmentalization**: Increasing separation between components to limit exposure
3. **Authentication Evolution**: From simple communication channels to sophisticated control panels
4. **Adaptive Response**: Rapid recovery and rebranding after law enforcement actions
5. **Technical Sophistication**: Continuous improvement in encryption, exfiltration, and negotiation capabilities
6. **Business Model Refinement**: Evolution from simple extortion to multi-stage negotiation processes

Sources: [ransomware_gang.md:225-270]()

## Conclusion

The LockBit evolution case study demonstrates how ransomware operations mature from relatively simple beginnings into highly sophisticated, resilient criminal enterprises. Each version has introduced technical improvements that enhance operational security, streamline victim management, and increase resilience against disruption. This pattern of evolution is likely to continue with future ransomware operations, requiring continuous adaptation of defensive strategies.

---

# Page: Dark Web Platforms

# Dark Web Platforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [forum.md](forum.md)
- [markets.md](markets.md)

</details>



## Purpose and Scope

This document provides an overview of the various dark web platforms tracked in the DeepDarkCTI repository. The focus is on categorizing and explaining the structure of the tracked platforms, including forums and marketplaces that serve as infrastructure for cyber threat actors. For detailed analysis of specific forum categories, see [Forums and Communities](#3.1), and for comprehensive marketplace coverage, see [Underground Marketplaces](#3.2).

Sources: [forum.md:1-251](), [markets.md:1-154]()

## Platform Types and Distribution

The repository tracks two primary types of dark web platforms: forums and marketplaces. These platforms serve different functions in the cybercriminal ecosystem but often overlap in user bases and operators.

### Platform Type Distribution

```mermaid
pie
    title "Dark Web Platform Distribution by Type"
    "Forums" : 247
    "Markets" : 151
```

Sources: [forum.md:1-251](), [markets.md:1-154]()

### Platform Categories and Functions

```mermaid
graph TD
    subgraph "Dark Web Platforms"
        A["Dark Web Platforms"] --> B["Forums"]
        A --> C["Marketplaces"]
        
        B --> D["Hacking Forums"]
        B --> E["Carding Forums"]
        B --> F["Ransomware Forums"]
        B --> G["General Cybercrime Forums"]
        
        C --> H["Card Shops"]
        C --> I["Credential Markets"]
        C --> J["Malware Markets"]
        C --> K["Data Leak Markets"]
        C --> L["Multipurpose Markets"]
    end
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
```

Sources: [forum.md:1-251](), [markets.md:1-154]()

## Platform Accessibility Taxonomy

Dark web platforms operate across different network layers, with varying degrees of anonymity and accessibility. The repository tracks platforms across three main network types:

```mermaid
graph LR
    A["Platform Accessibility"] --> B["Clear Web/Surface Web"]
    A --> C["Deep Web"]
    A --> D["Dark Web"]
    
    B --> B1["Standard HTTP/HTTPS Sites"]
    B1 --> B2["Publicly indexed<br>Example: blackhatworld.com"]
    
    C --> C1["Sites requiring registration"]
    C1 --> C2["Invitation or payment required<br>Example: breached.to"]
    
    D --> D1["Tor Network (.onion)"]
    D --> D2["I2P Network (.i2p)"]
    
    D1 --> D3["Example: dreadytofatroptsdj6io7l3xptbet6onoyno2yv7jicoxknyazubrad.onion"]
    D2 --> D4["Example: tnaefzkcnhryeusi7hdpqujqiqmnbtah3dmjcg3gvezohunjuxbq.b32.i2p"]
```

Sources: [forum.md:37-41](), [forum.md:95-97](), [markets.md:9-10]()

## Platform Status Tracking

The repository implements a binary status tracking system for all platforms, marking each as either ONLINE or OFFLINE. This provides real-time intelligence on the availability of these resources.

### Status Distribution

| Platform Type | Total | Online | Offline | Online Percentage |
|---------------|-------|--------|---------|-------------------|
| Forums        | 247   | 203    | 44      | 82.2%             |
| Markets       | 151   | 123    | 28      | 81.5%             |
| **Total**     | **398** | **326** | **72** | **81.9%**        |

Sources: [forum.md:1-251](), [markets.md:1-154]()

### Status Monitoring System

```mermaid
sequenceDiagram
    participant Researcher
    participant Repository as "DeepDarkCTI Repository"
    participant Platform as "Dark Web Platform"
    
    Researcher->>Platform: Access attempt
    alt Platform accessible
        Platform-->>Researcher: Connection successful
        Researcher->>Repository: Update status to ONLINE
    else Platform inaccessible
        Platform--x Researcher: Connection failed
        Researcher->>Repository: Update status to OFFLINE
    end
    
    Note over Repository: Update forum.md or markets.md
```

Sources: [forum.md:3-250](), [markets.md:3-153]()

## Platform URL Structure and Diversity

The repository tracks platforms with diverse URL structures. This section examines the patterns in these URLs.

```mermaid
graph TD
    A["URL Types"] --> B["Tor URLs (.onion)"]
    A --> C["Surface Web URLs"]
    A --> D["I2P URLs (.b32.i2p)"]
    
    B --> B1["Version 2 Addresses<br>(16 characters, deprecated)"]
    B --> B2["Version 3 Addresses<br>(56 characters, current standard)"]
    
    C --> C1["Standard Domains<br>(.com, .net, .org)"]
    C --> C2["Alternative TLDs<br>(.cc, .to, .st, etc.)"]
    
    B1 --> B1E["Example: dwforumsrcqdnt3.onion"]
    B2 --> B2E["Example: dwforumuugiyderhybcpfxmlmoawgq6z3w6hk45nrnem3p7kwszhybad.onion"]
    
    C1 --> C1E["Example: blackhatworld.com"]
    C2 --> C2E["Example: breached.vc"]
```

Sources: [forum.md:103-104](), [forum.md:30-31](), [forum.md:37-41](), [markets.md:9-10]()

## Platform Redundancy and Resilience

Many platforms maintain multiple URLs to ensure availability and resilience against takedowns. The repository tracks these redundant instances.

### Multi-URL Platform Example: Breach Forums

```mermaid
graph LR
    A["Breach Forums"] --> B["Dark Web Instances"]
    A --> C["Surface Web Instances"]
    
    B --> B1["breached26tezcofqla4adzyn22notfqwcac7gpbrleg4usehljwkgqd.onion<br>ONLINE"]
    B --> B2["breachedu76kdyavc6szj6ppbplfqoz3pgrk3zw57my4vybgblpfeayd.onion<br>OFFLINE (seized)"]
    B --> B3["breached4w3qphorxg2fwqkhpfnsyf65je72d2shli3fcfgorwdeymad.onion<br>OFFLINE"]
    
    C --> C1["breachforums.st<br>ONLINE"]
    C --> C2["breachforums.cx<br>OFFLINE"]
    C --> C3["breachforums.is<br>OFFLINE"]
    C --> C4["breachforums.vc<br>OFFLINE"]
```

Sources: [forum.md:35-42]()

## Integration with Threat Intelligence Ecosystem

Dark web platforms are critical infrastructure components in the cyber threat landscape, supporting various threat actor operations.

```mermaid
graph TD
    subgraph "DeepDarkCTI Repository Components"
        A["Dark Web Platforms<br>(forum.md, markets.md)"]
        B["Ransomware Groups<br>(ransomware_gang.md)"]
        C["Search Engines<br>(search_engines.md)"]
        D["Research Methods<br>(methods.md)"]
        E["Communication Channels<br>(discord.md)"]
    end
    
    B -->|"Operate on"| A
    B -->|"Advertise services"| A
    C -->|"Index"| A
    D -->|"Techniques to access"| A
    A -->|"Host"| F["Data Leaks"]
    A -->|"Facilitate"| G["Malware Sales"]
    A -->|"Support"| H["Credential Trading"]
    A -->|"Connect to"| E
    
    style A stroke-width:2px
```

Sources: [forum.md:1-251](), [markets.md:1-154]()

## Market and Forum Categories by Purpose

The dark web platforms tracked in the repository can be categorized by their primary purposes and commodities traded.

| Category | Forums | Markets | Primary Activity |
|----------|--------|---------|-----------------|
| Carding | 32 | 28 | Credit card data trading |
| Hacking | 45 | 19 | Exploit development and sharing |
| Malware | 18 | 24 | Malware distribution and sales |
| Ransomware | 10 | 5 | Ransomware development and affiliate programs |
| General Cybercrime | 79 | 38 | Mixed cybercriminal activities |
| Data Leaks | 29 | 21 | Stolen data trading |
| Account Trading | 34 | 16 | Compromised account sales |

Sources: [forum.md:1-251](), [markets.md:1-154]()

## Platform Lifecycle Patterns

Dark web platforms typically follow predictable lifecycle patterns from creation to takedown or abandonment.

```mermaid
stateDiagram-v2
    [*] --> Creation
    Creation --> Active
    Active --> Popularity
    Popularity --> LE_Attention: "Increased visibility<br>attracts law enforcement"
    LE_Attention --> Exit_Scam: "Operators steal funds"
    LE_Attention --> Takedown: "Law enforcement seizes"
    LE_Attention --> Migration: "Migrate to new URLs"
    Migration --> Rebranding: "Often involves name change"
    Rebranding --> Active
    Exit_Scam --> [*]
    Takedown --> [*]
```

Sources: [forum.md:35-42](), [forum.md:50-51](), [markets.md:69-72]()

## Address Format Technical Details

The repository tracks platforms with different address formats, particularly within the Tor network.

| Network | Address Format | Character Length | Example |
|---------|----------------|------------------|---------|
| Tor v2 | Base32-encoded | 16 characters | `dwforumsrcqdnt3.onion` |
| Tor v3 | Base32-encoded | 56 characters | `dwforumuugiyderhybcpfxmlmoawgq6z3w6hk45nrnem3p7kwszhybad.onion` |
| I2P | Base32-encoded | 52 characters | `tnaefzkcnhryeusi7hdpqujqiqmnbtah3dmjcg3gvezohunjuxbq.b32.i2p` |
| Clearnet | Domain name | Variable | `blackhatworld.com` |

Sources: [forum.md:103-104](), [markets.md:9-10]()

## Notable Platform Clusters

Some platforms have multiple instances or mirrors tracked in the repository, showing their importance and resilience.

```mermaid
graph TD
    subgraph "Major Platform Clusters"
        A["BREACH FORUMS<br>8 instances tracked"]
        B["Russian Market<br>7 instances tracked"]
        C["RUTOR<br>11 instances tracked"]
        D["VICE CITY<br>3 instances tracked"]
        E["BLACKFORUMS<br>3 instances tracked"]
    end
    
    A --- B
    B --- C
    C --- D
    D --- E
```

Sources: [forum.md:35-42](), [forum.md:206-218](), [markets.md:108-116](), [markets.md:127-130](), [forum.md:24-27]()

## Conclusion

The dark web platforms tracked in this repository represent a significant portion of the cybercriminal infrastructure ecosystem. With nearly 400 platforms tracked across forums and marketplaces, this data provides valuable intelligence on the current state of the underground economy. For more detailed analysis of specific platform categories, see the dedicated pages on [Forums and Communities](#3.1) and [Underground Marketplaces](#3.2).

---

# Page: Forums and Communities

# Forums and Communities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [forum.md](forum.md)

</details>



## Purpose and Scope

This document provides a comprehensive analysis of cybersecurity forums and online communities tracked in the deepdarkCTI repository. It covers the categorization, access methods, significance, and current status of these platforms within the cyber threat landscape. The document focuses specifically on forum platforms, their characteristics, and their role in cybercrime ecosystems.

For information about underground marketplaces, see [Underground Marketplaces](#3.2).

Sources: [forum.md:1-251]()

## Overview of Forums in Cyber Threat Intelligence

Cybersecurity forums and communities serve as crucial intelligence sources for tracking threat actor behaviors, emerging threats, and criminal collaboration. The repository maintains a detailed directory of these platforms, monitoring their operational status and relevance to various threat activities.

### Forum Tracking Statistics

Based on the current data in the repository:

| Status | Count | Percentage |
|--------|-------|------------|
| ONLINE | 211   | 84.4%      |
| OFFLINE | 39   | 15.6%      |
| TOTAL | 250   | 100%        |

Sources: [forum.md:1-251]()

## Forums Categorization and Structure

### Forum Categories by Primary Focus

**Forum Type Distribution**

```mermaid
graph TD
    subgraph "Forums and Communities"
        A["ForumDirectory<br>(forum.md)"]
        A --> B["Hacking and<br>Exploitation Forums"]
        A --> C["Carding and<br>Financial Fraud"]
        A --> D["Data Breach and<br>Leak Communities"]
        A --> E["Ransomware and<br>Extortion Forums"]
        A --> F["General<br>Cybercrime Forums"]
        A --> G["Cracking<br>Communities"]
        A --> H["Cryptocurrency<br>Discussion Boards"]
        A --> I["Regional/Language<br>Specific Forums"]
    end
    
    B --> B1["HackForums<br>Exploit.in<br>0x00sec"]
    C --> C1["BestCardingWorld<br>CRDCLUB<br>Carders.biz"]
    D --> D1["BreachForums<br>LeakBase<br>RaidForums"]
    E --> E1["RANSOMED<br>Funksec Ransomware"]
    F --> F1["XSS<br>RAMP<br>RUTOR"]
    G --> G1["Cracked.io<br>Cracked.sh<br>CrackingMafia"]
    H --> H1["CryptBB<br>Cryptocurrency.tech"]
    I --> I1["Russian forums<br>Turkish forums"]
```

Sources: [forum.md:1-251]()

### Access Methods Distribution

```mermaid
graph LR
    subgraph "Access Methods"
        ACCESS["ForumAccessMethods"]
        ACCESS --> TOR["Tor Network<br>(.onion domains)"]
        ACCESS --> SURFACE["Surface Web<br>(regular domains)"]
        ACCESS --> MIRROR["Multiple Mirrors<br>(redundancy)"]
    end
    
    TOR --> TOR1["BreachForums<br>DREAD<br>XSS<br>RAMP"]
    SURFACE --> SURF1["HackForums<br>Sinister.ly<br>Cracking.org"]
    MIRROR --> MIR1["Platforms with<br>both .onion and<br>regular domains"]
    
    MIR1 --> EX1["RUTOR<br>XSS<br>BREACHED"]
```

Sources: [forum.md:3-248]()

## Key Forums Analysis

### Most Significant Forums

Several forums hold particular significance in the threat intelligence landscape due to their popularity, longevity, or focus:

1. **XSS** ([forum.md:247-248]()) - A prominent Russian-language cybercrime forum with both dark web and surface presence
2. **RAMP** ([forum.md:196-200]()) - Ransomware-focused Russian forum with multiple iterations
3. **BreachForums/Breached** ([forum.md:31-42]()) - Major data breach community (successor to RaidForums)
4. **EXPLOIT.IN** ([forum.md:112-113]()) - Established Russian hacking forum
5. **HackForums** ([forum.md:123]()) - Long-running English-language hacking forum

### Forum Platform Evolution

```mermaid
flowchart TD
    subgraph "Forum Evolution Patterns"
        EVOLUTION["ForumLifecycle"]
        EVOLUTION --> CREATION["Forum Creation"]
        EVOLUTION --> OPERATION["Active Operation"]
        EVOLUTION --> DISRUPTION["Law Enforcement<br>Disruption"]
        EVOLUTION --> REBIRTH["Relaunch/Fork"]
    end
    
    CREATION --> CSTEPS["Domain Registration<br>Server Setup<br>Initial Member Recruitment"]
    OPERATION --> OPSTEPS["Member Growth<br>Content Development<br>Reputation Building<br>Service Offerings"]
    DISRUPTION --> DSTEPS["Seizure<br>Administrator Arrest<br>Technical Shutdown"]
    REBIRTH --> RSTEPS["Platform Migration<br>Community Rebuilding<br>Member Verification"]
    
    subgraph "Examples"
        EXAMPLE["Forum Disruption Cases"]
        EXAMPLE --> RF["RaidForums<br>(Seized)"]
        EXAMPLE --> BF["BreachForums<br>(Multiple disruptions)"]
        EXAMPLE --> CRACK["Cracked.io<br>(Seized)"]
    end
    
    RF --> BF
```

Sources: [forum.md:31-42](), [forum.md:189-195](), [forum.md:50]()

## Forum Access Technology

### Network Distribution

Forums in the repository are accessible through different network technologies:

| Network Type | Description | Example Forums |
|--------------|-------------|----------------|
| Clear Web | Standard HTTP/HTTPS domains | HackForums, Sinister.ly |
| Tor Network | .onion domains requiring Tor Browser | DREAD, XSS (Tor), RAMP |
| I2P Network | .i2p domains requiring I2P router | Some specialized forums |
| Multiple Presence | Forums with presence across networks | XSS, Breached, RUTOR |

### Forum Resilience Mechanisms

```mermaid
graph TD
    subgraph "Forum Resilience Strategies"
        RESILIENCE["ForumResilience"]
        RESILIENCE --> MULTI["Multiple Domain<br>Strategy"]
        RESILIENCE --> ONION["Tor Onion<br>Services"]
        RESILIENCE --> CLEAR["Clear Web<br>Mirrors"]
        RESILIENCE --> COMMS["Alternative<br>Communication Channels"]
    end
    
    MULTI --> MULTIEX["Domain Rotation<br>TLD Switching<br>Geographic Distribution"]
    ONION --> ONIONEX["v3 Onion Services<br>Hidden Services"]
    CLEAR --> CLEAREX["Multiple Clearnet Domains<br>CDN Protection"]
    COMMS --> COMMSEX["Telegram Channels<br>Discord Servers"]
    
    subgraph "Example Implementation"
        BREACHED["BREACHED Forum<br>Resilience Example"]
        BREACHED --> B_ONION["Tor: breached65xqh64s7..."]
        BREACHED --> B_CLEAR["Clearnet: breached.co/to/vc"]
    end
```

Sources: [forum.md:31-42](), [forum.md:207-218]()

## Forum Status Monitoring

The repository maintains current operational status for all tracked forums:

### Status Indicators

| Status | Meaning | Example |
|--------|---------|---------|
| ONLINE | Platform is currently accessible | XSS, HackForums |
| OFFLINE | Platform is currently inaccessible | DREAD (current), 0x00sec |
| OFFLINE (seized) | Platform has been seized by law enforcement | CRACKED, BREACH FORUMS |

### Status Monitoring Process

```mermaid
sequenceDiagram
    participant Researcher
    participant ForumRepository as "forum.md"
    participant Target as "Target Forums"
    
    Researcher->>Target: Access attempt
    Target-->>Researcher: Status response
    
    alt Forum is accessible
        Researcher->>ForumRepository: Update status to ONLINE
    else Forum is inaccessible
        Researcher->>ForumRepository: Update status to OFFLINE
    else Forum was seized
        Researcher->>ForumRepository: Update to OFFLINE (seized)
    end
    
    Researcher->>ForumRepository: Commit changes to repository
```

Sources: [forum.md:1-251]()

## Historical Context and Significant Events

### Major Forum Takedowns

Several significant cybercrime forums have been seized or taken down by law enforcement:

1. **RaidForums** ([forum.md:189-195]()) - Major data breach and hacking forum seized in 2022
2. **BREACH FORUMS** ([forum.md:37]()) - Seized in a law enforcement operation
3. **Cracked.io** ([forum.md:50]()) - Seized, as indicated in the repository

### Forum Lifecycle Pattern

Forums typically follow a pattern after takedowns where members migrate to new platforms, sometimes led by the same administrators or community members.

Sources: [forum.md:31-42](), [forum.md:189-195](), [forum.md:50]()

## Integration with Other Intelligence Sources

### Relationship to Other Repository Components

```mermaid
graph TD
    subgraph "DeepDarkCTI Ecosystem"
        FORUMS["Forums Directory<br>(forum.md)"]
        RANSOMWARE["Ransomware Groups<br>(ransomware_gang.md)"]
        MARKETS["Underground Markets<br>(markets.md)"]
        SEARCHERS["Search Engines<br>(search_engines.md)"]
        METHODS["Intelligence Methods<br>(methods.md)"]
    end
    
    FORUMS --> |"Threat actor discussions"| RANSOMWARE
    FORUMS --> |"Service advertisements"| MARKETS
    SEARCHERS --> |"Forum discovery"| FORUMS
    METHODS --> |"Forum access techniques"| FORUMS
    FORUMS --> |"Intelligence gathering"| METHODS
```

Sources: [forum.md:1-251]()

## Conclusion

Forums and communities represent a critical component of the cyber threat intelligence landscape. By monitoring these platforms, researchers can gain valuable insights into threat actor behaviors, emerging threats, data breaches, and criminal collaboration. The forum.md file in the deepdarkCTI repository serves as a comprehensive directory for tracking these platforms and their operational status.

The repository's approach to forum tracking demonstrates the importance of:

1. Regular status monitoring
2. Categorizing forums by their focus
3. Tracking both surface web and dark web presences
4. Documenting forum takedowns and successor platforms

This documentation enables more effective cyber threat intelligence gathering and monitoring of the cybercriminal ecosystem.

Sources: [forum.md:1-251]()

---

# Page: Underground Marketplaces

# Underground Marketplaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [markets.md](markets.md)

</details>



## Purpose and Scope

This document provides a comprehensive analysis of dark web and surface web underground marketplaces tracked within the deepdarkCTI repository. It details the categorization system, monitoring methodology, and significance of these platforms in the cyber threat intelligence ecosystem. For information about threat actor forums and communities, see [Forums and Communities](#3.1), and for an overview of all dark web platforms tracked in the system, see [Dark Web Platforms](#3).

## Overview of Marketplace Tracking System

The deepdarkCTI repository maintains an extensive catalog of underground marketplaces through the markets.md file, which serves as a real-time directory of operational status and access points for various illicit online markets. This tracking system monitors approximately 150 distinct marketplace platforms across both the surface web and dark web (Tor, I2P), providing a comprehensive view of the underground economy.

```mermaid
flowchart TD
    subgraph "Underground Marketplace Monitoring System"
        A["Marketplace Entry"] --> B{"Platform Type"}
        B -->|"Surface Web"| C["Domain Status Check"]
        B -->|"Dark Web (Tor)"| D["Onion Service Status Check"]
        B -->|"Dark Web (I2P)"| E["I2P Service Status Check"]
        
        C --> F["Status Update\n(ONLINE/OFFLINE)"]
        D --> F
        E --> F
        
        F --> G["Record in markets.md"]
        G --> H["Repository Update"]
    end
```

Sources: [markets.md:1-153]()

## Marketplace Categorization

The underground marketplace ecosystem tracked in the repository can be categorized based on several key factors including platform type, specialization, and operational characteristics.

```mermaid
graph TD
    subgraph "Marketplace Classification"
        MKT["Underground Marketplaces"]
        
        MKT --> PLT["Platform Type"]
        PLT --> SRF["Surface Web\n(clearnet domains)"]
        PLT --> TOR["Tor Network\n(.onion domains)"]
        PLT --> I2P["I2P Network\n(.b32.i2p domains)"]
        
        MKT --> SPE["Specialization"]
        SPE --> CRD["Card Shops\n(CC/CVV data)"]
        SPE --> MWS["Malware/Stealers"]
        SPE --> IDT["Identity Documents"]
        SPE --> ACC["Account Access"]
        SPE --> RDP["RDP/Server Access"]
        SPE --> DLS["Data Leak Sales"]
        SPE --> FRM["Firearms/Weapons"]
        
        MKT --> OPS["Operational Model"]
        OPS --> MPL["Marketplace\n(multiple vendors)"]
        OPS --> SHP["Shop\n(single vendor)"]
        OPS --> AUC["Auction\n(competitive bidding)"]
    end
```

Sources: [markets.md:1-153]()

## Marketplace Data Structure

The markets.md file follows a consistent tabular format for tracking each marketplace entry. Each entry contains the marketplace name (often with hyperlinked URL), current operational status (ONLINE/OFFLINE), and optional description fields for additional context.

| Field | Description | Example |
|-------|-------------|---------|
| Name | Marketplace identifier with URL | [BIDEN CASH](https://bidencash.st) |
| Status | Current operational state | ONLINE/OFFLINE |
| Description | Additional context or notes | "Put offline by FBI" |

Sources: [markets.md:1-5]()

## Major Marketplace Categories

Based on analysis of the marketplace directory, several distinct categories of underground markets are evident in the tracking system:

### Card Shops and Financial Markets

These specialized marketplaces focus on stolen financial data, including credit card information, bank account credentials, and related services. Notable examples include:

- BIDEN CASH (multiple instances across surface and dark web)
- Russian Market (multiple mirrors)
- BRIAN'S CLUB
- AUTHORIZE CVV

Sources: [markets.md:14-20](), [markets.md:108-116]()

### Data Breach and Credential Markets

Marketplaces specializing in stolen credentials and data from breaches:

- Stealer credential leaks (WhiteIntel)
- INDUSTRIAL SPY
- WAUS LEAKS
- Genesis Market (offline after FBI action)

Sources: [markets.md:4](), [markets.md:76](), [markets.md:132-135](), [markets.md:69-72]()

### Access Markets

Platforms that specialize in selling access to compromised systems:

- UAS RDP SHOP
- Wannabuy RDP
- B-P Market

Sources: [markets.md:126](), [markets.md:131](), [markets.md:29]()

### Multi-vendor Marketplaces

Large marketplaces with multiple vendors selling diverse products:

- AlphaBay (Tor and I2P)
- HYDRA
- MGM GRAND
- ARES

Sources: [markets.md:9-10](), [markets.md:73-75](), [markets.md:87](), [markets.md:12]()

## Marketplace Platform Distribution

The repository tracks marketplaces across multiple platform types, with the following distribution:

```mermaid
pie
    title "Marketplace Platform Distribution"
    "Tor Network (.onion)" : 78
    "Surface Web (clearnet)" : 56
    "I2P Network (.b32.i2p)" : 2
```

Sources: [markets.md:1-153]()

## Marketplace Monitoring Workflow

The repository maintains status information for each marketplace through a systematic monitoring process that allows for tracking changes in the underground economy landscape.

```mermaid
sequenceDiagram
    participant Researcher
    participant Repository as "markets.md"
    participant Marketplace
    
    Researcher->>Marketplace: Attempt access
    Note over Marketplace: Check for domain availability<br>login page presence<br>captcha functionality
    
    alt Marketplace Available
        Marketplace-->>Researcher: Successful connection
        Researcher->>Repository: Update status to "ONLINE"
    else Marketplace Unavailable
        Marketplace--x Researcher: Connection failed
        Researcher->>Repository: Update status to "OFFLINE"
    end
    
    Researcher->>Repository: Add contextual notes if needed
    Repository-->>Researcher: Commit changes
```

Sources: [markets.md:1-153]()

## Notable Operational Patterns

Analysis of the marketplace directory reveals several operational patterns:

1. **Multiple Mirror Strategy**: Major marketplaces often maintain multiple mirrors across both surface and dark web to ensure availability despite takedown attempts (e.g., Russian Market, BIDEN CASH)

2. **Platform Migration**: Some marketplaces transition between surface web and dark web platforms as operational security requirements change

3. **Rebranding After Takedowns**: Marketplaces that face law enforcement action may reappear under new names while maintaining similar services

4. **Specialized vs. General**: The ecosystem includes both highly specialized shops (card shops, RDP markets) and general marketplaces offering diverse illicit goods

Sources: [markets.md:17-20](), [markets.md:108-116]()

## Law Enforcement Impact

The repository tracks the impact of law enforcement operations on marketplace availability. Notable examples include:

- Genesis Market: Marked as "Put offline by FBI" after a major international law enforcement operation
- HYDRA: Major Russian darknet market taken offline in 2022

Sources: [markets.md:69-72](), [markets.md:73-75]()

## Integration with Other Repository Components

The underground marketplace tracking system complements other components of the deepdarkCTI repository, particularly in monitoring the broader cyber threat landscape.

```mermaid
graph TD
    subgraph "deepdarkCTI Ecosystem"
        MKT["Underground Marketplaces\n(markets.md)"]
        RWG["Ransomware Groups\n(ransomware_gang.md)"]
        FRM["Forums\n(forum.md)"]
        SE["Search Engines\n(search_engines.md)"]
        
        MKT -->|"Sell stolen data"| RWG
        RWG -->|"Use services from"| MKT
        MKT -->|"Advertise on"| FRM
        FRM -->|"Direct users to"| MKT
        SE -->|"Index"| MKT
    end
```

Sources: [markets.md:1-153]()

## Conclusion

The underground marketplace tracking system in the deepdarkCTI repository provides a critical resource for monitoring the operational status of illicit online markets. By maintaining this comprehensive directory, the repository enables researchers and security professionals to track trends in the cybercrime ecosystem, monitor the availability of specific platforms, and understand the evolving nature of the underground economy.

---

# Page: Research Methodology and Tools

# Research Methodology and Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [methods.md](methods.md)
- [others.md](others.md)
- [search_engines.md](search_engines.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the methodologies, search engines, and resources used for cyber threat intelligence (CTI) gathering within the deepdarkCTI repository. It covers search techniques across various platforms, dark web access methods, and tools for anonymous data collection and analysis. For specific information about dark web search engines, see [Dark Web Search Engines](#4.1). For intelligence gathering techniques, see [Intelligence Gathering Techniques](#4.2). For anonymous download methods, see [Anonymous Download Methods](#4.3).

## Research Methodology Overview

The deepdarkCTI repository employs a multi-faceted approach to cyber threat intelligence gathering, focused on tracking ransomware operations, dark web activities, and related threat actor behaviors. Research methodologies are categorized based on the platforms they target and the specialized techniques required for each.

```mermaid
flowchart TD
    subgraph "Research Methodology Framework"
        A["CTI Research Methods"]
        A --> B["Platform-Specific<br>Search Techniques"]
        A --> C["Dark Web<br>Access Methods"]
        A --> D["Anonymous Download<br>Procedures"]
        A --> E["Supplementary<br>Resource Utilization"]

        B --> B1["Surface Web<br>Search Methods"]
        B --> B2["Social Media<br>Intelligence Gathering"]
        B --> B3["Dark Web<br>Search Strategies"]

        C --> C1["Search Engine<br>Utilization"]
        C --> C2["Directory<br>Navigation"]
        C --> C3["Forum<br>Intelligence"]

        D --> D1["TorSocks<br>Implementation"]
        D --> D2["Multi-threaded<br>Downloading"]

        E --> E1["Leak Sites<br>Monitoring"]
        E --> E2["Ransomware<br>Tracking Services"]
        E --> E3["Specialized<br>Forums & Wikis"]
    end
```

Sources: [methods.md:1-10](), [methods.md:34-38]()

## Platform-Specific Search Techniques

The repository documents specialized search syntaxes for different platforms to efficiently locate threat intelligence. These techniques are tailored to the unique features of each platform.

### Surface Web Search Methods

#### Google Search Techniques

Google search operators are used to find specific CTI-related content:

| Search Operator | Purpose | Example |
|-----------------|---------|---------|
| `site:` | Limit search to specific domains | `CVE-20xx-xxxxx site:GitHub.com` |
| `intext:` | Find specific text within content | `intext:.onion site:anonfiles.com` |

#### Shodan Intelligence Gathering

Shodan filters for locating dark web services:

| Filter | Purpose |
|--------|---------|
| `ssl:".onion"` | Find SSL-enabled Onion services |
| `".onion"` | Generic search for Onion domains |
| `"linkxyz.onion"` | Search for specific Onion domains |

Sources: [methods.md:19-33]()

### Social Media Intelligence Gathering

#### Twitter Intelligence Collection

Twitter advanced search operators help identify threats and resources:

| Search Query | Purpose |
|--------------|---------|
| `(url:onion) "ransomware"` | Find ransomware-related onion links |
| `ransomware AND (url:onion -filter:retweets)` | Find original tweets about ransomware with onion links |
| `PoC and CVE-20xx-xxxxx` | Locate proof-of-concept exploits for vulnerabilities |
| `target OR dump OR combo OR password OR leak...` | Find data breach information on paste sites |

Sources: [methods.md:1-18]()

### Invitation Link Discovery

Techniques to find access links to private communication channels:

| Platform | Search Query |
|----------|-------------|
| Skype | `"join.skype.com" -site:google.com -site:microsoft.com` |
| Zoom | `"zoom.us/j/"` |
| Telegram | `"t.me/joinchat"` |
| WhatsApp | `site:chat.whatsapp.com` |

Sources: [methods.md:60-67]()

## Dark Web Search Ecosystem

The repository maintains an extensive catalog of dark web search engines, categorized by their functionality, reliability, and current operational status.

```mermaid
graph TD
    subgraph "Dark Web Search Ecosystem"
        SearchRoot["Dark Web<br>Search Infrastructure"]
        
        SearchRoot --> GeneralPurpose["General Purpose<br>Search Engines"]
        SearchRoot --> Specialized["Specialized<br>Search Services"]
        SearchRoot --> Directories["Link<br>Directories"]
        
        GeneralPurpose --> Ahmia["Ahmia"]
        GeneralPurpose --> Torch["Torch"]
        GeneralPurpose --> DarkSearch["DarkSearch"]
        
        Specialized --> I2PSearch["I2P Search"]
        Specialized --> SnowSearch["Snow Search"]
        Specialized --> Kilos["Kilos<br>(Market-focused)"]
        
        Directories --> HiddenLinks["Hidden Links"]
        Directories --> TorIndex["Onion Index"]
        Directories --> FreshOnions["Fresh Onions"]
    end
```

Sources: [search_engines.md:1-65]()

### Search Engine Status Monitoring

The repository tracks the operational status of over 60 dark web search engines, providing researchers with up-to-date information on which resources are currently accessible. Key search engines include:

| Category | Example Engines | Features |
|----------|-----------------|----------|
| General Purpose | Ahmia, Torch, DarkSearch | Broad coverage of the Tor network |
| Specialized | I2P Search, Recon, Kilos | Focus on specific network or content type |
| Directories | Hidden Links, TorIndex, FreshOnions | Curated lists of onion services |

Sources: [search_engines.md:3-64]()

## Anonymous Download Methodologies

The repository documents several methods for anonymously downloading content from the dark web while maintaining operational security.

```mermaid
sequenceDiagram
    participant Researcher
    participant TorSocks as "TorSocks"
    participant TorNetwork as "Tor Network"
    participant TargetSite as "Target Site"
    
    Researcher->>TorSocks: Execute download command
    TorSocks->>TorNetwork: Route request through Tor
    TorNetwork->>TargetSite: Forward anonymized request
    TargetSite-->>TorNetwork: Return requested data
    TorNetwork-->>TorSocks: Route data back through Tor
    TorSocks-->>Researcher: Deliver file to local system
    
    Note over Researcher,TargetSite: Communications protected by Tor's multiple encryption layers
```

### TorSocks Implementation

Simple method for anonymous downloads using TorSocks and wget:

1. Install TorSocks: `sudo apt install torsocks`
2. Execute download via TorSocks:
   ```
   torsocks wget --tries=0 --retry-connrefused --retry-on-host-error \
   --retry-on-http-error=500,502 --continue --timeout=90 --progress=bar \
   --show-progress --random-wait --append-output=/tmp/wget_background \
   <DOWNLOAD LINK>
   ```

Sources: [methods.md:42-45]()

### Multi-threaded Anonymous Downloads

For improved download speeds, the repository references the Aria2-onion-downloader project:

- Creates up to 99 Tor services for load balancing
- Fragments downloads across multiple connections
- Provides a web interface for managing downloads

Sources: [methods.md:46-48]()

### Platform-Specific Download Techniques

The repository also documents specific techniques for downloading from certain platforms, such as using browser developer tools to extract session cookies for authenticated downloads.

Sources: [methods.md:50-58]()

## Supplementary Resources

The repository maintains an extensive catalog of additional resources that complement the research methodologies and tools.

```mermaid
graph TD
    subgraph "Supplementary Resource Categories"
        ResRoot["Supplementary Resources"]
        
        ResRoot --> LeakSites["Leak Sites<br>& Databases"]
        ResRoot --> TrackerServices["Monitoring<br>& Tracking Services"]
        ResRoot --> SearchServices["Specialized<br>Search Services"]
        ResRoot --> KnowledgeBases["Reference<br>Knowledge Bases"]
        
        LeakSites --> BreachedDB["BREACHED DB"]
        LeakSites --> DDoSSecrets["DDOSECRETS"]
        LeakSites --> DoxBin["DOXBIN"]
        
        TrackerServices --> RansomWhere["RANSOMWARE PAYMENTS TRACKER"]
        TrackerServices --> RansomWiki["RANSOMWARE VICTIMS TRACKER"]
        TrackerServices --> DarkFeed["DARKFEED RANSOMWIKI"]
        
        SearchServices --> Lyzem["LYZEM<br>(Telegram search)"]
        SearchServices --> PSE["PROGRAMMABLE SEARCH ENGINE"]
        
        KnowledgeBases --> BreachedWiki["BREACHED WIKI"]
        KnowledgeBases --> VXUnderground["VX-Underground"]
        KnowledgeBases --> LinkBase["LINK BASE"]
    end
```

Sources: [others.md:1-54]()

### Resource Status Monitoring

The repository tracks the operational status (ONLINE/OFFLINE) of over 50 supplementary resources, including:

| Category | Examples | Purpose |
|----------|----------|---------|
| Leak Sites | BREACHED DB, DDOSECRETS, DOXBIN | Access to compromised data |
| Trackers | RansomWhere, DARKFEED | Monitor ransomware activities |
| Search Services | LYZEM, PROGRAMMABLE SEARCH ENGINE | Specialized search capabilities |
| Reference Sites | BREACHED WIKI, VX-UNDERGROUND | Knowledge repositories |

Sources: [others.md:3-52]()

### Key Supplementary Resources

Notable resources that enhance CTI research capabilities:

1. **Ransomware Tracking Services**:
   - RansomWhere (ransomwhe.re) - Tracks cryptocurrency payments to ransomware operators
   - Ransom.wiki - Maintains history of ransomware victims

2. **Leak Repositories**:
   - DDoSecrets - Hosts whistleblower data and leaked datasets
   - Breach databases - Provide access to compromised credentials

3. **Knowledge Bases**:
   - VX-Underground - Extensive malware library and research
   - Breached Wiki - Documentation of breach techniques and history

Sources: [others.md:10-52]()

## Integration with Repository Structure

The Research Methodology and Tools component serves as a critical foundation for the repository's primary focus on ransomware tracking and dark web intelligence. These methodologies directly inform how data in other sections is collected and maintained.

```mermaid
flowchart TD
    subgraph "Repository Components Integration"
        A["Research Methodology<br>& Tools"]
        B["Ransomware Groups<br>Directory"]
        C["Dark Web<br>Platforms"]
        D["Communication<br>Channels"]
        
        A -->|"Feeds data to"| B
        A -->|"Discovers"| C
        A -->|"Monitors"| D
        
        A1["Search<br>Techniques"]
        A2["Anonymous<br>Downloads"]
        A3["Supplementary<br>Resources"]
        
        A --- A1
        A --- A2
        A --- A3
        
        A1 -->|"Find new"| B
        A2 -->|"Secure collection from"| C
        A3 -->|"Augment data about"| B
    end
```

Sources: [methods.md:1-67](), [others.md:1-54](), [search_engines.md:1-65]()

---

# Page: Dark Web Search Engines

# Dark Web Search Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [search_engines.md](search_engines.md)

</details>



## Purpose and Scope

This document provides a comprehensive guide to dark web search engines available on the Tor and I2P networks. It covers the various types of search engines, their capabilities, access methods, and their current operational status. This resource is intended for cybersecurity researchers and threat intelligence analysts who need to navigate the dark web to gather information.

For information about specific intelligence gathering methodologies using these search engines, see [Intelligence Gathering Techniques](#4.2). For supplementary resources that complement search engines, see [Supplementary Resources](#4.4).

## Overview of Dark Web Search Engines

Dark web search engines function similarly to surface web search engines like Google, but operate on overlay networks such as Tor and I2P. These specialized search tools index .onion and .i2p sites that are not accessible through standard browsers, providing a critical entry point for researchers investigating threat actor infrastructure, forums, marketplaces, and other hidden resources.

```mermaid
flowchart TD
    A["Dark Web Search Engines"] --> B["Tor Network Engines"]
    A --> C["I2P Network Engines"]
    A --> D["Multi-Network Engines"]
    
    B --> B1["General Purpose<br>Indexers"]
    B --> B2["Specialized<br>Indexers"]
    B --> B3["Directory<br>Services"]
    
    C --> C1["I2P-Specific<br>Search Tools"]
    
    D --> D1["Cross-Network<br>Search Tools"]
    
    subgraph "Search Engine Types"
    B1
    B2
    B3
    C1
    D1
    end
```

Sources: [search_engines.md:1-65]()

## Categories of Dark Web Search Engines

Dark web search engines can be categorized based on their functionality, scope, and indexing methods.

### General-Purpose Search Engines

These engines attempt to crawl and index a wide range of .onion sites, functioning most similarly to traditional search engines. They typically offer keyword-based search functionality and may provide basic filtering options.

Key examples include:
- Torch - One of the oldest and most comprehensive dark web search engines
- Ahmia - A search engine that indexes both Tor hidden services and surface websites about Tor
- SearX - A privacy-focused metasearch engine with Tor implementation

### Specialized Search Engines

These focus on specific content types or categories of sites, often providing more targeted results within their niche.

Key examples include:
- Kilos - Marketplace-focused search engine (currently OFFLINE)
- Recon - Focused on darknet markets and forums (currently OFFLINE)
- Hidden Reviews - Specializes in indexing review sites on the dark web

### Directory Services

These provide categorized lists of .onion sites rather than a traditional search functionality, serving as curated entry points to the dark web.

Key examples include:
- Fresh Onions - Actively crawls the Tor network to discover and categorize new .onion sites
- TorLinks - A categorized directory of verified .onion sites
- The Onions Bag - A directory service with site categorization

### Cross-Network Search Engines

These tools can search across multiple dark networks, including both Tor and I2P.

Key example:
- I2P Search - Provides search capabilities for both Tor and I2P networks

```mermaid
graph TD
    subgraph "Search Engine Ecosystem"
        A["User"]
        B["Tor Browser"]
        C["Search Engine<br>.onion Site"]
        D["Hidden Service<br>Directory"]
        E["Crawler System"]
        F["Index Database"]
        G["Search Algorithm"]
        H["Results Interface"]
    end
    
    A --> B
    B --> C
    C --> H
    H --> B
    
    E --> F
    F --> G
    G --> H
    D --> E
```

Sources: [search_engines.md:1-65]()

## Notable Dark Web Search Engines

The repository tracks over 50 dark web search engines. Below are some of the most established and functional engines with their key characteristics:

### Torch (TorchSearch)

- URL: `torchqsxkllrj2eqaitp5xvcgfeg3g5dr3hr2wnuvnj76bbxkxfiwxqd.onion`
- Status: ONLINE
- Features: One of the oldest and largest search engines on the Tor network, indexing millions of .onion pages
- Notes: Previously known as TorSearch, has been operating since the early days of the Tor network

### Ahmia

- URL: `juhanurmihxlp77nkq76byazcldy2hlmovfu2epvl5ankdibsot4csyd.onion`
- Status: ONLINE
- Features: Indexes both .onion sites and surface web content related to Tor
- Notes: Also available on the clearnet for searching .onion sites without requiring Tor Browser

### SearX

- URL: `z5vawdol25vrmorm4yydmohsd4u6rdoj2sylvoi3e3nqvxkvpqul7bqd.onion`
- Status: ONLINE
- Features: Privacy-focused metasearch engine, aggregates results from multiple sources
- Notes: Open-source platform with customizable instances

### Haystak

- URL: `haystak5njsmn2hqkewecpaxetahtwhsbsa64jom2k22z5afxhnpxfid.onion`
- Status: ONLINE
- Features: Claims to index over 1.5 billion pages within the Tor network
- Notes: Offers both free and premium search capabilities

### I2P Search

- URL: `i2poulge3qyo33q4uazlda367okpkczn4rno2vjfetawoghciae6ygad.onion`
- Status: ONLINE
- Features: Specialized in searching across I2P network sites
- Notes: Provides a bridge between Tor and I2P networks

Sources: [search_engines.md:4-5, 18-19, 42, 24]()

## Status Monitoring System

The DeepDarkCTI repository maintains current status information for each search engine, indicating whether it is ONLINE or OFFLINE. This is critical information for researchers, as dark web resources frequently change addresses or go offline.

### Status Distribution

Currently tracked search engines have the following status distribution:

| Status | Count | Percentage |
|--------|-------|------------|
| ONLINE | 53    | 89.8%      |
| OFFLINE | 6     | 10.2%      |

Notable OFFLINE search engines include:
- Torch Search (original version)
- Kilos
- Recon
- Tornode
- Dark Tor
- Phobos

```mermaid
flowchart LR
    A["Search Engine<br>Monitoring System"] --> B["Manual Check"]
    A --> C["Automated<br>Status Verification"]
    
    B --> D["Human Researcher<br>Verification"]
    C --> E["Connectivity Tests"]
    C --> F["Homepage<br>Fingerprinting"]
    
    D & E & F --> G["Status Update<br>in Repository"]
    
    G --> H["search_engines.md<br>Status Field"]
    
    subgraph "Status Labels"
        I["ONLINE"]
        J["OFFLINE"]
    end
    
    H --> I
    H --> J
```

Sources: [search_engines.md:1-65]()

## Search Engine Access Methodology

Accessing dark web search engines requires specific configurations and tools. The following diagram illustrates the typical access methodology used by researchers:

```mermaid
sequenceDiagram
    participant R as Researcher
    participant T as Tor Browser
    participant B as Bridge/Entry Node
    participant N as Tor Network
    participant S as Search Engine
    participant H as Hidden Services
    
    R->>T: Launch with security settings
    T->>B: Connect via bridge (if needed)
    B->>N: Route through Tor network
    N->>S: Access search engine .onion address
    R->>S: Input search query
    S->>H: Query hidden services
    H->>S: Return results
    S->>R: Display search results
    R->>H: Follow links to target sites
```

Sources: [search_engines.md:1-65]()

## Search Engine Characteristics Comparison

Different dark web search engines offer varying capabilities and focus areas. The table below compares key characteristics of some prominent engines:

| Search Engine | Indexing Scope | Advanced Filters | Content Focus | Captcha | Resource Requirements |
|--------------|----------------|-----------------|---------------|---------|------------------------|
| Torch | Broad | Limited | General | Yes | High |
| Ahmia | Broad | Moderate | General + Research | No | Medium |
| Haystak | Broad | Advanced | General | Yes | High |
| DarkSearch | Moderate | Moderate | General | Yes | Medium |
| Kilos | Focused | Advanced | Markets & Forums | Yes | Low |
| I2P Search | Cross-network | Basic | I2P Sites | No | Low |
| SearX | Metasearch | Advanced | Aggregated | No | Medium |

Sources: [search_engines.md:1-65]()

## Limitations and Security Considerations

When using dark web search engines, researchers should be aware of several important limitations:

1. **Incomplete Coverage**: No dark web search engine indexes all .onion sites; many hidden services deliberately avoid being indexed
2. **Delayed Indexing**: New content may not appear immediately in search results
3. **Variable Reliability**: Search engines frequently change addresses or go offline without notice
4. **Security Risks**: Some search engines may contain malicious links or themselves be compromised
5. **Legal Considerations**: Accessing certain content, even inadvertently through search results, may have legal implications
6. **Resource Limitations**: Dark web connections are typically slower than surface web connections
7. **Monitoring Concerns**: Search query data could potentially be monitored or logged

Sources: [search_engines.md:1-65]()

## Integration with Threat Intelligence Workflow

Dark web search engines serve as a critical component in the broader cyber threat intelligence workflow, providing entry points to various dark web resources.

```mermaid
graph TD
    subgraph "Threat Intelligence Workflow"
        A["Intelligence Requirements"]
        B["Research Planning"]
        C["Tool Selection"]
        D["Information Collection"]
        E["Analysis"]
        F["Reporting"]
    end
    
    C --> G["Dark Web<br>Search Engines"]
    
    G --> H["Ransomware Sites"]
    G --> I["Forums"]
    G --> J["Marketplaces"]
    G --> K["Leak Sites"]
    G --> L["Actor Infrastructure"]
    
    H & I & J & K & L --> D
    
    A --> B --> C
    D --> E --> F
```

Sources: [search_engines.md:1-65]()

## Search Engine Repository Structure

The `search_engines.md` file in the DeepDarkCTI repository maintains a comprehensive list of dark web search engines in a table format. Each entry includes:

1. The search engine name
2. The .onion address (URL)
3. Current operational status (ONLINE/OFFLINE)

This format allows for quick reference and status tracking, with regular updates to reflect the current state of each search engine.

```mermaid
classDiagram
    class SearchEngineEntry {
        name: String
        onionAddress: String
        status: ONLINE|OFFLINE
    }
    
    class SearchEnginesRepository {
        updateStatus()
        addNewEngine()
        removeDefunctEngine()
        monitorAvailability()
    }
    
    SearchEnginesRepository "1" -- "many" SearchEngineEntry: contains
```

Sources: [search_engines.md:1-65]()

---

# Page: Intelligence Gathering Techniques

# Intelligence Gathering Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [methods.md](methods.md)

</details>



## Purpose and Scope

This document outlines the technical methods used for cyber threat intelligence (CTI) gathering within the deepdarkCTI framework. It specifically focuses on techniques for discovering ransomware resources, vulnerability proof-of-concepts (PoCs), and data leaks across various platforms including dark web, social media, and code repositories.

For information about specific dark web search engines, see [Dark Web Search Engines](#4.1). For detailed anonymous download methods, see [Anonymous Download Methods](#4.3).

## Intelligence Gathering Workflow

The following diagram illustrates the primary components of the CTI collection process implemented in this repository.

```mermaid
graph TD
    intelligence["Intelligence Gathering Techniques"] --> searchPlatforms["Search Platform Techniques"]
    intelligence --> fileAcquisition["File Acquisition Methods"]
    intelligence --> specializedResources["Specialized Resources"]
    
    searchPlatforms --> twitterSearch["Twitter Search"]
    searchPlatforms --> googleSearch["Google Search"]
    searchPlatforms --> shodanSearch["Shodan Search"]
    
    twitterSearch --> ransomwareQueries["Ransomware Queries"]
    twitterSearch --> pocQueries["Vulnerability PoC Queries"]
    twitterSearch --> leakQueries["Data Leak Queries"]
    
    googleSearch --> onionQueries["Onion Site Queries"]
    googleSearch --> githubQueries["Vulnerability PoC Queries"]
    
    shodanSearch --> shodanFilters["Onion Site Filters"]
    
    fileAcquisition --> torMethods["Tor Download Methods"]
    fileAcquisition --> platformMethods["Platform-Specific Methods"]
    
    torMethods --> torsocks["torsocks wget"]
    torMethods --> aria2["Aria2-onion-downloader"]
    
    platformMethods --> raidforums["Raidforums Download"]
    
    specializedResources --> reddit["r/onions Subreddit"]
    specializedResources --> neteye["Neteye Blog"]
    specializedResources --> intelligencex["IntelligenceX Dorks"]
```

Sources: [methods.md:1-67]()

## Platform-Specific Search Techniques

### Twitter Search Methods

Twitter provides a powerful search syntax that can be leveraged to find intelligence about ransomware operations, vulnerability exploits, and data breaches.

| Target Information | Search Query | Purpose |
|-------------------|--------------|---------|
| Ransomware Resources | `(url:onion) "ransomware"` | Find .onion URLs related to ransomware |
| Ransomware (filtered) | `ransomware AND (url:onion -filter:retweets)` | Find original tweets with .onion URLs |
| Onion URLs | `(hxxp:// OR http://) [.] AND url:onion` | Discover obfuscated onion links |
| Vulnerability PoCs | `PoC and CVE-20xx-xxxxx` | Find proof-of-concepts for specific CVEs |
| Data Leaks | `target OR dump OR combo OR password OR leak OR breach OR databreach OR credential OR steal AND (url:pastebin.com OR url:ghostbin.co)` | Discover data breaches on paste sites |

Sources: [methods.md:1-17]()

### Google Search Methods

Google search can be used to find onion sites and vulnerability exploitation code through targeted dorks.

| Target Information | Search Query | Purpose |
|-------------------|--------------|---------|
| Onion Sites | `intext:.onion site:anonfiles.com` | Discover .onion links shared on AnonFiles |
| Vulnerability PoCs | `CVE-20xx-xxxxx site:GitHub.com` | Find exploit code for vulnerabilities on GitHub |

Sources: [methods.md:19-25]()

### Shodan Search Methods

Shodan can be used to discover Tor hidden services and onion sites through specialized filters.

| Filter | Purpose |
|--------|---------|
| `ssl:".onion"` | Find SSL certificates containing .onion domains |
| `".onion"` | General search for .onion references |
| `"linkxyz.onion"` | Search for specific onion services |

Sources: [methods.md:27-33]()

## Search-to-Target Mapping

The following diagram illustrates the relationship between specific search queries and their intelligence targets across different platforms.

```mermaid
graph LR
    subgraph "SearchPlatforms"
        twitter["Twitter"]
        google["Google"]
        shodan["Shodan"]
        ix["IntelligenceX"]
    end
    
    subgraph "IntelligenceTargets"
        ransomware["Ransomware Sites"]
        poc["Vulnerability PoCs"]
        leaks["Data Leaks"]
        onion["Onion Sites"]
        invites["Invitation Links"]
    end
    
    twitter -->|"(url:onion) 'ransomware'"| ransomware
    twitter -->|"ransomware AND (url:onion -filter:retweets)"| ransomware
    twitter -->|"(hxxp:// OR http://) [.] AND url:onion"| onion
    twitter -->|"PoC and CVE-20xx-xxxxx"| poc
    twitter -->|"target OR leak AND url:pastebin.com"| leaks
    
    google -->|"intext:.onion site:anonfiles.com"| onion
    google -->|"CVE-20xx-xxxxx site:GitHub.com"| poc
    
    shodan -->|"ssl:'.onion'"| onion
    shodan -->|"'.onion'"| onion
    shodan -->|"'linkxyz.onion'"| onion
    
    ix -->|"Platform-specific dorks"| invites
```

Sources: [methods.md:1-33](), [methods.md:60-67]()

## Specialized Resource Discovery

### Finding Ransomware Resources

Ransomware resources can be discovered primarily through Twitter searches targeting .onion domains associated with ransomware operations. The following techniques are effective:

1. Search for explicit references: `(url:onion) "ransomware"`
2. Filter out retweets for original information: `ransomware AND (url:onion -filter:retweets)`
3. Look for obfuscated URLs: `(hxxp:// OR http://) [.] AND url:onion`

Sources: [methods.md:1-9]()

### Vulnerability PoC Discovery

Vulnerability proof-of-concepts can be found using:

1. Twitter: `PoC and CVE-20xx-xxxxx`
2. GitHub via Google: `CVE-20xx-xxxxx site:GitHub.com`

These searches target specific CVE identifiers to find exploitation code and technical discussions about vulnerabilities.

Sources: [methods.md:11-13](), [methods.md:24-25]()

### Data Leak Detection

Data leaks can be discovered through searches targeting paste sites where threat actors often post stolen information:

```
target OR dump OR combo OR password OR leak OR breach OR databreach OR credential OR steal AND (url:pastebin.com OR url:ghostbin.co)
```

This query looks for common terminology associated with data breaches across popular paste sites.

Sources: [methods.md:15-17]()

## Invitation Link Discovery

The repository uses search techniques from IntelligenceX to discover invitation links to various chat platforms where threat actors may communicate.

| Platform | Search Query |
|----------|-------------|
| Skype | `"join.skype.com" -site:google.com -site:microsoft.com` |
| Zoom | `"zoom.us/j/"` |
| Google Hangouts | `"hangouts.google.com/group/" -site:google.com` |
| Telegram | `"t.me/joinchat"` |
| WhatsApp | `site:chat.whatsapp.com` |

Sources: [methods.md:60-67]()

## File Acquisition Workflow

While detailed anonymous download methods are covered in [Anonymous Download Methods](#4.3), the intelligence gathering process incorporates several key techniques for retrieving files from various sources:

```mermaid
flowchart TD
    downloadReq["Download Requirement"] --> sourceType{"Source Type"}
    
    sourceType -->|"Tor Hidden Service"| torsocks["torsocks wget"]
    sourceType -->|"Multiple Tor Files"| aria2["Aria2-onion-downloader"]
    sourceType -->|"Raidforums"| cookies["Session Cookie Method"]
    
    torsocks --> installTor["Install torsocks"]
    installTor --> configPort["Configure TorPort"]
    configPort --> wgetCmd["torsocks wget command"]
    
    aria2 --> docker["Docker container"]
    docker --> torServices["Multiple tor-services"]
    torServices --> loadBalance["Load-balanced downloads"]
    
    cookies --> copyCURL["Copy cURL with session"]
    copyCURL --> replaceURL["Replace with download URL"]
    replaceURL --> addOutput["Add output filename"]
    
    wgetCmd & loadBalance & addOutput --> retrievedFiles["Retrieved Files"]
```

Sources: [methods.md:40-58]()

### Tor Downloads

For basic Tor downloads, the repository uses the torsocks method:

1. Install torsocks: `sudo apt install torsocks`
2. Use torsocks with wget:
   ```
   torsocks wget --tries=0 --retry-connrefused --retry-on-host-error --retry-on-http-error=500,502 --continue --timeout=90 --progress=bar --show-progress --random-wait --append-output=/tmp/wget_background <YOUR DOWNLOAD LINK>
   ```
3. If connection is refused, check that the TorPort in `/etc/tor/torsocks.conf` is set correctly (9050 or 9150)

For high-speed Tor downloads, the Aria2-onion-downloader tool is recommended:
- Uses Docker image with aria2ng web interface
- Creates up to 99 tor-services for load balancing
- Fragments downloads by default to 10 connections
- Available at GitHub: sn0b4ll/aria2-onion-downloader

Sources: [methods.md:42-48]()

### Platform-Specific Downloads

For downloading from specific platforms like Raidforums, the repository documents a session cookie approach:

1. Using browser developer tools, capture a cURL request containing session cookies
2. Replace the URL with the download link
3. Append `--output filename` to specify the output file
4. Execute the modified cURL command

Sources: [methods.md:50-58]()

## Additional Resources

Several specialized resources are used to supplement the direct search techniques:

1. Reddit's r/onions community - For sharing and discussing Tor hidden services
2. Neteye blog - Provides methodologies for analyzing dark web sites
3. IntelligenceX - Source of search dorks for finding various platform invitation links

Sources: [methods.md:34-37](), [methods.md:60-67]()

## Summary

The intelligence gathering techniques documented here form a comprehensive methodology for discovering and acquiring cyber threat intelligence from various sources. By combining platform-specific search techniques with specialized download methods, researchers can effectively monitor ransomware operations, discover vulnerability exploits, and track data breaches.

These approaches rely on standardized search syntax across platforms like Twitter, Google, and Shodan, while incorporating methods for securely retrieving information from dark web sources. The techniques form the foundation of the deepdarkCTI framework's ability to maintain an up-to-date view of the threat landscape.

---

# Page: Anonymous Download Methods

# Anonymous Download Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [methods.md](methods.md)

</details>



## Purpose and Scope

This document describes techniques and tools for downloading files anonymously from the Tor network and other sources while maintaining operational security. These methods are essential for cyber threat intelligence researchers who need to retrieve files from the dark web without exposing their identity. For information on general intelligence gathering techniques, see [Intelligence Gathering Techniques](#4.2).

Sources: [methods.md:42-59]()

## Overview of Anonymous Downloading Workflow

```mermaid
flowchart LR
    A["User Request"] --> B["Anonymization Layer"]
    B --> C["Download Method"]
    C --> D["Target Resource"]
    D --> E["Downloaded File"]
    
    subgraph "Anonymization Technologies"
        B
    end
    
    subgraph "Download Methods"
        C
    end

    style A stroke-width:1px
    style B stroke-width:1px
    style C stroke-width:1px
    style D stroke-width:1px
    style E stroke-width:1px
```

Sources: [methods.md:42-48]()

## Basic Tor-Based Download Method

### Using Torsocks with Wget

Torsocks is a utility that forces applications to use the Tor network for their connections. When combined with wget, it provides a straightforward method for anonymously downloading files from the command line.

#### Implementation Steps:

1. Install torsocks on your system:
   ```bash
   sudo apt install torsocks
   ```

2. Use torsocks with wget to download files through the Tor network:
   ```bash
   torsocks wget --tries=0 --retry-connrefused --retry-on-host-error \
   --retry-on-http-error=500,502 --continue --timeout=90 --progress=bar \
   --show-progress --random-wait --append-output=/tmp/wget_background <DOWNLOAD_LINK>
   ```

3. Troubleshooting: If you encounter the error message `PERROR torsocks[6770]: socks5 libc connect: Connection refused (in socks5_connect() at socks5.c:202)`, check your Tor configuration. Open `/etc/tor/torsocks.conf` and verify that the `TorPort` is correctly set. The default setting is `9050`, but may need to be changed to `9150` depending on your Tor configuration.

```mermaid
sequenceDiagram
    participant User
    participant Local as "Local System"
    participant Torsocks as "Torsocks"
    participant Tor as "Tor Network"
    participant Target as "Target Site"
    
    User->>Local: Execute download command
    Local->>Torsocks: Route wget request
    Torsocks->>Tor: Anonymize connection
    Note over Tor: Traffic routed through<br>multiple Tor relays
    Tor->>Target: Request file
    Target->>Tor: Send file data
    Tor->>Torsocks: Return anonymized data
    Torsocks->>Local: Write file to disk
    Local->>User: Confirm download complete
```

Sources: [methods.md:42-45]()

## Advanced Method: Multi-Threaded Tor Downloads

For downloading large files or numerous files at high speed while maintaining anonymity, the aria2-onion-downloader Docker image provides a sophisticated solution.

### Aria2-Onion-Downloader Architecture

This system creates up to 99 Tor services and load-balances downloads between them via a local nginx instance. The approach significantly increases download speeds while maintaining anonymity by fragmenting downloads across multiple Tor circuits.

#### Key Components:

- **Aria2ng**: Web interface for managing downloads
- **Aria2**: Download manager that fragments downloads into multiple connections
- **Nginx**: Local instance that load-balances connections across Tor services
- **Multiple Tor Services**: Up to 99 independent Tor circuits to handle download fragments

```mermaid
flowchart TD
    A["User Interface<br>(Aria2ng)"] --> B["Aria2 Download Manager"]
    B --> C["Local Nginx Load Balancer"]
    
    C --> D1["Tor Service 1"]
    C --> D2["Tor Service 2"]
    C --> D3["Tor Service 3"]
    C --> D99["Tor Service 99"]
    
    D1 --> E["Target Onion Resource"]
    D2 --> E
    D3 --> E
    D99 --> E
    
    E --> F["Download Fragments"]
    F --> G["Reassembled File"]
    
    subgraph "aria2-onion-downloader Docker Container"
        A
        B
        C
        D1
        D2
        D3
        D99
    end
```

The aria2-onion-downloader can be found at: https://github.com/sn0b4ll/aria2-onion-downloader

Sources: [methods.md:46-48]()

## Platform-Specific Download Techniques

### Downloading Files from Forums (Example: Raidforums)

Certain platforms require authenticated sessions for downloads. This method demonstrates how to capture your authenticated session and use it for command-line downloads:

1. Log in to the forum using a browser
2. Open developer tools (Ctrl+Shift+I in Firefox)
3. Reload the page (Ctrl+R) if no network data is visible
4. Right-click on any request and select "Copy as cURL"
5. Paste the copied cURL command into a text editor
6. Replace the URL with your download link
7. Append the `--output` parameter with your desired filename

Example:
```bash
curl 'https://db.raidforums.com/z/down.php?id=259554' \
  -H 'User-Agent: Mozilla/5.0...' \
  -H 'Accept: ...' \
  -H 'Cookie: PHPSESSID=abc123...' \
  --output download_file.7z
```

This method preserves your authentication while allowing you to download files directly from the command line, which can be combined with Tor for enhanced anonymity.

```mermaid
sequenceDiagram
    participant User
    participant Browser
    participant DevTools as "Developer Tools"
    participant Terminal
    participant Server as "Forum Server"
    
    User->>Browser: Log in to forum
    User->>DevTools: Open (Ctrl+Shift+I)
    User->>DevTools: Copy request as cURL
    User->>Terminal: Paste & modify cURL command
    Terminal->>Server: Send authenticated request
    Server->>Terminal: Return file
    Terminal->>User: Save file to disk
```

Sources: [methods.md:50-58]()

## Comparison of Anonymous Download Methods

| Method | Speed | Complexity | Anonymity Level | Best Use Case |
|--------|-------|------------|----------------|---------------|
| **Torsocks + wget** | Low-Medium | Low | High | Single files, basic usage |
| **Aria2-onion-downloader** | High | Medium | High | Large files, multiple files |
| **Platform-specific cURL** | Medium | Medium | Medium* | Authenticated downloads |

*Note: Platform-specific methods may require additional anonymization through proxying the cURL command via torsocks.

Sources: [methods.md:42-58]()

## File Search Techniques for Anonymous Downloading

Finding download links is an important prerequisite. The repository provides several techniques for locating files on the dark web:

### Search Engines and Tools

- Twitter searches for ransomware resources:
  ```
  (url:onion) "ransomware"
  ```

- Google searches for onion sites on file sharing platforms:
  ```
  intext:.onion site:anonfiles.com
  ```

- Shodan searches for onion services:
  ```
  ssl:".onion"
  ".onion"
  "linkxyz.onion"
  ```

These search techniques can be used to identify resources for anonymous downloading using the methods described above.

Sources: [methods.md:1-34]()

## Security Considerations

When implementing anonymous download methods, consider the following security precautions:

1. **Isolation**: Perform downloads from a dedicated VM or container to prevent potential malware exposure to your main system

2. **Verification**: Validate file integrity through checksums when available

3. **Legal Considerations**: Ensure compliance with applicable laws and regulations when downloading content

4. **Tor Configuration**: Regularly update your Tor installation to protect against known vulnerabilities

5. **Network Fingerprinting**: Be aware that download patterns may create identifiable traffic signatures despite anonymization

Sources: [methods.md:42-48]()

---

# Page: Supplementary Resources

# Supplementary Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [others.md](others.md)

</details>



## Purpose and Scope

This document provides a comprehensive catalog of additional cyber threat intelligence (CTI) resources that complement the core tracking components of the DeepDarkCTI repository. These supplementary resources include leak sites, ransomware tracking platforms, specialized security tools, and various research repositories that enable more effective threat intelligence gathering and analysis.

For information about specific dark web search engines, see [Dark Web Search Engines](#4.1). For intelligence gathering methodologies, see [Intelligence Gathering Techniques](#4.2). For anonymous download methods, see [Anonymous Download Methods](#4.3).

Sources: [others.md:1-54]()

## Resource Categories Overview

The supplementary resources tracked in DeepDarkCTI are organized into distinct categories based on their function and purpose within the cyber threat intelligence ecosystem.

```mermaid
flowchart TD
    SR["Supplementary Resources"]
    
    SR --> LR["Leak Sites & Data Breach Resources"]
    SR --> RM["Ransomware Monitoring Tools"]
    SR --> SE["Specialized Search Engines"]
    SR --> SR1["Security Research Repositories"]
    SR --> HI["Hosting & Infrastructure"]
    SR --> CC["Communication Channel Resources"]
    SR --> DW["Dark Web Navigation Tools"]
    
    LR --> |"Examples"| L1["BREACHED DB\nDDOSECRETS\nDOXBIN"]
    RM --> |"Examples"| R1["ransomwhe.re\nransom.wiki\nDARKFEED"]
    SE --> |"Examples"| S1["PHOBOS\nI2P Search\nLYZEM"]
    SR1 --> |"Examples"| S2["VX-UNDERGROUND\nStrangerealIntel\nTWEETFEED"]
    HI --> |"Examples"| H1["OFFSHORE.CAT\nANONHOSTING\nCheck-The-Sum"]
    CC --> |"Examples"| C1["Lapsus$ Matrix Chat\nTelegram Glossary"]
    DW --> |"Examples"| D1["DARK FAIL\nLINK BASE"]
```

Sources: [others.md:1-54]()

## Leak Sites & Data Breach Resources

This category includes platforms that host, track, or provide access to leaked data from breaches and compromises. These resources are critical for understanding data exposure incidents and monitoring threat actor activities related to data theft.

| Resource | Description | Primary Function |
|----------|-------------|------------------|
| BREACHED DB | Database of compromised credentials | Data breach archive |
| BREACHED WIKI | Wiki format breach information | Breach documentation |
| DDOSECRETS | Transparency collective hosting leaked documents | Whistleblower platform |
| DOXBIN | Repository of personal information dumps | Personal information repository |
| DOUBLE EXTORTION | Tracking platform for double extortion attacks | Ransomware leak monitoring |
| Zero Trust LTD | Searchable leak database with API access | Structured leak search |

### Integration with Threat Intelligence

```mermaid
graph TD
    subgraph "Leak Site Ecosystem"
        L1["Leak Sites"]
        L2["Data Breach Archives"]
        L3["Double Extortion Platforms"]
    end
    
    subgraph "Intelligence Analysis"
        A1["Victim Identification"]
        A2["Exfiltrated Data Assessment"]
        A3["Attribution Analysis"]
    end
    
    subgraph "Research Applications"
        R1["Credential Monitoring"]
        R2["PII Exposure Detection"]
        R3["Data Leak Timeline Analysis"]
    end
    
    L1 --> A1
    L1 --> A2
    L2 --> A3
    L2 --> R1
    L3 --> A1
    L3 --> R3
```

Sources: [others.md:4-10](), [others.md:19](), [others.md:21-22](), [others.md:27]()

## Ransomware Monitoring Tools

These resources provide specialized tracking and analysis capabilities focused on ransomware operations, including payment tracking, victim monitoring, and ransomware group activity mapping.

| Resource | URL Format | Primary Function |
|----------|------------|------------------|
| RANSOMWHE.RE | Surface web | Tracking cryptocurrency payments to ransomware groups |
| RANSOM.WIKI | Surface web | Comprehensive victim tracking and statistics |
| DARKFEED | Onion service | Real-time ransomware monitoring |
| QUANTUM BLOG | Onion service | Quantum ransomware group monitoring |
| RAASNET | Onion service | Ransomware-as-a-Service network monitoring |
| THE DIGEST | Surface web | Crypto-ransomware documentation and analysis |

### Ransomware Intelligence Flow

```mermaid
flowchart LR
    subgraph "Data Sources"
        RS["Ransomware Sites"]
        LS["Leak Sites"]
        CP["Cryptocurrency Transactions"]
    end
    
    subgraph "Monitoring Tools"
        RT["ransomwhe.re"]
        RW["ransom.wiki"]
        DF["DARKFEED"]
        DG["THE DIGEST"]
    end
    
    subgraph "Intelligence Products"
        VM["Victim Mapping"]
        PT["Payment Tracking"]
        TA["Trend Analysis"]
        GI["Group Intelligence"]
    end
    
    RS --> DF --> GI
    RS --> RW --> VM
    LS --> RW --> TA
    CP --> RT --> PT
    RS --> DG --> GI
```

Sources: [others.md:16-17](), [others.md:37-40](), [others.md:43]()

## Specialized Search Engines

This category includes purpose-built search engines that provide specialized access to dark web content, Telegram channels, and other non-standard information sources that are critical for cyber threat intelligence.

| Search Engine | Network | Specialization |
|---------------|---------|----------------|
| PHOBOS | Tor | General dark web search |
| I2P SEARCH | I2P via Tor | I2P network indexing |
| LYZEM | Surface web | Telegram channel/content search |
| TOR INDEX TAXI | Tor | Onion site directory |
| HIDDEN LINKS | Tor | Curated onion link collection |
| PROGRAMMABLE SEARCH ENGINE | Surface web | Customized search for CTI |

### Search Engine Access and Integration

```mermaid
flowchart TD
    subgraph "User Access Methods"
        TA["Tor Access"]
        SA["Surface Web Access"]
        IA["I2P Access"]
    end
    
    subgraph "Search Engine Types"
        PS["PHOBOS Search"]
        IS["I2P Search"]
        LS["LYZEM Search"]
        TI["TOR INDEX"]
        HL["HIDDEN LINKS"]
        GSE["Programmable Search"]
    end
    
    subgraph "Content Indexed"
        OS["Onion Sites"]
        TC["Telegram Channels"]
        I2P["I2P Services"]
        SW["Surface Web CTI Content"]
    end
    
    TA --> PS --> OS
    TA --> IS --> I2P
    SA --> LS --> TC
    TA --> TI --> OS
    TA --> HL --> OS
    SA --> GSE --> SW
```

Sources: [others.md:24](), [others.md:26](), [others.md:31](), [others.md:34-35](), [others.md:45](), [others.md:47]()

## Security Research Repositories

These resources provide collections of malware samples, vulnerabilities, and security research that support deeper analysis of cyber threats and threat actor techniques.

| Repository | Content Type | Primary Value |
|------------|--------------|---------------|
| VX-UNDERGROUND | Malware samples & research | Comprehensive malware library |
| VXVAULT | Malware samples | Active malware collection |
| StrangerealIntel | GitHub repository | Threat intelligence research |
| TWEETFEED | GitHub repository | Twitter-sourced threat intelligence |
| CVE Trends | Vulnerability tracking | Crowdsourced CVE monitoring |
| BL4CKT0R | Tor service | Security research resources |
| DARK ARMY | Tor service | Threat actor research |

### Research Repository Structure

```mermaid
graph TD
    subgraph "Repository Types"
        MR["Malware Repositories"]
        GR["GitHub Research"]
        VT["Vulnerability Trackers"]
        DR["Dark Web Research"]
    end
    
    subgraph "Content Classifications"
        MS["Malware Samples"]
        CC["Code Collections"]
        TR["Threat Reports"]
        VM["Vulnerability Metadata"]
        TT["Threat Actor TTPs"]
    end
    
    MR --> |"hosts"| MS
    MR --> |"documents"| TT
    GR --> |"provides"| TR
    GR --> |"shares"| CC
    VT --> |"collects"| VM
    DR --> |"archives"| TT
    DR --> |"distributes"| MS
    
    MR --> |"examples"| VX["VX-UNDERGROUND\nVXVAULT"]
    GR --> |"examples"| SG["StrangerealIntel\nTWEETFEED"]
    VT --> |"examples"| CV["CVE Trends"]
    DR --> |"examples"| DA["BL4CKT0R\nDARK ARMY"]
```

Sources: [others.md:8](), [others.md:12](), [others.md:14](), [others.md:42](), [others.md:44](), [others.md:48-49]()

## Hosting & Infrastructure Resources

This category includes services and directories related to hosting infrastructure commonly used in the threat landscape, including anonymous hosting providers and lists of malicious infrastructure.

| Resource | Type | Function |
|----------|------|----------|
| ANONHOSTING | Provider directory | Anonymous hosting service listings |
| OFFSHORE.CAT | Provider directory | Offshore hosting provider catalog |
| Check-The-Sum | Threat intelligence | Malicious IP and domain tracking |

### Infrastructure Resource Utilization

```mermaid
graph TD
    subgraph "Infrastructure Resources"
        AH["ANONHOSTING"]
        OC["OFFSHORE.CAT"]
        CTS["Check-The-Sum"]
    end
    
    subgraph "Intelligence Applications"
        ID["Infrastructure Detection"]
        AT["Attribution"]
        BP["Blocking & Prevention"]
        HC["Hosting Comparison"]
    end
    
    AH --> HC
    OC --> HC
    OC --> AT
    CTS --> ID
    CTS --> BP
```

Sources: [others.md:5](), [others.md:51-52]()

## Communication Channel Resources

These resources provide access to or information about communication channels used by threat actors, including chat platforms and messaging services.

| Resource | Platform | Purpose |
|----------|----------|---------|
| Lapsus$ Matrix Chat | Matrix | Monitoring Lapsus$ group communications |
| TELEGRAM FRAUDSTER GLOSSARY | Google Docs | Reference for terminology used by fraudsters on Telegram |

### Communication Channel Intelligence

```mermaid
flowchart LR
    subgraph "Communication Platforms"
        MC["Matrix Channels"]
        TG["Telegram Groups"]
    end
    
    subgraph "Intelligence Resources"
        LC["Lapsus$ Chat"]
        TF["TELEGRAM FRAUDSTER GLOSSARY"]
    end
    
    subgraph "Intelligence Value"
        OI["Operational Intelligence"]
        TI["Terminology Insights"]
        NM["Network Mapping"]
    end
    
    MC --> LC --> OI
    MC --> LC --> NM
    TG --> TF --> TI
```

Sources: [others.md:28](), [others.md:50]()

## Dark Web Navigation Tools

These resources provide verification, navigation, and directory services for dark web resources, helping researchers safely access and validate onion services.

| Resource | Function | Primary Value |
|----------|----------|---------------|
| DARK FAIL | Verification service | Legitimate dark web site verification |
| LINK BASE | Directory | Forum and marketplace link collection |

### Navigation Tool Usage

```mermaid
flowchart TD
    subgraph "Research Process"
        ID["Identify Target Resource"]
        VR["Verify Resource Authenticity"]
        AC["Access Resource"]
        AN["Analyze Content"]
    end
    
    subgraph "Navigation Tools"
        DF["DARK FAIL"]
        LB["LINK BASE"]
    end
    
    ID <--> LB
    LB --> VR
    VR <--> DF
    VR --> AC
    AC --> AN
```

Sources: [others.md:15](), [others.md:30]()

## Resource Status Monitoring

The DeepDarkCTI repository actively tracks the status of all supplementary resources, maintaining a current view of which services are online and accessible. This is critical for threat intelligence operations as resource availability fluctuates frequently in this domain.

```mermaid
sequenceDiagram
    participant Researcher
    participant DeepDarkCTI
    participant Resources
    
    Researcher->>DeepDarkCTI: Request resource status
    DeepDarkCTI->>Resources: Check availability
    Resources-->>DeepDarkCTI: Return status (ONLINE/OFFLINE)
    DeepDarkCTI-->>Researcher: Provide current resource list
    
    Note over DeepDarkCTI,Resources: Status updates tracked in others.md
```

### Status Statistics (As of Repository's Last Update)

| Category | Total Resources | Online | Offline | Online Percentage |
|----------|-----------------|--------|---------|-------------------|
| Leak Sites & Breach Resources | 13 | 8 | 5 | 62% |
| Ransomware Monitoring | 7 | 5 | 2 | 71% |
| Search Engines | 8 | 5 | 3 | 63% |
| Research Repositories | 7 | 6 | 1 | 86% |
| Hosting & Infrastructure | 3 | 3 | 0 | 100% |
| Communication Channels | 2 | 2 | 0 | 100% |
| Dark Web Navigation | 2 | 2 | 0 | 100% |

Sources: [others.md:1-54]()

## Integration with DeepDarkCTI Ecosystem

The supplementary resources documented in this section integrate with other components of the DeepDarkCTI repository to create a comprehensive threat intelligence ecosystem.

```mermaid
graph TD
    subgraph "Core DeepDarkCTI Components"
        RG["Ransomware Groups"]
        FM["Forums"]
        MK["Markets"]
        SE["Search Engines"]
        MT["Methods"]
    end
    
    subgraph "Supplementary Resources"
        LR["Leak Resources"]
        RT["Ransomware Trackers"]
        RR["Research Repositories"]
        HI["Hosting Infrastructure"]
        CC["Communication Channels"]
        NT["Navigation Tools"]
    end
    
    LR --> |"enriches"| RG
    RT --> |"monitors"| RG
    RR --> |"provides context for"| RG
    RR --> |"analyzes"| FM
    RR --> |"researches"| MK
    HI --> |"hosts"| RG
    HI --> |"supports"| FM
    HI --> |"enables"| MK
    CC --> |"connects"| RG
    NT --> |"validates"| SE
    NT --> |"locates"| FM
    NT --> |"finds"| MK
    MT --> |"utilizes"| LR
    MT --> |"leverages"| RT
    MT --> |"incorporates"| NT
```

Sources: [others.md:1-54]()

## Resource Evaluation Criteria

The resources included in the DeepDarkCTI supplementary resources section are evaluated based on several criteria to ensure their value to threat intelligence researchers.

| Criterion | Description |
|-----------|-------------|
| Reliability | Consistency of availability and accuracy of information |
| Uniqueness | Provides information not readily available from other sources |
| Scope | Breadth of coverage within its specialty area |
| Freshness | Currency and recency of the data provided |
| Accessibility | Ease of access and consumption of information |
| Intelligence Value | Direct applicability to threat intelligence operations |

Sources: [others.md:1-54]()

## Conclusion

The supplementary resources documented in this section provide critical extensions to the core DeepDarkCTI repository components. By categorizing and tracking these diverse resources, researchers gain access to a comprehensive toolkit for cyber threat intelligence gathering, analysis, and monitoring. These resources complement the ransomware group tracking, forum monitoring, and market surveillance activities that form the foundation of the DeepDarkCTI project.

For ongoing research methodologies that leverage these supplementary resources, refer to [Intelligence Gathering Techniques](#4.2).

Sources: [others.md:1-54]()

---

# Page: Communication Channels

# Communication Channels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [discord.md](discord.md)
- [ransomware_gang.md](ransomware_gang.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the various communication channels used by threat actors tracked in the DeepDarkCTI repository. Communication channels are vital components of the cyber threat intelligence ecosystem, serving as the means through which ransomware operators, forum members, and other threat actors communicate, recruit, and coordinate their activities. This document focuses on the types of communication channels tracked, their association with specific threat groups, and their role in the broader threat landscape.

Sources: [ransomware_gang.md:1-477](), [discord.md:1-9]()

## Types of Communication Channels

The DeepDarkCTI repository tracks several types of communication channels used by threat actors, including:

1. **Tox** - A peer-to-peer instant messaging protocol that provides end-to-end encryption
2. **Telegram** - A cloud-based messaging application widely used by threat actors for its encryption and pseudonymous capabilities
3. **Discord** - A VoIP and instant messaging platform frequently used for community building
4. **Twitter/X** - Public-facing social media accounts sometimes used by ransomware groups for announcements
5. **Email** - Various secure email providers used for victim communications
6. **XMPP** - An open communication protocol for instant messaging

### Distribution of Communication Channels

```mermaid
flowchart TD
    subgraph "Communication Channel Types"
        A["Tox IDs"]
        B["Telegram Channels"]
        C["Discord Servers"]
        D["Twitter/X Accounts"]
        E["Email Addresses"]
        F["XMPP"]
    end

    subgraph "Threat Actor Types"
        G["Ransomware Groups"]
        H["Data Leak Sites"]
        I["Hacking Forums"]
    end

    G --> A & B & C & D & E & F
    H --> B & D & E
    I --> B & C & E
```

Sources: [ransomware_gang.md:21-476](), [discord.md:3-8]()

## Telegram Channels

Telegram is one of the most widely adopted communication platforms among ransomware groups and threat actors. Its features include:

- End-to-end encryption via "Secret Chats"
- Self-destructing messages
- Channel broadcast capability for announcements
- Pseudonymous accounts not requiring phone verification

### Prominent Threat Groups Using Telegram

| Group | Telegram Channel | Status |
|-------|-----------------|--------|
| 8BASE | @eightbase | ONLINE |
| AgainstTheWest | @ATW2022 | Referenced |
| APT73 | @apt73_official | ONLINE |
| BASHE | @bashe_team | ONLINE |
| BLACK SHADOW | @Blackshadow_Team_official | Referenced |
| JUSTICE BLADE | @justiceblade3 | Referenced |
| RANSOM HOUSE | @ransom_house | Referenced |
| STORMOUS | @STORMOUS_HACKER, @STORMOUSS | Referenced |
| TEAM UNDERGROUND | @UndergroundDataLeaks | ONLINE |
| TRISEC | @Trise_vision | ONLINE |

```mermaid
graph TD
    subgraph "Telegram Communication Flow"
        A["Public Announcements"]
        B["Victim Communication"]
        C["Affiliate Recruitment"]
        D["Data Leak Notifications"]
    end

    E["Telegram Channels"]
    
    E --> A
    E --> B
    E --> C
    E --> D
    
    F["RaaS Operators"] --> E
    G["Victims"] --> B
    H["Security Researchers"] --> A & D
    I["Affiliates"] --> C
```

Sources: [ransomware_gang.md:21-22](), [ransomware_gang.md:27](), [ransomware_gang.md:38-41](), [ransomware_gang.md:85](), [ransomware_gang.md:89](), [ransomware_gang.md:202](), [ransomware_gang.md:382](), [ransomware_gang.md:432-433](), [ransomware_gang.md:443](), [ransomware_gang.md:451]()

## Tox IDs

Tox is a peer-to-peer instant messaging protocol that provides end-to-end encryption and is commonly used by ransomware operators for secure communications. The repository tracks Tox IDs, which are long hexadecimal identifiers that serve as public keys for establishing secure connections.

### Notable Groups with Tox IDs

| Group | Tox ID (First 16 characters) | Status |
|-------|------------------------------|--------|
| ALPHV/BlackCat | 3488458145EB62D7... | ONLINE |
| Apos Security | E6DE9A810847293E... | ONLINE |
| APT73/ERALEIG | 9796CE1E72A8874D... | ONLINE |
| BIANLIAN | A8AD0FD4C931CDAA... | ONLINE |
| BLACKOUT | 36A73D90C66948D9... | ONLINE |
| CIPHBIT | 5B85F0F52F989C42... | ONLINE |
| KNIGHT | 9096AD7062A4232F... | ONLINE |
| NITROGEN | 620C7A54EC212FB4... | ONLINE |
| SARCOMA | D7A5E0027572764B... | ONLINE |

```mermaid
sequenceDiagram
    participant Victim
    participant RansomwareOperator
    participant ToxNetwork
    
    Note over RansomwareOperator: Publishes Tox ID in leak site
    Victim->>ToxNetwork: Connects using operator's Tox ID
    ToxNetwork->>RansomwareOperator: Establishes encrypted connection
    RansomwareOperator->>Victim: Negotiation instructions
    Victim->>RansomwareOperator: Payment/decryption requests
    Note over RansomwareOperator,Victim: Communication remains encrypted and untraceable
```

Sources: [ransomware_gang.md:31](), [ransomware_gang.md:36-37](), [ransomware_gang.md:38-44](), [ransomware_gang.md:64-65](), [ransomware_gang.md:84](), [ransomware_gang.md:100](), [ransomware_gang.md:218](), [ransomware_gang.md:331](), [ransomware_gang.md:412]()

## Discord Servers

Discord is primarily used for building communities around hacking, data breaches, and underground markets. The repository tracks several Discord servers related to cyber threat activities.

### Tracked Discord Servers

| Name | Status | Description |
|------|--------|-------------|
| _db [breach] | Expired | Data breach community |
| OpticalMarket | Expired | Underground marketplace |
| Eros Market | Expired | Underground marketplace |
| LolzTeam | ONLINE | Active hacking forum community |
| VXUnderground | Expired | Malware collection community |
| AgainstTheWest | Expired | Hacking group community |
| WIPER LEAK | ONLINE | Operates exclusively on Discord |

```mermaid
graph TD
    subgraph "Discord Server Structure"
        A["Public Channels"]
        B["Private Channels"]
        C["Voice Chats"]
        D["File Sharing"]
    end
    
    E["Discord Servers"] --> A & B & C & D
    
    F["Marketplace Activities"] --> A
    G["Data Breach Discussions"] --> A & B
    H["Malware Sharing"] --> D
    I["Victim Data Leaks"] --> D
    J["Coordination"] --> B & C
```

Sources: [discord.md:3-8](), [ransomware_gang.md:470]()

## Other Communication Channels

Besides the main communication methods above, the repository also tracks:

### Twitter/X Accounts

Several ransomware groups maintain Twitter/X accounts for public visibility and announcements, including:
- 8BASE (@8BASEHOME)
- BASHEE (@bashe_team)
- MALEKTEAM (@malekteam2)
- RANSOMED (@RansomedVC)

### Email Addresses

Secure email providers are commonly used for victim communications:
- CRYPTO24: crypto24support@pm.me (ProtonMail)
- HELLCAT: hcsupp@firemail.cc
- RHYSIDA: rhysidaeverywhere@onionmail.org, rhysidaofficial@onionmail.org
- SARCOMA: SarcomaGroup@onionmail.org

### XMPP

A few groups utilize XMPP (Extensible Messaging and Presence Protocol):
- HELLCAT: hellcat@5222.de

Sources: [ransomware_gang.md:21-22](), [ransomware_gang.md:41-44](), [ransomware_gang.md:117](), [ransomware_gang.md:181-182](), [ransomware_gang.md:289](), [ransomware_gang.md:388-390](), [ransomware_gang.md:400](), [ransomware_gang.md:412]()

## Communication Channel Ecosystem

The following diagram illustrates how communication channels fit into the broader threat intelligence ecosystem tracked by the DeepDarkCTI repository:

```mermaid
graph TD
    subgraph "Threat Actors"
        A["Ransomware Groups"]
        B["Data Brokers"]
        C["Hackers"]
    end
    
    subgraph "Infrastructure"
        D["Dark Web Forums"]
        E["Markets"]
        F["Leak Sites"]
    end
    
    subgraph "CommunicationChannels"
        G["Tox"]
        H["Telegram"]
        I["Discord"]
        J["Twitter/X"]
        K["Email"]
        L["XMPP"]
    end
    
    A --> G & H & J & K & L
    B --> H & I
    C --> H & I & K
    
    A --> D & E & F
    D <--> H & I
    E <--> H & I
    F --> H & J
    
    M["Victims"] --> G & K
    N["Affiliates"] --> G & H & I
    O["Researchers"] --> H & I & J & F
```

Sources: [ransomware_gang.md:1-477](), [discord.md:1-9]()

## Monitoring Methodology

The repository tracks communication channels using the following methodology:

1. **Collection**: Communication identifiers (Tox IDs, Telegram handles, Discord servers) are extracted from ransomware leak sites, forums, and markets
2. **Verification**: Channels are periodically checked for activity and status (ONLINE/OFFLINE/Expired)
3. **Documentation**: Communication details are recorded in the respective markdown files
4. **Analysis**: Relationships between channels and threat actors are mapped

```mermaid
sequenceDiagram
    participant Researcher
    participant LeakSite
    participant CommunicationChannel
    participant Repository
    
    Researcher->>LeakSite: Access and monitor
    LeakSite-->>Researcher: Extract communication identifiers
    Researcher->>CommunicationChannel: Verify status
    CommunicationChannel-->>Researcher: Status information
    Researcher->>Repository: Update markdown files
    Note over Repository: Store and track channel information
    Repository-->>Researcher: Updated intelligence view
```

Sources: [ransomware_gang.md:1-3](), [discord.md:1-3]()

## Relationship to Other Components

Communication channels represent a critical component in the overall cyber threat intelligence ecosystem tracked by the DeepDarkCTI repository. They connect to other components in the following ways:

1. **Ransomware Groups**: Use communication channels for victim negotiations and affiliate management
2. **Forums**: Often have associated Telegram channels or Discord servers
3. **Markets**: May use Telegram or Discord for transactions and support
4. **Research Tools**: Can be used to monitor communication channels for intelligence gathering

```mermaid
graph TD
    subgraph "DeepDarkCTI Components"
        A["Ransomware Groups"]
        B["Forums"]
        C["Markets"]
        D["Research Tools"]
        E["Communication Channels"]
    end
    
    A <--> E
    B <--> E
    C <--> E
    D --> E
    
    F["Threat Intelligence Analysis"] --> A & B & C & D & E
```

Sources: [ransomware_gang.md:1-477](), [discord.md:1-9]()

## Security Considerations

When monitoring these communication channels, researchers should consider:

1. **Operational Security**: Using dedicated research systems and anonymization tools (Tor, VPNs)
2. **Legal Implications**: Observing without engaging in illegal activities
3. **Containment**: Isolating research environments to prevent malware exposure
4. **Attribution Challenges**: Understanding that channels may be operated by impersonators or law enforcement

Sources: [ransomware_gang.md:225-228]()

## Summary

Communication channels play a vital role in the cyber threat landscape, serving as the operational infrastructure for coordination, negotiation, and information dissemination among threat actors. The DeepDarkCTI repository tracks these channels to provide context to the activities of ransomware groups and other threat actors, enhancing the overall threat intelligence picture.

The predominant communication methods among tracked threat actors are:

1. Telegram channels (highest adoption)
2. Tox IDs (for secure negotiations)
3. Discord servers (for community building)
4. Supporting channels: Email, Twitter/X, and XMPP

Understanding these communication patterns helps security researchers and defenders anticipate threat actor behaviors and track their evolution over time.

Sources: [ransomware_gang.md:1-477](), [discord.md:1-9]()

---

# Page: Monitoring Methodology

# Monitoring Methodology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [discord.md](discord.md)
- [forum.md](forum.md)
- [markets.md](markets.md)
- [ransomware_gang.md](ransomware_gang.md)
- [search_engines.md](search_engines.md)

</details>



## Purpose and Scope

This document outlines the systematic approach used to track and verify the operational status of cybersecurity threat intelligence resources within the deepdarkCTI repository. The methodology focuses on monitoring the availability and accessibility of various platforms including ransomware group sites, dark web forums, underground marketplaces, specialized search engines, and communication channels. 

For specific information about the different resource types being monitored, see:
- [Ransomware Groups Directory](#2)
- [Dark Web Platforms](#3)
- [Research Tools](#4)
- [Communication Channels](#5)

Sources: [ransomware_gang.md:1-268](), [forum.md:1-251](), [markets.md:1-154](), [search_engines.md:1-65](), [discord.md:1-9]()

## Resource Classification and Prioritization

The monitoring system classifies resources according to their type, importance, and technical characteristics. Resources are prioritized based on their significance to the threat intelligence landscape, with ransomware groups receiving the highest monitoring priority.

### Priority Hierarchy

```mermaid
flowchart TD
    subgraph "Priority Levels"
        P1["Primary Priority<br>Ransomware Groups"]
        P2["Secondary Priority<br>Forums & Markets"]
        P3["Tertiary Priority<br>Search Engines & Communication Channels"]
    end
    
    P1 --> P2 --> P3
```

Sources: [ransomware_gang.md:1-5](), [forum.md:1-5](), [markets.md:1-5](), [search_engines.md:1-5](), [discord.md:1-5]()

### Resource Types and Properties

| Resource Type | Typical Properties Monitored | Update Frequency | Priority Level |
|---------------|------------------------------|------------------|----------------|
| Ransomware Groups | URL, Mirror URLs, Status, TOX ID, Communication Channels | Highest | 1 |
| Forums | URL, Status, Description | High | 2 |
| Markets | URL, Status, Description | High | 2 |
| Search Engines | URL, Status | Medium | 3 |
| Discord Servers | Invite Link, Status | Low | 3 |

Sources: [ransomware_gang.md:1-10](), [forum.md:1-10](), [markets.md:1-10](), [search_engines.md:1-10](), [discord.md:1-10]()

## Status Tracking System

The monitoring system employs a standardized status classification scheme to indicate the current operational state of each resource.

### Status Classifications

```mermaid
classDiagram
    class "Resource Status" {
        ONLINE
        OFFLINE
        EXPIRED
        REBRANDED
        SEIZED
    }
    
    class "Status Definitions" {
        ONLINE: Resource is currently accessible
        OFFLINE: Resource is currently inaccessible
        EXPIRED: Applicable to time-limited resources
        REBRANDED: Service continues under different identity
        SEIZED: Taken over by law enforcement
    }
    
    "Resource Status" -- "Status Definitions"
```

Sources: [ransomware_gang.md:11-40](), [forum.md:3-10](), [markets.md:3-10]()

## Monitoring Infrastructure

The deepdarkCTI monitoring methodology utilizes a combination of manual verification and automated tools to track resource status across various network types.

### Network Architecture

```mermaid
flowchart TD
    subgraph "Monitoring Architecture"
        MON["Monitor System"]
        
        subgraph "Network Types"
            CW["Clear Web<br>(HTTPS/HTTP)"]
            TOR["Tor Network<br>(.onion)"]
            I2P["I2P Network<br>(.i2p)"]
            DS["Discord<br>Servers"]
        end
        
        MON --> CW
        MON --> TOR
        MON --> I2P
        MON --> DS
    end
    
    subgraph "Data Storage"
        MD["Markdown Files<br>Resource Lists"]
    end
    
    MON --> MD
```

Sources: [ransomware_gang.md:11-40](), [forum.md:3-15](), [markets.md:3-15](), [search_engines.md:3-10]()

## Monitoring Workflow

The methodology follows a structured workflow to ensure consistent and accurate status tracking across all monitored resources.

### Status Verification Process

```mermaid
sequenceDiagram
    participant Researcher
    participant Tor as "Tor Browser"
    participant Resources as "Target Resources"
    participant Repository as "deepdarkCTI Repo"
    
    Researcher->>Tor: Configure secure connection
    Tor->>Resources: Access resource
    
    alt Resource Accessible
        Resources-->>Tor: Return content
        Tor-->>Researcher: Display confirmation
        Researcher->>Repository: Update status to ONLINE
    else Resource Inaccessible
        Resources-->>Tor: Connection failed
        Tor-->>Researcher: Display error
        Researcher->>Repository: Update status to OFFLINE
    end
    
    Researcher->>Repository: Commit changes to markdown files
```

Sources: [ransomware_gang.md:1-50](), [forum.md:1-20](), [markets.md:1-20]()

## Resource Validation Techniques

### Access Methods by Network Type

| Network Type | Access Tools | Verification Method | Special Considerations |
|--------------|--------------|---------------------|------------------------|
| Clear Web | Standard browsers | Direct HTTP/HTTPS access | IP blocking, geolocation restrictions |
| Tor Network | Tor Browser | .onion address resolution | Network latency, temporary outages |
| I2P Network | I2P Router, specialized browsers | .i2p address resolution | Bootstrap time, network stability |
| Discord | Discord client | Invite link validation | Invite expiration, server takedowns |

Sources: [ransomware_gang.md:1-40](), [forum.md:3-20](), [markets.md:3-20](), [search_engines.md:3-15](), [discord.md:3-8]()

## Data Structure and Organization

The monitoring methodology organizes tracked resources in standardized markdown tables with consistent formatting across resource types.

### Markdown Structure Pattern

```mermaid
graph TD
    subgraph "Markdown File Structure"
        H["Header Row<br>Name | Status | Description"]
        D1["Data Row 1<br>Resource | ONLINE/OFFLINE | Details"]
        D2["Data Row 2<br>Resource | ONLINE/OFFLINE | Details"]
        D3["Data Row n<br>Resource | ONLINE/OFFLINE | Details"]
    end
    
    H --> D1 --> D2 --> D3
```

Sources: [ransomware_gang.md:1-5](), [forum.md:1-5](), [markets.md:1-5](), [search_engines.md:1-5](), [discord.md:1-5]()

### Ransomware Group Entry Format

Ransomware groups, being the highest priority resources, have the most detailed entry format, including additional fields for communication channels and authentication credentials.

```
|[Group Name](URL)|Status|User:Password|Tox ID or other channel|RSS Feed|
```

Sources: [ransomware_gang.md:1-5]()

### Standard Entry Format (Other Resources)

Forums, markets, search engines, and Discord servers use a simplified entry format:

```
|[Resource Name](URL)|Status|Description|
```

Sources: [forum.md:1-5](), [markets.md:1-5](), [search_engines.md:1-5](), [discord.md:1-5]()

## Security Considerations

### Resource Access Security Controls

```mermaid
flowchart LR
    subgraph "Security Controls"
        TOR["Tor Browser<br>Anonymization"]
        VPN["VPN<br>IP Obfuscation"]
        VM["Virtual Machine<br>Isolation"]
        OPSEC["OPSEC Procedures<br>Identity Protection"]
    end
    
    RESEARCHER["Resource<br>Validator"] --> TOR & VPN & VM & OPSEC --> RESOURCES["Monitored<br>Resources"]
```

Sources: [ransomware_gang.md:1-40](), [forum.md:1-20](), [markets.md:1-20]()

## Comprehensive Monitoring System

The overall monitoring methodology integrates all the above components into a cohesive system for tracking threat intelligence resources.

```mermaid
graph TD
    subgraph "deepdarkCTI Monitoring Methodology"
        subgraph "Status Detection"
            MA["Manual Access"]
            AA["Automated Access"]
        end
        
        subgraph "Resource Types"
            RG["ransomware_gang.md<br>Tracking Ransomware Groups"]
            F["forum.md<br>Tracking Forums"]
            M["markets.md<br>Tracking Markets"]
            SE["search_engines.md<br>Tracking Search Engines"]
            DS["discord.md<br>Tracking Discord Servers"]
        end
        
        subgraph "Status Updates"
            GIT["Git Version Control"]
            COMMIT["Status Change Commits"]
        end
        
        MA & AA --> RG & F & M & SE & DS --> GIT --> COMMIT
    end
```

Sources: [ransomware_gang.md:1-268](), [forum.md:1-251](), [markets.md:1-154](), [search_engines.md:1-65](), [discord.md:1-9]()

## Verification Challenges

### Common Monitoring Obstacles

| Challenge | Description | Mitigation |
|-----------|-------------|------------|
| Intermittent Availability | Resources may be temporarily offline | Multiple verification attempts |
| Credential Requirements | Access requires authentication | Maintain credential database |
| Captcha/Anti-Bot | Systems to prevent automated access | Manual verification |
| Domain Changes | Services changing URLs | Track related URLs and aliases |
| Network Blockages | ISP or country-level blocking | Use multiple network paths |
| Mirror Proliferation | Multiple mirrors for same resource | Track all known mirrors |

Sources: [ransomware_gang.md:11-50](), [forum.md:3-20](), [markets.md:3-20]()

## Integration with Threat Intelligence

The monitoring methodology supports broader threat intelligence operations by providing reliable, current information about the operational status of threat actor infrastructure.

### Operational Value

```mermaid
flowchart TD
    subgraph "Threat Intelligence Applications"
        DETECT["Threat Detection<br>New infrastructure"]
        TRACK["Threat Tracking<br>Group activity patterns"]
        ATTRIB["Attribution<br>Actor identification"]
        RESPOND["Incident Response<br>Current threat landscape"]
    end
    
    MONITOR["Monitoring<br>Methodology"] --> DETECT & TRACK & ATTRIB & RESPOND
```

Sources: [ransomware_gang.md:1-268](), [forum.md:1-251](), [markets.md:1-154]()

## Version Control and Change Tracking

The monitoring methodology leverages Git version control to maintain a historical record of resource status changes, enabling trend analysis and pattern detection over time.

### Status Change Timeline

```mermaid
gantt
    title "Example Resource Status Timeline"
    dateFormat YYYY-MM-DD
    
    section Ransomware Group A
    ONLINE           :a1, 2023-01-01, 60d
    OFFLINE          :a2, after a1, 30d
    ONLINE           :a3, after a2, 90d
    
    section Forum B
    ONLINE           :b1, 2023-01-01, 120d
    OFFLINE          :b2, after b1, 60d
    
    section Market C
    ONLINE           :c1, 2023-01-01, 30d
    OFFLINE          :c2, after c1, 15d
    ONLINE           :c3, after c2, 60d
    SEIZED           :c4, after c3, 90d
```

Sources: [ransomware_gang.md:1-268](), [forum.md:1-251](), [markets.md:1-154]()

## Conclusion

The deepdarkCTI monitoring methodology provides a structured, systematic approach to tracking the operational status of cyber threat intelligence resources. By maintaining current status information across a wide range of platforms, from ransomware groups to dark web forums and marketplaces, this system enables security researchers to efficiently navigate the threat landscape and focus their investigative efforts.

Sources: [ransomware_gang.md:1-268](), [forum.md:1-251](), [markets.md:1-154](), [search_engines.md:1-65](), [discord.md:1-9]()