<!-- source: DeepWiki mcp.deepwiki.com · repo fastfire/deepdarkCTI · page 4 Research Methodology and Tools · fetched 2026-11-19 -->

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

