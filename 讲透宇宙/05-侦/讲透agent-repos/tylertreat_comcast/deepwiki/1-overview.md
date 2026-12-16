<!-- source: DeepWiki mcp.deepwiki.com · repo tylertreat/comcast · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



Comcast is a network condition simulator designed to test distributed systems under realistic network constraints. Unlike tools focused on catastrophic failures, Comcast specializes in simulating common network problems that distributed systems frequently encounter, including latency, bandwidth restrictions, packet loss, and packet corruption.

This page provides a high-level understanding of the Comcast tool, its architecture, and its capabilities. For installation and usage instructions, see [Getting Started](#2).

## What is Comcast?

Comcast functions as a wrapper around system-level network traffic shaping tools, providing a consistent interface across different operating systems:

- On Linux: Uses `tc` (Traffic Control) and `iptables`
- On macOS (Yosemite and later): Uses `pfctl` and `dnctl`
- On FreeBSD and older macOS: Uses `ipfw`

The tool allows developers to precisely control network conditions to test application behavior under various scenarios, from poor mobile connections to degraded broadband service.

Sources: [README.md:3-5]()

## Key Features

Comcast supports the following network condition parameters, with some variation by platform:

| Feature | Linux | macOS (pfctl) | FreeBSD/older macOS (ipfw) |
|---------|-------|---------------|----------------------------|
| Latency | ✓ | ✓ | ✓ |
| Bandwidth limitations | ✓ | ✓ | ✓ |
| Packet loss | ✓ | ✓ | ✓ |
| Target IP/network filtering | ✓ | ✓ | ✘ |
| Protocol filtering (TCP/UDP/ICMP) | ✓ | ✓ | ✘ |
| Port filtering | ✓ | ✓ | ✘ |
| Dry-run mode | ✓ | ✓ | ✓ |

The tool also includes predefined network condition profiles that simulate common connection types like GPRS, EDGE, 3G, DSL, and WiFi.

Sources: [README.md:22-42](), [README.md:89-101]()

## System Architecture

Comcast follows a layered architecture that separates the user interface from the platform-specific implementations.

### High-Level Architecture

```mermaid
graph TD
    User["User"] -->|"CLI Commands"| CLI["Comcast CLI"]
    CLI -->|"Creates"| Config["throttler.Config"]
    Config --> ThrottlerCore["Throttler Core"]
    ThrottlerCore -->|"Platform Detection"| PlatformSelect{"Platform Selector"}
    
    PlatformSelect -->|"Linux"| TC["TcThrottler"]
    PlatformSelect -->|"macOS (Yosemite+)"| PFCTL["PfctlThrottler"]
    PlatformSelect -->|"FreeBSD/older macOS"| IPFW["IpfwThrottler"]
    
    TC -->|"tc/iptables commands"| LinuxNet["Linux Network Stack"]
    PFCTL -->|"pfctl/dnctl commands"| DarwinNet["macOS Network Stack"]
    IPFW -->|"ipfw commands"| BSDNet["FreeBSD Network Stack"]
    
    subgraph "Core Components"
        ThrottlerCore
        PlatformSelect
    end
    
    subgraph "Platform Implementations"
        TC
        PFCTL
        IPFW
    end
```

Sources: [README.md:5]()

### Component Relationships

The core of Comcast is built around several key interfaces and implementations:

```mermaid
classDiagram
    class Config {
        +string Device
        +bool Stop
        +int Latency
        +int TargetBandwidth
        +int DefaultBandwidth
        +float64 PacketLoss
        +[]string TargetIps
        +[]string TargetIps6
        +[]string TargetPorts
        +[]string TargetProtos
        +bool DryRun
    }
    
    class Throttler {
        <<interface>>
        +setup(*Config) error
        +teardown(*Config) error
        +exists() bool
        +check() string
    }
    
    class Commander {
        <<interface>>
        +execute(string) error
        +executeGetLines(string) ([]string, error)
        +commandExists(string) bool
    }
    
    class TcThrottler {
        -Commander commander
        +setup(*Config) error
        +teardown(*Config) error
        +exists() bool
        +check() string
    }
    
    class PfctlThrottler {
        -Commander commander
        +setup(*Config) error
        +teardown(*Config) error
        +exists() bool
        +check() string
    }
    
    class IpfwThrottler {
        -Commander commander
        +setup(*Config) error
        +teardown(*Config) error
        +exists() bool
        +check() string
    }
    
    Throttler <|.. TcThrottler
    Throttler <|.. PfctlThrottler
    Throttler <|.. IpfwThrottler
    
    TcThrottler o-- Commander
    PfctlThrottler o-- Commander
    IpfwThrottler o-- Commander
```

This design follows the Strategy Pattern, allowing the system to select the appropriate implementation based on the detected platform.

## Workflow

The following diagram illustrates how Comcast processes commands and applies network conditions:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "Comcast CLI"
    participant Core as "Throttler Core"
    participant Impl as "Platform Implementation"
    participant OS as "Operating System"
    
    User->>CLI: Run command with parameters
    CLI->>CLI: Parse arguments & validate
    CLI->>Core: throttler.Run(config)
    Core->>Core: Detect platform
    Core->>Impl: Create appropriate throttler
    
    alt Setup network conditions
        Impl->>Impl: setup(config)
        Impl->>OS: Execute traffic shaping commands
        OS-->>Impl: Command results
    else Remove network conditions
        Impl->>Impl: teardown(config)
        Impl->>OS: Execute cleanup commands
        OS-->>Impl: Command results
    end
    
    Impl-->>Core: Return status
    Core-->>CLI: Return status
    CLI-->>User: Display result
```

Sources: [README.md:22-42]()

## Network Condition Implementation

Comcast shapes network traffic differently depending on the platform:

### Linux Implementation

On Linux, Comcast uses a combination of `tc` (Traffic Control) for shaping and `iptables` for filtering:

```mermaid
graph TD
    subgraph "Linux Traffic Shaping"
        TC["tc root qdisc"]
        DefaultClass["Default Class (10:1)"]
        TargetClass["Target Class (10:10)"]
        Netem["netem qdisc"]
        IPTables["iptables rules"]
        
        TC --> DefaultClass
        TC --> TargetClass
        TargetClass --> Netem
        IPTables -.->|"Classifies traffic"| TargetClass
    end
```

Sources: [README.md:48-68]()

### BSD/macOS Implementation

On BSD-derived systems, Comcast uses either `pfctl` (newer macOS) or `ipfw` (FreeBSD/older macOS):

```mermaid
graph TD
    subgraph "BSD Traffic Shaping"
        Firewall["ipfw/pfctl"]
        Pipe["Network pipe"]
        
        Firewall --> Pipe
    end
```

Sources: [README.md:70-86]()

## Predefined Network Profiles

Comcast includes several predefined network condition profiles that simulate common connection types:

| Profile | Latency (ms) | Bandwidth (Kbps) | Packet Loss (%) |
|---------|--------------|------------------|-----------------|
| GPRS (good) | 500 | 50 | 2 |
| EDGE (good) | 300 | 250 | 1.5 |
| 3G/HSDPA (good) | 250 | 750 | 1.5 |
| DIAL-UP (good) | 185 | 40 | 2 |
| DSL (poor) | 70 | 2000 | 2 |
| DSL (good) | 40 | 8000 | 0.5 |
| WIFI (good) | 40 | 30000 | 0.2 |
| Starlink | 20 | - | 2.5 |

These profiles provide realistic network conditions for testing application behavior under various connectivity scenarios.

Sources: [README.md:89-101]()

## Conclusion

Comcast provides a powerful yet simple interface for simulating network conditions across different operating systems. By wrapping platform-specific tools, it offers a consistent way to test distributed systems under realistic network constraints. The architecture allows for easy extension to new platforms while maintaining a clean separation between the user interface and the underlying implementation details.

For detailed installation and usage instructions, see [Getting Started](#2). For more information about the system architecture, see [System Architecture](#3).

---

