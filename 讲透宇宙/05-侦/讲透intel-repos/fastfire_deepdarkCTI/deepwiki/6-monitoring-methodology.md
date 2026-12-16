<!-- source: DeepWiki mcp.deepwiki.com · repo fastfire/deepdarkCTI · page 6 Monitoring Methodology · fetched 2026-11-19 -->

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