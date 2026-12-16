<!-- source: DeepWiki mcp.deepwiki.com · repo fastfire/deepdarkCTI · page 5 Communication Channels · fetched 2026-11-19 -->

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

