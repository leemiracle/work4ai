<!-- source: DeepWiki mcp.deepwiki.com · repo tylertreat/comcast · page 5 Network Condition Profiles · fetched 2026-11-19 -->

# Network Condition Profiles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [comcast.go](comcast.go)

</details>



## Purpose and Scope

This document describes the network condition profiles available in Comcast, what they represent, and how to use them to simulate various network environments. Network condition profiles are predefined combinations of latency, bandwidth, and packet loss settings that emulate real-world network conditions for testing distributed applications. For information about the general architecture of the system, see [System Architecture](#3).

## What are Network Condition Profiles?

Network condition profiles are predefined sets of network parameters that simulate specific network types and qualities. These profiles help developers test how their applications perform under various network conditions without needing to determine appropriate values manually.

```mermaid
flowchart TD
    User["User"] -->|"Selects"| Profile["Network Profile"]
    Profile -->|"Defines"| Parameters["Network Parameters"]
    Parameters -->|"Configures"| Throttler["Throttler System"]
    
    subgraph "Network Parameters"
        Latency["Latency (ms)"]
        Bandwidth["Bandwidth (kbit/s)"]
        PacketLoss["Packet Loss (%)"]
    end
    
    Throttler -->|"Applies to"| Network["System Network Stack"]
    Network -->|"Affects"| Application["Application Under Test"]
```

Sources: [README.md:88-90]()

## Available Network Profiles

Comcast provides the following predefined network condition profiles that you can use as reference values for your testing scenarios:

| Profile Name | Latency (ms) | Bandwidth (kbit/s) | Packet Loss (%) |
|:-------------|-------------:|-------------------:|----------------:|
| GPRS (good)  | 500          | 50                 | 2.0             |
| EDGE (good)  | 300          | 250                | 1.5             |
| 3G/HSDPA (good) | 250       | 750                | 1.5             |
| DIAL-UP (good) | 185        | 40                 | 2.0             |
| DSL (poor)   | 70           | 2,000              | 2.0             |
| DSL (good)   | 40           | 8,000              | 0.5             |
| WIFI (good)  | 40           | 30,000             | 0.2             |
| Starlink     | 20           | -                  | 2.5             |

Sources: [README.md:92-101]()

## Using Network Profiles

While Comcast doesn't have built-in commands to directly select a specific profile, you can manually apply the parameters from any profile using the appropriate command-line flags.

### Example Profile Usage

The following examples demonstrate how to apply some of the predefined profiles:

#### Simulating 3G Network

```
comcast --latency=250 --target-bw=750 --packet-loss=1.5%
```

#### Simulating Poor DSL Connection

```
comcast --latency=70 --target-bw=2000 --packet-loss=2%
```

#### Simulating Dial-up Connection

```
comcast --latency=185 --target-bw=40 --packet-loss=2%
```

```mermaid
sequenceDiagram
    participant User
    participant Comcast as "Comcast CLI"
    participant Config as "Config Object"
    participant Throttler as "Throttler System"
    participant OS as "OS Network Stack"
    
    User->>Comcast: Run with network profile parameters
    Note over User,Comcast: comcast --latency=250 --target-bw=750 --packet-loss=1.5%
    Comcast->>Config: Create Config with profile values
    Comcast->>Throttler: throttler.Run(config)
    Throttler->>Throttler: Detect platform
    Throttler->>OS: Configure network conditions
    OS-->>User: Network now simulates specified profile
    User->>Comcast: Run application for testing
```

Sources: [comcast.go:17-31](), [README.md:24-34]()

## Relationship to Configuration Parameters

Network profiles map directly to the configuration parameters used in Comcast. The table below shows how profile parameters relate to command-line flags and the internal Config structure:

| Profile Parameter | Command-line Flag | Config Struct Field | Description |
|:------------------|:------------------|:--------------------|:------------|
| Latency           | `--latency`       | `Latency`           | Network delay in milliseconds |
| Bandwidth         | `--target-bw`     | `TargetBandwidth`   | Bandwidth limit in kbit/s for target traffic |
| Packet Loss       | `--packet-loss`   | `PacketLoss`        | Percentage of packets to drop |

```mermaid
classDiagram
    class Profile {
        +int Latency
        +int Bandwidth
        +float PacketLoss
    }
    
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
    
    class CLI {
        +ParseFlags()
        +CreateConfig()
    }
    
    Profile ..> CLI : values provided by user
    CLI --> Config : creates
    Config --> "throttler.Run()" : passed to
```

Sources: [comcast.go:41-53]()

## Creating Custom Profiles

You can create your own network profiles by combining latency, bandwidth, and packet loss parameters to simulate specific network conditions not covered by the predefined profiles.

### Guidelines for Custom Profile Parameters

1. **Latency**: Measured in milliseconds. Higher values simulate slower networks.
2. **Bandwidth**: Measured in kilobits per second (kbit/s). Lower values simulate more restricted networks.
3. **Packet Loss**: Measured as a percentage. Higher values simulate less reliable networks.

### Example Custom Profiles

| Profile Name | Latency (ms) | Bandwidth (kbit/s) | Packet Loss (%) | Description |
|:-------------|-------------:|-------------------:|----------------:|:------------|
| Conference WiFi | 100        | 1,000             | 5.0             | Congested public WiFi at an event |
| Rural 4G     | 150          | 3,000             | 3.0             | 4G connection in a rural area |
| Urban 5G     | 30           | 50,000            | 0.1             | Good 5G connection in an urban area |

## Advanced Usage with Profile Parameters

You can extend the basic profile parameters with other Comcast features to create more realistic network simulations:

### Targeting Specific Traffic

When using a network profile, you can target specific destinations, protocols, or ports:

```
comcast --latency=250 --target-bw=750 --packet-loss=1.5% --target-addr=8.8.8.8 --target-proto=tcp --target-port=80,443
```

This applies the 3G profile constraints only to HTTP/HTTPS traffic to Google's DNS server.

### Using Default Bandwidth

You can simulate fast-lane/slow-lane networks by setting both target and default bandwidth:

```
comcast --latency=250 --target-bw=750 --default-bw=30000 --packet-loss=1.5% --target-addr=10.0.0.0/24
```

This creates a dual-speed network where traffic to the specified target is throttled to 3G speeds, while all other traffic flows at WiFi speeds.

```mermaid
graph TD
    subgraph "Network Profile Application"
        User["User Device"] 
        Internet["Internet"]
        
        subgraph "Comcast Traffic Controls"
            Classification["Traffic Classification"]
            TargetedRules["Targeted Traffic Rules"]
            DefaultRules["Default Traffic Rules"]
        end
        
        User -->|"All Traffic"| Classification
        Classification -->|"Matches target criteria"| TargetedRules
        Classification -->|"Other traffic"| DefaultRules
        TargetedRules -->|"Applied profile constraints"| Internet
        DefaultRules -->|"Default bandwidth"| Internet
    end
```

Sources: [comcast.go:22-26](), [README.md:22-28]()

## Implementation Notes

Network condition profiles are conceptual guidelines rather than built-in presets in the Comcast codebase. The profiles documented in the README serve as reference values that users can manually apply using command-line parameters.

The implementation flow:

1. User selects a profile and provides its parameters via command-line flags
2. The `comcast.go` file parses these parameters and creates a Config object
3. This Config is passed to `throttler.Run()`, which applies the network conditions
4. The appropriate platform-specific implementation is selected based on the operating system
5. Network conditions are applied to the operating system's network stack

For more details on the core throttling system implementation, see [Core Throttling System](#3.2).

Sources: [comcast.go:16-53]()

---

