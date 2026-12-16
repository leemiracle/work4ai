<!-- source: DeepWiki mcp.deepwiki.com · repo fastfire/deepdarkCTI · page 3 Dark Web Platforms · fetched 2026-11-19 -->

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

