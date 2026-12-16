# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [README.md](README.md)
- [comcast.go](comcast.go)
- [go.mod](go.mod)

</details>



This guide walks you through installing and using Comcast, a tool for simulating network conditions like latency, bandwidth restrictions, and packet loss. For information about the internal architecture of Comcast, see [System Architecture](#3).

## What is Comcast?

Comcast is a network condition simulator that allows you to test applications under realistic network constraints. It works by wrapping system tools to control network behavior:
- On Linux: Uses `tc` and `iptables`
- On macOS: Uses `pfctl`/`dnctl` (Yosemite and newer) or `ipfw` (older versions)
- On FreeBSD: Uses `ipfw`

```mermaid
flowchart TD
    User["User"] -->|"Issues command"| Comcast["Comcast CLI"]
    Comcast -->|"Parses arguments"| Config["Creates throttler.Config"]
    Config -->|"Determines platform"| Platform{"Platform Detection"}
    Platform -->|"Linux"| LinuxTools["tc/iptables"]
    Platform -->|"macOS Yosemite+"| PfctlTools["pfctl/dnctl"]
    Platform -->|"FreeBSD/older macOS"| IpfwTools["ipfw"]
    LinuxTools --> NetworkSim["Network Simulation"]
    PfctlTools --> NetworkSim
    IpfwTools --> NetworkSim
```

Sources: [README.md:3-5](), [comcast.go:16-54]()

## Installation

Comcast can be installed using Go's package manager:

```
go install github.com/tylertreat/comcast@latest
```

On Unix-like systems, you may need to add the Go binary directory to your PATH:

```
export PATH=$PATH:$HOME/go/bin
```

Sources: [README.md:7-18](), [go.mod:1-5]()

## Basic Usage

Comcast provides a command-line interface with various flags to control network simulation parameters.

### Command Structure

The basic command structure is:

```
comcast [flags]
```

### Common Flags

Here are the most commonly used flags:

| Flag | Type | Description | Default |
|------|------|-------------|---------|
| `--device` | string | Interface (device) to use | eth0 |
| `--latency` | int | Latency to add in milliseconds | - |
| `--target-bw` | int | Target bandwidth limit in kbit/s (slow lane) | - |
| `--default-bw` | int | Default bandwidth limit in kbit/s (fast lane) | - |
| `--packet-loss` | string | Packet loss percentage (e.g., "0.1%") | "0" |
| `--target-addr` | string | Target addresses (e.g., "10.0.0.1,192.168.0.0/24") | - |
| `--target-port` | string | Target port(s) (e.g., "80" or "22,80,443" or "1000:2000") | - |
| `--target-proto` | string | Target protocol(s) (e.g., "tcp,udp,icmp") | "tcp,udp,icmp" |
| `--dry-run` | bool | Show commands without executing them | false |
| `--stop` | bool | Stop packet controls | false |
| `--version` | bool | Print Comcast's version | false |

Sources: [comcast.go:18-31](), [README.md:20-42]()

### Platform-Specific Support

The available options vary depending on your operating system:

| Platform | Supported Options |
|----------|------------------|
| Linux | All options (device, latency, bandwidth, packet loss, protocol, port) |
| macOS (Yosemite+) | All options via `pfctl` |
| macOS (older)/FreeBSD | Limited options (device, latency, target bandwidth, packet loss) via `ipfw` |

Sources: [README.md:22-34]()

## Command Flow

```mermaid
sequenceDiagram
    participant User
    participant CLI as "comcast CLI"
    participant Config as "throttler.Config"
    participant Throttler as "throttler.Run()"
    participant OS as "Operating System"
    
    User->>CLI: Execute command with options
    CLI->>CLI: Parse flags with flag.Parse()
    CLI->>Config: Create with specified parameters
    CLI->>Throttler: Pass Config to throttler.Run()
    Throttler->>Throttler: Detect platform
    Throttler->>OS: Execute appropriate commands
    OS->>User: Applied network conditions
    
    Note over User, OS: To stop simulation
    User->>CLI: comcast --stop
    CLI->>Throttler: Config with Stop=true
    Throttler->>OS: Remove network conditions
```

Sources: [comcast.go:16-54](), [README.md:20-40]()

## Common Examples

### Adding Network Latency

To add 250ms of latency to all network traffic:

```
comcast --latency=250
```

### Simulating Bandwidth Restriction

To limit bandwidth to 1Mbps:

```
comcast --target-bw=1000
```

### Simulating Packet Loss

To simulate 10% packet loss:

```
comcast --packet-loss=10%
```

### Targeting Specific IPs or Networks

To apply conditions only to certain IP addresses or networks:

```
comcast --target-addr=8.8.8.8,10.0.0.0/24
```

### Targeting Specific Ports

To apply conditions only to certain ports:

```
comcast --target-port=80,443,1000:2000
```

### Combining Multiple Conditions

To simulate a poor connection with latency, bandwidth limitation, and packet loss:

```
comcast --device=eth0 --latency=250 --target-bw=1000 --packet-loss=10% --target-addr=8.8.8.8,10.0.0.0/24 --target-proto=tcp,udp --target-port=80,443
```

### Stopping Network Simulation

To remove all applied network conditions:

```
comcast --stop
```

### Dry Run Mode

To see what commands would be executed without actually running them:

```
comcast --dry-run --latency=250 --target-bw=1000
```

Sources: [README.md:24-42](), [comcast.go:16-54]()

## Network Condition Profiles

Comcast can be used to simulate various network conditions. Below are common network profiles you can use as reference for your testing:

| Network Type | Latency (ms) | Bandwidth (kbit/s) | Packet Loss (%) |
|--------------|--------------|-------------------|----------------|
| GPRS (good) | 500 | 50 | 2 |
| EDGE (good) | 300 | 250 | 1.5 |
| 3G/HSDPA (good) | 250 | 750 | 1.5 |
| DIAL-UP (good) | 185 | 40 | 2 |
| DSL (poor) | 70 | 2000 | 2 |
| DSL (good) | 40 | 8000 | 0.5 |
| WIFI (good) | 40 | 30000 | 0.2 |
| Starlink | 20 | - | 2.5 |

Example using 3G profile:

```
comcast --latency=250 --target-bw=750 --packet-loss=1.5%
```

Sources: [README.md:88-101]()

## Command Line Parameter Processing

```mermaid
flowchart TD
    CLI["CLI Input"] --> ArgumentParser["flag.Parse()"]
    ArgumentParser --> Validation["Input Validation"]
    
    Validation -->|"Addresses"| ParseAddrs["parseAddrs()"]
    Validation -->|"Packet Loss"| ParseLoss["parseLoss()"]
    Validation -->|"Ports"| ParsePorts["parsePorts()"]
    Validation -->|"Protocols"| ParseProtos["parseProtos()"]
    
    ParseAddrs --> IPv4["IPv4 Addresses"]
    ParseAddrs --> IPv6["IPv6 Addresses"]
    ParsePorts --> PortList["Port List/Ranges"]
    ParseProtos --> ProtoList["Protocol List"]
    ParseLoss --> LossValue["Loss Percentage"]
    
    IPv4 --> Config["throttler.Config"]
    IPv6 --> Config
    PortList --> Config
    ProtoList --> Config
    LossValue --> Config
    
    Config --> ThrottlerRun["throttler.Run()"]
```

Sources: [comcast.go:16-187]()

## Troubleshooting

### Common Issues

1. **Command not found**: Ensure Comcast is in your PATH after installation.
   ```
   export PATH=$PATH:$HOME/go/bin
   ```

2. **Permission denied**: Network configuration requires root privileges on most systems.
   ```
   sudo comcast [flags]
   ```

3. **Incorrect network interface**: Use `ifconfig` or `ip addr` to identify the correct network interface name.

4. **Unable to reset conditions**: If `--stop` doesn't work, you can manually reset:
   - Linux: `sudo tc qdisc del dev [device] root netem`
   - BSD/OSX: `sudo ipfw delete 1`

### Dry Run Mode

When troubleshooting, use the `--dry-run` flag to see what commands Comcast would execute without actually running them:

```
comcast --dry-run --latency=250 --target-bw=1000
```

Sources: [README.md:42-86]()

## Next Steps

For more detailed information about:
- The internal architecture of Comcast, see [System Architecture](#3)
- Platform-specific implementations, see [Platform-Specific Implementations](#4)
- Network condition profiles, see [Network Condition Profiles](#5)

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [comcast.go](comcast.go)
- [throttler/throttler.go](throttler/throttler.go)

</details>



This document outlines the high-level architecture of the Comcast network condition simulator. It covers the core components of the system, their relationships, and the flow of operations from command-line input to network configuration. For specific details about using the command-line interface, see [Command Line Interface](#3.1). For information about platform-specific implementations, see [Platform-Specific Implementations](#4).

## 1. Architecture Overview

Comcast employs a modular architecture designed to work across multiple operating systems while providing a consistent interface for simulating network conditions. The system follows a layered approach where user commands are translated into platform-specific network configurations.

```mermaid
flowchart TD
    User["User"] -->|"CLI Commands"| CLI["Comcast CLI"]
    CLI -->|"Creates Config"| Core["Throttler Core"]
    Core -->|"Platform Detection"| PlatformSelect{"Platform Selector"}
    
    PlatformSelect -->|"Linux"| TCThrottler["tcThrottler"]
    PlatformSelect -->|"macOS Yosemite+"| PFCTLThrottler["pfctlThrottler"]
    PlatformSelect -->|"FreeBSD/older macOS"| IPFWThrottler["ipfwThrottler"]
    
    TCThrottler -->|"Executes"| LinuxCmds["tc/iptables commands"]
    PFCTLThrottler -->|"Executes"| DarwinCmds["pfctl/dnctl commands"]
    IPFWThrottler -->|"Executes"| BSDCmds["ipfw commands"]
    
    LinuxCmds -->|"Configures"| Network["Network Stack"]
    DarwinCmds -->|"Configures"| Network
    BSDCmds -->|"Configures"| Network
```

Sources: [throttler/throttler.go:90-140](throttler/throttler.go:90-140), [comcast.go:16-54](comcast.go:16-54)

## 2. Key Components

The system consists of several key components that work together to provide network condition simulation functionality.

### 2.1 Command Line Interface

The CLI component is responsible for parsing user input arguments and converting them into a configuration object that can be processed by the core throttler system.

```mermaid
classDiagram
    class main {
        +main()
        -parseLoss(string) float64
        -parseAddrs(string) ([]string, []string)
        -parsePorts(string) []string
        -parsePort(string) int
        -validPort(string) bool
        -validRange(string) bool
        -portHigher(string, string) bool
        -parseProtos(string) []string
    }
    
    class Config {
        +Device string
        +Stop bool
        +Latency int
        +TargetBandwidth int
        +DefaultBandwidth int
        +PacketLoss float64
        +TargetIps []string
        +TargetIps6 []string
        +TargetPorts []string
        +TargetProtos []string
        +DryRun bool
    }
    
    main ..> Config : creates
```

Sources: [comcast.go:16-187](comcast.go:16-187), [throttler/throttler.go:22-35](throttler/throttler.go:22-35)

### 2.2 Core Throttler System

The throttler package acts as the core of the system, defining interfaces and implementing platform detection logic. It delegates actual network configuration to platform-specific implementations.

```mermaid
classDiagram
    class Config {
        +Device string
        +Stop bool
        +Latency int
        +TargetBandwidth int
        +DefaultBandwidth int
        +PacketLoss float64
        +TargetIps []string
        +TargetIps6 []string
        +TargetPorts []string
        +TargetProtos []string
        +DryRun bool
    }
    
    class Run {
        +Run(Config) void
    }
    
    class throttler {
        <<interface>>
        +setup(*Config) error
        +teardown(*Config) error
        +exists() bool
        +check() string
    }
    
    class commander {
        <<interface>>
        +execute(string) error
        +executeGetLines(string) ([]string, error)
        +commandExists(string) bool
    }
    
    class tcThrottler {
        -commander commander
        +setup(*Config) error
        +teardown(*Config) error
        +exists() bool
        +check() string
    }
    
    class pfctlThrottler {
        -commander commander
        +setup(*Config) error
        +teardown(*Config) error
        +exists() bool
        +check() string
    }
    
    class ipfwThrottler {
        -commander commander
        +setup(*Config) error
        +teardown(*Config) error
        +exists() bool
        +check() string
    }
    
    class shellCommander {
        +execute(string) error
        +executeGetLines(string) ([]string, error)
        +commandExists(string) bool
    }
    
    class dryRunCommander {
        +execute(string) error
        +executeGetLines(string) ([]string, error)
        +commandExists(string) bool
    }
    
    Run ..> throttler : uses
    Run ..> commander : creates
    throttler <|.. tcThrottler : implements
    throttler <|.. pfctlThrottler : implements
    throttler <|.. ipfwThrottler : implements
    commander <|.. shellCommander : implements
    commander <|.. dryRunCommander : implements
    tcThrottler o-- commander : contains
    pfctlThrottler o-- commander : contains
    ipfwThrottler o-- commander : contains
```

Sources: [throttler/throttler.go:22-195](throttler/throttler.go:22-195)

## 3. Control Flow

The following sequence diagram illustrates the flow of operations from user input to network configuration:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "Comcast CLI"
    participant Run as "throttler.Run()"
    participant PlatDet as "Platform Detection"
    participant Throttler as "Platform Throttler"
    participant OS as "OS Network Stack"
    
    User->>CLI: Input command with flags
    CLI->>CLI: Parse arguments
    CLI->>CLI: Validate inputs
    CLI->>Run: Call with Config
    Run->>Run: Set dry run mode
    Run->>PlatDet: Detect platform
    
    alt Linux
        PlatDet->>Throttler: Create tcThrottler
    else macOS with pfctl
        PlatDet->>Throttler: Create pfctlThrottler
    else FreeBSD/macOS with ipfw
        PlatDet->>Throttler: Create ipfwThrottler
    end
    
    alt Setup mode
        Run->>Throttler: Check if already exists
        Throttler->>Throttler: setup(config)
        Throttler->>OS: Execute setup commands
    else Teardown mode
        Run->>Throttler: Check if exists
        Throttler->>Throttler: teardown(config)
        Throttler->>OS: Execute teardown commands
    end
    
    Throttler-->>Run: Return result
    Run-->>CLI: Return
    CLI-->>User: Display result
```

Sources: [comcast.go:16-54](comcast.go:16-54), [throttler/throttler.go:56-140](throttler/throttler.go:56-140)

## 4. Configuration Model

The `Config` struct is the central data structure that encapsulates all user settings for network condition simulation. It is created by the CLI component and passed to the throttler system.

| Field | Type | Description |
|-------|------|-------------|
| Device | string | Network interface to apply rules to (defaults to eth0) |
| Stop | bool | Whether to stop/remove existing rules |
| Latency | int | Artificial latency to add in milliseconds |
| TargetBandwidth | int | Bandwidth limit for targeted traffic (kbit/s) |
| DefaultBandwidth | int | Bandwidth limit for non-targeted traffic (kbit/s) |
| PacketLoss | float64 | Percentage of packets to drop |
| TargetIps | []string | IPv4 addresses or CIDR ranges to target |
| TargetIps6 | []string | IPv6 addresses or CIDR ranges to target |
| TargetPorts | []string | TCP/UDP ports to target |
| TargetProtos | []string | Protocols to target (tcp, udp, icmp) |
| DryRun | bool | Whether to only print commands without executing them |

Sources: [throttler/throttler.go:22-35](throttler/throttler.go:22-35), [comcast.go:41-53](comcast.go:41-53)

## 5. Platform Detection and Selection

The system dynamically selects the appropriate throttler implementation based on the host operating system and available commands.

```mermaid
flowchart TD
    Start["Run()"] --> OS{"Detect OS"}
    
    OS -->|"runtime.GOOS == linux"| Linux["Create tcThrottler"]
    OS -->|"runtime.GOOS == darwin"| Darwin["Check available tools"]
    OS -->|"runtime.GOOS == freebsd"| FreeBSD["Create ipfwThrottler"]
    OS -->|"Other OS"| UnsupportedOS["Error: Unsupported OS"]
    
    Darwin -->|"pfctl exists"| PfctlT["Create pfctlThrottler"]
    Darwin -->|"ipfw exists"| IpfwT["Create ipfwThrottler"]
    Darwin -->|"Neither exists"| Error["Error: No firewall tool"]
    
    Linux --> Config["Set default device if needed"]
    FreeBSD --> CheckDevice["Check if device specified"]
    PfctlT --> Config
    IpfwT --> Config
    
    CheckDevice -->|"Device not specified"| DeviceError["Error: Device required"]
    CheckDevice -->|"Device specified"| Config
    
    Config --> RunMode{"Config.Stop?"}
    
    RunMode -->|"true"| Teardown["Call teardown()"]
    RunMode -->|"false"| Setup["Call setup()"]
```

Sources: [throttler/throttler.go:90-140](throttler/throttler.go:90-140)

## 6. Command Execution System

The `commander` interface abstracts command execution, allowing for both actual execution (`shellCommander`) and simulation (`dryRunCommander`).

```mermaid
classDiagram
    class commander {
        <<interface>>
        +execute(string) error
        +executeGetLines(string) ([]string, error)
        +commandExists(string) bool
    }
    
    class shellCommander {
        +execute(string) error
        +executeGetLines(string) ([]string, error)
        +commandExists(string) bool
    }
    
    class dryRunCommander {
        +execute(string) error
        +executeGetLines(string) ([]string, error)
        +commandExists(string) bool
    }
    
    commander <|.. shellCommander : implements
    commander <|.. dryRunCommander : implements
    
    note for shellCommander "Executes commands via shell\nReturns real output"
    note for dryRunCommander "Prints commands without execution\nSimulates success"
```

Sources: [throttler/throttler.go:44-195](throttler/throttler.go:44-195)

## 7. Setup and Teardown Process

The system follows a consistent pattern for both setting up and tearing down network condition rules:

```mermaid
flowchart TD
    subgraph "setup(throttler, config)"
        SetupStart["Start"] --> SetupCheck{"t.exists()?"}
        SetupCheck -->|"true"| SetupError["Error: Rules already setup"]
        SetupCheck -->|"false"| CallSetup["t.setup(config)"]
        CallSetup --> SetupOK{"Success?"}
        SetupOK -->|"false"| SetupFail["Error: Setup failed"]
        SetupOK -->|"true"| SetupDone["Success message\nShow check/reset commands"]
    end
    
    subgraph "teardown(throttler, config)"
        TeardownStart["Start"] --> TeardownCheck{"t.exists()?"}
        TeardownCheck -->|"false"| TeardownError["Error: Rules not setup"]
        TeardownCheck -->|"true"| CallTeardown["t.teardown(config)"]
        CallTeardown --> TeardownOK{"Success?"}
        TeardownOK -->|"false"| TeardownFail["Error: Teardown failed"]
        TeardownOK -->|"true"| TeardownDone["Success message\nShow check/restart commands"]
    end
```

Sources: [throttler/throttler.go:56-86](throttler/throttler.go:56-86)

## 8. Design Patterns

The Comcast system employs several design patterns to achieve its goals:

1. **Strategy Pattern**: The `throttler` interface allows different throttling implementations to be selected at runtime based on the platform.

2. **Command Pattern**: The `commander` interface abstracts command execution, allowing for actual execution or simulated execution in dry-run mode.

3. **Factory Pattern**: The `Run` function acts as a factory that creates the appropriate throttler implementation based on platform detection.

4. **Facade Pattern**: The `throttler.Run` function provides a simplified interface to the complex subsystem of platform-specific network configuration.

Sources: [throttler/throttler.go:37-140](throttler/throttler.go:37-140)

## 9. System Constraints and Limitations

- The system requires appropriate privileges to modify network settings (usually root/administrator access)
- Platform support is limited to Linux, macOS, and FreeBSD
- Network interface naming conventions differ across platforms (defaults to eth0 where applicable)
- Implementation details vary by platform due to the use of different underlying network tools

Sources: [throttler/throttler.go:101-133](throttler/throttler.go:101-133)

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [comcast.go](comcast.go)

</details>



## Purpose and Scope

This document describes the Command Line Interface (CLI) component of Comcast, providing details on how users interact with the tool through command-line arguments. The CLI handles argument parsing, input validation, and transformation into configuration objects that drive the underlying network throttling system.

For information on how the throttling system implements these configurations across different platforms, see [Core Throttling System](#3.2).

## Command Line Options

Comcast offers a comprehensive set of command-line options for configuring network condition simulations:

| Option | Description | Default |
|--------|-------------|---------|
| `--device` | Network interface to apply rules to | "" (system-dependent default) |
| `--stop` | Stop active packet controls | false |
| `--latency` | Additional latency in milliseconds | -1 (not applied) |
| `--target-bw` | Target bandwidth limit in kbit/s (slow-lane) | -1 (not applied) |
| `--default-bw` | Default bandwidth limit in kbit/s (fast-lane) | -1 (not applied) |
| `--packet-loss` | Packet loss percentage | "0" (no loss) |
| `--target-addr` | Target addresses (e.g., 10.0.0.1, 10.0.0.0/24, 2001:db8:a::123) | "" (all addresses) |
| `--target-port` | Target port(s) (e.g., 80, 1:65535, 22,80,443) | "" (all ports) |
| `--target-proto` | Target protocol(s) | "tcp,udp,icmp" |
| `--dry-run` | Only log commands without execution | false |
| `--version` | Print Comcast's version | false |

Sources: [comcast.go:18-31]()

## Command Processing Flow

The CLI follows a structured flow to process user input into actionable network configuration:

### Command Processing Flow Diagram

```mermaid
flowchart TB
    User["User"] -->|"Command line arguments"| MainFunc["main() function"]
    MainFunc -->|"flag.Parse()"| FlagParsing["Parse command line flags"]
    FlagParsing -->|"Check version flag"| VersionCheck{"Version requested?"}
    VersionCheck -->|"Yes"| PrintVersion["Print version and exit"]
    VersionCheck -->|"No"| InputValidation["Input validation"]
    
    InputValidation -->|"parseAddrs()"| AddrParsing["Parse target addresses"]
    InputValidation -->|"parseLoss()"| LossParsing["Parse packet loss"]
    InputValidation -->|"parsePorts()"| PortParsing["Parse target ports"]
    InputValidation -->|"parseProtos()"| ProtoParsing["Parse target protocols"]
    
    AddrParsing --> ConfigCreate["Create throttler.Config"]
    LossParsing --> ConfigCreate
    PortParsing --> ConfigCreate
    ProtoParsing --> ConfigCreate
    
    ConfigCreate -->|"throttler.Run(config)"| ThrottlerExecution["Execute throttler"]
    ThrottlerExecution --> PlatformSelect{"Platform detection"}
    
    PlatformSelect -->|"Linux"| TcImpl["tc/iptables implementation"]
    PlatformSelect -->|"macOS (Yosemite+)"| PfctlImpl["pfctl implementation"]
    PlatformSelect -->|"FreeBSD/older macOS"| IpfwImpl["ipfw implementation"]
    
    TcImpl --> NetworkConditions["Network conditions applied"]
    PfctlImpl --> NetworkConditions
    IpfwImpl --> NetworkConditions
```

Sources: [comcast.go:16-54]()

## Input Validation and Parsing

Comcast performs comprehensive validation of user inputs through specialized parsing functions:

### Input Parsing Architecture

```mermaid
classDiagram
    class main {
        +main()
        +parseLoss(string) float64
        +parseAddrs(string) ([]string, []string)
        +parsePorts(string) []string
        +parsePort(string) int
        +validPort(string) bool
        +validRange(string) bool
        +portHigher(string, string) bool
        +parseProtos(string) []string
    }
    
    class throttler {
        +Config
        +Run(*Config) error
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
    
    main --> throttler : Creates and passes
    throttler *-- Config : Contains
    
    note for main "Validates and transforms user input"
    note for Config "Holds parsed configuration"
    note for throttler "Applies network conditions"
```

Sources: [comcast.go:56-187]()

### Address Parsing

The `parseAddrs()` function handles both IPv4 and IPv6 addresses and CIDR ranges:

1. Split input by commas to handle multiple addresses
2. For each address:
   - Try to parse as a single IP address with `net.ParseIP()`
   - If successful, determine if IPv4 or IPv6
   - If unsuccessful, try to parse as CIDR notation with `net.ParseCIDR()`
   - Exit with error if neither parsing method succeeds
3. Return separate lists for IPv4 and IPv6 addresses

Sources: [comcast.go:69-99]()

### Port Parsing

The `parsePorts()` function validates port specifications:

1. Split input by commas to handle multiple port entries
2. For each entry:
   - If it contains ':', validate as port range using `validRange()`
   - Otherwise, validate as single port using `validPort()`
3. Port ranges must have valid start and end ports with start < end
4. Individual ports must be valid numbers between 1 and 65535
5. Exit with error if any port specification is invalid

Sources: [comcast.go:102-166]()

### Protocol Parsing

The `parseProtos()` function validates protocol specifications:

1. Split input by commas to handle multiple protocols
2. Convert each protocol name to lowercase
3. Verify each protocol is one of: "tcp", "udp", or "icmp"
4. Exit with error if any invalid protocol is specified

Sources: [comcast.go:168-187]()

### Packet Loss Parsing

The `parseLoss()` function processes packet loss input:

1. Remove '%' symbol if present
2. Convert string to float64
3. Exit with error if conversion fails

Sources: [comcast.go:56-67]()

## CLI to Configuration Mapping

The CLI transforms validated user inputs into a structured configuration object:

### CLI to Configuration Mapping Diagram

```mermaid
flowchart LR
    subgraph "CLI Flags"
        device["--device"]
        stop["--stop"]
        latency["--latency"]
        targetBw["--target-bw"]
        defaultBw["--default-bw"]
        packetLoss["--packet-loss"]
        targetAddr["--target-addr"]
        targetPort["--target-port"]
        targetProto["--target-proto"]
        dryRun["--dry-run"]
    end

    subgraph "Parsing Functions"
        parseLoss["parseLoss()"]
        parseAddrs["parseAddrs()"]
        parsePorts["parsePorts()"]
        parseProtos["parseProtos()"]
    end

    subgraph "throttler.Config"
        cfgDevice["Device"]
        cfgStop["Stop"]
        cfgLatency["Latency"]
        cfgTargetBw["TargetBandwidth"]
        cfgDefaultBw["DefaultBandwidth"]
        cfgPacketLoss["PacketLoss"]
        cfgTargetIPs["TargetIps"]
        cfgTargetIPs6["TargetIps6"]
        cfgTargetPorts["TargetPorts"]
        cfgTargetProtos["TargetProtos"]
        cfgDryRun["DryRun"]
    end

    device --> cfgDevice
    stop --> cfgStop
    latency --> cfgLatency
    targetBw --> cfgTargetBw
    defaultBw --> cfgDefaultBw
    
    packetLoss --> parseLoss
    parseLoss --> cfgPacketLoss
    
    targetAddr --> parseAddrs
    parseAddrs --> cfgTargetIPs
    parseAddrs --> cfgTargetIPs6
    
    targetPort --> parsePorts
    parsePorts --> cfgTargetPorts
    
    targetProto --> parseProtos
    parseProtos --> cfgTargetProtos
    
    dryRun --> cfgDryRun
```

Sources: [comcast.go:41-53]()

## Platform Support Considerations

The CLI behavior is consistent across platforms, but available options vary by platform:

| Platform | Supported Options |
|----------|------------------|
| Linux | All options (full support) |
| macOS (Yosemite+) | All options (via pfctl) |
| FreeBSD/older macOS | Limited to device, latency, target bandwidth, and packet loss (via ipfw) |

For platform-specific implementation details, see [Platform-Specific Implementations](#4).

Sources: [README.md:22-30]()

## Example Usage

Here are common usage examples for Comcast:

```bash
# Add 250ms latency, limit bandwidth to 1Mbps, introduce 10% packet loss
comcast --device=eth0 --latency=250 --target-bw=1000 --packet-loss=10%

# Target specific IPs/networks using specific protocols
comcast --latency=250 --target-addr=8.8.8.8,10.0.0.0/24 --target-proto=tcp,udp

# Target specific ports
comcast --latency=100 --target-port=80,443,1000:2000

# Preview commands without executing (dry run)
comcast --latency=100 --packet-loss=5% --dry-run

# Stop active throttling
comcast --stop
```

Sources: [README.md:24-40]()

## Error Handling

The CLI employs straightforward error handling for invalid inputs:

1. When invalid input is detected in any parsing function, an error message is printed to stdout
2. The program exits with status code 1
3. Error messages identify the specific invalid input that caused the failure

This approach ensures users receive immediate feedback about configuration problems.

Sources: [comcast.go:92-94](), [comcast.go:112-113](), [comcast.go:118-119](), [comcast.go:180-181]()

---

# Page: Core Throttling System

# Core Throttling System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [throttler/throttler.go](throttler/throttler.go)

</details>



## Purpose and Scope

The Core Throttling System is the central component of the Comcast network condition simulator that abstracts platform-specific network throttling implementations behind a common interface. This page documents the design, interfaces, and abstractions that enable Comcast to work across multiple operating systems while maintaining a consistent API.

For information about the command-line interface, see [Command Line Interface](#3.1). For details about platform-specific implementations, see [Platform-Specific Implementations](#4).

## System Architecture

The Core Throttling System follows a modular design with well-defined interfaces that enable platform independence. The system is built around two key interfaces: `throttler` and `commander`, which work together to configure network conditions on different operating systems.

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
    
    class throttler {
        <<interface>>
        +setup(*Config) error
        +teardown(*Config) error
        +exists() bool
        +check() string
    }
    
    class commander {
        <<interface>>
        +execute(string) error
        +executeGetLines(string) ([]string, error)
        +commandExists(string) bool
    }
    
    class tcThrottler {
        -commander commander
        +setup(*Config) error
        +teardown(*Config) error
        +exists() bool
        +check() string
    }
    
    class pfctlThrottler {
        -commander commander
        +setup(*Config) error
        +teardown(*Config) error
        +exists() bool
        +check() string
    }
    
    class ipfwThrottler {
        -commander commander
        +setup(*Config) error
        +teardown(*Config) error
        +exists() bool
        +check() string
    }
    
    class shellCommander {
        +execute(string) error
        +executeGetLines(string) ([]string, error)
        +commandExists(string) bool
    }
    
    class dryRunCommander {
        +execute(string) error
        +executeGetLines(string) ([]string, error)
        +commandExists(string) bool
    }
    
    throttler <|.. tcThrottler
    throttler <|.. pfctlThrottler
    throttler <|.. ipfwThrottler
    commander <|.. shellCommander
    commander <|.. dryRunCommander
    
    tcThrottler o-- commander : uses
    pfctlThrottler o-- commander : uses
    ipfwThrottler o-- commander : uses
```

Sources: [throttler/throttler.go:22-48]()

### Configuration Structure

The `Config` struct contains all the parameters needed to configure network throttling:

| Parameter | Type | Description |
|-----------|------|-------------|
| Device | string | Network interface to throttle (e.g., "eth0") |
| Stop | bool | Flag to determine whether to set up or tear down throttling |
| Latency | int | Artificial latency to add in milliseconds |
| TargetBandwidth | int | Bandwidth limit for targeted traffic in Kbps |
| DefaultBandwidth | int | Bandwidth limit for non-targeted traffic in Kbps |
| PacketLoss | float64 | Percentage of packets to drop |
| TargetIps | []string | List of IPv4 addresses to target for throttling |
| TargetIps6 | []string | List of IPv6 addresses to target for throttling |
| TargetPorts | []string | List of ports to target for throttling |
| TargetProtos | []string | List of protocols to target for throttling |
| DryRun | bool | Flag to only output commands without executing them |

Sources: [throttler/throttler.go:22-35]()

### Core Interfaces

The throttling system is built around two key interfaces:

1. **throttler interface**: Defines operations for setting up and tearing down network throttling configurations
   ```go
   type throttler interface {
       setup(*Config) error
       teardown(*Config) error
       exists() bool
       check() string
   }
   ```

2. **commander interface**: Abstracts command execution to support both actual execution and dry-run mode
   ```go
   type commander interface {
       execute(string) error
       executeGetLines(string) ([]string, error)
       commandExists(string) bool
   }
   ```

Sources: [throttler/throttler.go:37-48]()

## Command Execution Flow

The entry point for the throttling system is the `Run` function, which handles platform detection, commander selection, and operation execution.

```mermaid
flowchart TD
    Start["Run(cfg *Config)"] --> DryRunCheck{"cfg.DryRun?"}
    
    DryRunCheck -->|"Yes"| CreateDryCommander["c = &dryRunCommander{}"]
    DryRunCheck -->|"No"| CreateShellCommander["c = &shellCommander{}"]
    
    CreateDryCommander --> PlatformDetection["Detect platform\n(runtime.GOOS)"]
    CreateShellCommander --> PlatformDetection
    
    PlatformDetection -->|"freebsd"| FreeBSD["t = &ipfwThrottler{c}"]
    PlatformDetection -->|"darwin\n(macOS)"| DarwinCheck{"Check available\ncommands"}
    PlatformDetection -->|"linux"| Linux["t = &tcThrottler{c}"]
    PlatformDetection -->|"other"| Unsupported["Exit: Unsupported OS"]
    
    DarwinCheck -->|"pfctl exists"| PfctlThrottler["t = &pfctlThrottler{c}"]
    DarwinCheck -->|"ipfw exists"| IpfwThrottler["t = &ipfwThrottler{c}"]
    DarwinCheck -->|"neither exists"| NoTools["Exit: No firewall\ntools found"]
    
    FreeBSD --> OperationCheck{"cfg.Stop?"}
    Linux --> OperationCheck
    PfctlThrottler --> OperationCheck
    IpfwThrottler --> OperationCheck
    
    OperationCheck -->|"No"| Setup["setup(t, cfg)"]
    OperationCheck -->|"Yes"| Teardown["teardown(t, cfg)"]
    
    Setup --> Complete["Complete"]
    Teardown --> Complete
```

Sources: [throttler/throttler.go:90-140]()

## Platform Detection Mechanism

The Core Throttling System dynamically selects the appropriate implementation based on the operating system and available commands:

1. For **FreeBSD**, it uses the `ipfwThrottler` implementation
2. For **macOS (Darwin)**, it attempts to use `pfctl` first, falling back to `ipfw` if necessary
3. For **Linux**, it uses the `tcThrottler` implementation that utilizes `tc` and `iptables`

The platform detection code is straightforward:

```mermaid
flowchart TD
    Start["Platform Detection"] --> CheckOS{"runtime.GOOS?"}
    
    CheckOS -->|"freebsd"| FreeBSD["Use ipfwThrottler"]
    CheckOS -->|"darwin"| Darwin["Check available commands"]
    CheckOS -->|"linux"| Linux["Use tcThrottler"]
    CheckOS -->|"other"| Unsupported["Exit: Unsupported platform"]
    
    Darwin --> CheckPfctl{"pfctl exists?"}
    CheckPfctl -->|"Yes"| UsePfctl["Use pfctlThrottler"]
    CheckPfctl -->|"No"| CheckIpfw{"ipfw exists?"}
    CheckIpfw -->|"Yes"| UseIpfw["Use ipfwThrottler"]
    CheckIpfw -->|"No"| NoTools["Exit: No suitable tools"]
```

Sources: [throttler/throttler.go:101-133]()

## Commander Pattern

The Core Throttling System uses a commander pattern to abstract command execution, which enables:

1. Actual command execution in normal mode
2. Command display without execution in dry-run mode

This pattern provides a clean separation between command generation and execution, making the system more testable and flexible.

### Shell Commander

The `shellCommander` implementation executes commands on the system:

```mermaid
sequenceDiagram
    participant C as "shellCommander"
    participant OS as "Operating System"
    
    Note over C: execute(cmd string)
    C->>OS: exec.Command("/bin/sh", "-c", cmd).Run()
    OS-->>C: Return execution result
    
    Note over C: executeGetLines(cmd string)
    C->>OS: Execute command with pipe for stdout
    OS-->>C: Return command output as lines
    
    Note over C: commandExists(cmd string)
    C->>OS: exec.LookPath(cmd)
    OS-->>C: Return whether command exists
```

Sources: [throttler/throttler.go:156-195]()

### Dry Run Commander

The `dryRunCommander` implementation simply prints commands without executing them:

```mermaid
sequenceDiagram
    participant C as "dryRunCommander"
    participant Console as "Console"
    
    Note over C: execute(cmd string)
    C->>Console: fmt.Println(cmd)
    C-->>C: Return nil (success)
    
    Note over C: executeGetLines(cmd string)
    C->>Console: fmt.Println(cmd)
    C-->>C: Return empty string slice
    
    Note over C: commandExists(cmd string)
    C-->>C: Always return true
```

Sources: [throttler/throttler.go:142-154]()

## Setup and Teardown Operations

The Core Throttling System provides two main operation flows:

### Setup Flow

```mermaid
flowchart TD
    Start["setup(t throttler, cfg *Config)"] --> CheckExists{"t.exists()?"}
    
    CheckExists -->|"Yes"| AlreadySetup["Exit: Already setup"]
    CheckExists -->|"No"| CallSetup["t.setup(cfg)"]
    
    CallSetup -->|"Error"| SetupFailed["Exit: Setup failed"]
    CallSetup -->|"Success"| Success["Display success message\nand usage instructions"]
```

Sources: [throttler/throttler.go:56-70]()

### Teardown Flow

```mermaid
flowchart TD
    Start["teardown(t throttler, cfg *Config)"] --> CheckExists{"t.exists()?"}
    
    CheckExists -->|"No"| NotSetup["Exit: Not setup"]
    CheckExists -->|"Yes"| CallTeardown["t.teardown(cfg)"]
    
    CallTeardown -->|"Error"| TeardownFailed["Exit: Teardown failed"]
    CallTeardown -->|"Success"| Success["Display success message\nand usage instructions"]
```

Sources: [throttler/throttler.go:72-86]()

## System Integration

The Core Throttling System integrates with the rest of the Comcast tool as follows:

```mermaid
sequenceDiagram
    participant CLI as "Command Line Interface"
    participant Run as "throttler.Run()"
    participant Platform as "Platform Detection"
    participant ThrottlerImpl as "Throttler Implementation"
    participant Commander as "Commander"
    participant OS as "Operating System"
    
    CLI->>Run: Pass Config object
    Run->>Run: Select Commander based on DryRun flag
    Run->>Platform: Detect platform
    Platform->>Run: Return appropriate throttler implementation
    
    alt cfg.Stop is false
        Run->>ThrottlerImpl: setup(cfg)
        ThrottlerImpl->>Commander: execute commands
        alt Dry Run
            Commander->>CLI: Print commands
        else Normal Run
            Commander->>OS: Execute commands
            OS-->>Commander: Return results
        end
        Commander-->>ThrottlerImpl: Return results
    else cfg.Stop is true
        Run->>ThrottlerImpl: teardown(cfg)
        ThrottlerImpl->>Commander: execute commands
        alt Dry Run
            Commander->>CLI: Print commands
        else Normal Run
            Commander->>OS: Execute commands
            OS-->>Commander: Return results
        end
        Commander-->>ThrottlerImpl: Return results
    end
    
    ThrottlerImpl-->>Run: Return success/failure
    Run-->>CLI: Return results
```

Sources: [throttler/throttler.go:56-195]()

## Summary

The Core Throttling System is a well-designed abstraction layer that enables the Comcast tool to work across multiple operating systems while presenting a unified interface. Key features include:

1. A clear interface design that separates throttling logic from command execution
2. Platform detection that selects the appropriate implementation at runtime
3. A commander pattern that supports both actual execution and dry-run mode
4. Consistent setup and teardown operations across all platforms

This architecture makes the system extensible for supporting additional platforms in the future while maintaining backward compatibility.

Sources: [throttler/throttler.go:22-195]()

---

# Page: Platform-Specific Implementations

# Platform-Specific Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [throttler/ipfw.go](throttler/ipfw.go)
- [throttler/pfctl.go](throttler/pfctl.go)
- [throttler/pfctl_test.go](throttler/pfctl_test.go)
- [throttler/tc.go](throttler/tc.go)
- [throttler/throttler.go](throttler/throttler.go)

</details>



## Overview

This page documents the platform-specific throttler implementations in the Comcast network condition simulator. It explains how network traffic shaping is accomplished across different operating systems (Linux, macOS, and FreeBSD) using their native traffic control mechanisms.

For information about the core architecture and throttling system, see [Core Throttling System](#3.2). For details on using specific implementations, refer to the individual pages for [Linux Implementation](#4.1), [macOS Implementation](#4.2), and [FreeBSD/Older macOS Implementation](#4.3).

Sources: [throttler/throttler.go:37-42](), [throttler/throttler.go:101-133]()

## Platform Implementation Architecture

```mermaid
classDiagram
    class Throttler {
        <<interface>>
        +setup(*Config) error
        +teardown(*Config) error
        +exists() bool
        +check() string
    }
    
    class TcThrottler {
        -commander c
        +setup(*Config) error
        +teardown(*Config) error
        +exists() bool
        +check() string
    }
    
    class PfctlThrottler {
        -commander c
        +setup(*Config) error
        +teardown(*Config) error
        +exists() bool
        +check() string
        -isFirewallRunning() bool
        -executeAndParse(string, string) bool
        -buildConfigCommand(*Config) []string
    }
    
    class IpfwThrottler {
        -commander c
        +setup(*Config) error
        +teardown(*Config) error
        +exists() bool
        +check() string
        -buildConfigCommand(*Config) string
    }
    
    Throttler <|.. TcThrottler : Linux
    Throttler <|.. PfctlThrottler : macOS (Yosemite+)
    Throttler <|.. IpfwThrottler : FreeBSD/older macOS
```

Sources: [throttler/throttler.go:37-42](), [throttler/tc.go:39-283](), [throttler/pfctl.go:26-211](), [throttler/ipfw.go:15-64]()

## Platform Detection and Selection

Comcast determines which throttler implementation to use based on the detected operating system:

```mermaid
flowchart TD
    Start("Runtime Platform Detection") --> CheckOS{"runtime.GOOS?"}
    
    CheckOS -->|"linux"| LinuxImpl["Create tcThrottler"]
    CheckOS -->|"darwin"| CheckDarwin{"Check Available\nFirewall Tools"}
    CheckOS -->|"freebsd"| FreeBSDImpl["Create ipfwThrottler"]
    CheckOS -->|"other"| Unsupported["Exit: Unsupported OS"]
    
    CheckDarwin -->|"pfctl exists"| PfctlImpl["Create pfctlThrottler"]
    CheckDarwin -->|"ipfw exists"| IpfwImpl["Create ipfwThrottler"]
    CheckDarwin -->|"neither exists"| NoTools["Exit: No usable\nfirewall tools"]
    
    LinuxImpl --> SetupThrottler["Configure throttler\nbased on user input"]
    PfctlImpl --> SetupThrottler
    IpfwImpl --> SetupThrottler
    FreeBSDImpl --> SetupThrottler
```

The platform detection and selection process is implemented in the `Run` function of the throttler package. It creates the appropriate throttler implementation based on the operating system:

- For Linux: Creates a `tcThrottler` instance
- For macOS: Checks for `pfctl` first, then falls back to `ipfw`
- For FreeBSD: Creates an `ipfwThrottler` instance
- For all other platforms: Shows an error and exits

Sources: [throttler/throttler.go:90-140]()

## Common Throttler Interface

All platform-specific implementations must implement the `throttler` interface, which consists of the following methods:

| Method | Purpose |
|--------|---------|
| `setup(*Config) error` | Configures the network throttling according to parameters in Config |
| `teardown(*Config) error` | Removes all network throttling configurations |
| `exists() bool` | Checks if throttling rules are already set up |
| `check() string` | Returns a command that can be run to verify the current status |

The `commander` interface abstracts the execution of shell commands and provides two concrete implementations:
- `shellCommander`: Executes actual shell commands
- `dryRunCommander`: Logs commands without executing them (for debugging and testing)

Sources: [throttler/throttler.go:37-52](), [throttler/throttler.go:142-195]()

## Platform Implementation Details

### Linux Implementation (tc/iptables)

The Linux implementation (`tcThrottler`) uses the Traffic Control (`tc`) subsystem and `iptables` to shape network traffic. It is the most complex implementation with a multistep process:

```mermaid
flowchart TD
    Setup("Setup Process") --> AddRoot["Add Root QDisc\n(HTB discipline)"]
    AddRoot --> AddDefault["Add Default Class\n(handles non-target traffic)"]
    AddDefault --> AddTarget["Add Target Class\n(for throttled traffic)"]
    AddTarget --> AddNetem["Add Netem Rule\n(applies actual constraints)"]
    AddNetem --> AddIPTables["Add IPTables Rules\n(route traffic to target class)"]
    
    Teardown("Teardown Process") --> RemoveIPTables["Remove IPTables Rules"]
    RemoveIPTables --> RemoveRoot["Remove Root QDisc\n(cascades to all children)"]
```

Key components:
1. **Root QDisc**: The parent node that handles all traffic
2. **Default Class**: Handles all non-targeted traffic at default speed
3. **Target Class**: Contains traffic to be throttled
4. **Netem Rule**: Applies latency, bandwidth limits, and packet loss
5. **IPTables Rules**: Routes targeted traffic (by IP/port/protocol) to the target class

The implementation handles both IPv4 and IPv6 through `iptables` and `ip6tables` respectively.

Sources: [throttler/tc.go:39-119](), [throttler/tc.go:132-209](), [throttler/tc.go:211-271]()

### macOS Implementation (pfctl/dnctl)

The macOS implementation (`pfctlThrottler`) uses the Packet Filter (`pfctl`) and Dummynet Control (`dnctl`) utilities. This is for newer macOS versions (Yosemite and later):

```mermaid
flowchart TD
    Setup("Setup Process") --> EnableFW["Enable Firewall\n(pfctl -E)"]
    EnableFW --> CreateAnchor["Create Dummynet Anchor\n(in pf.conf)"]
    CreateAnchor --> AddRule["Add Dummynet Rule\n(route to pipe)"]
    AddRule --> ConfigPipe["Configure Pipe\n(apply constraints)"]
    
    Teardown("Teardown Process") --> ResetRules["Reset Firewall Rules\n(pfctl -f /etc/pf.conf)"]
    ResetRules --> DisableFW["Disable Firewall\n(pfctl -d)"]
    DisableFW --> FlushDnctl["Flush Dnctl Rules\n(dnctl -q flush)"]
```

Key components:
1. **pfctl**: Controls the packet filter firewall
2. **dnctl**: Controls the dummynet traffic shaper
3. **Anchor**: A container for firewall rules
4. **Pipe**: A traffic shaping construct that applies constraints

The implementation supports complex filtering by IP (both v4 and v6), port, and protocol.

Sources: [throttler/pfctl.go:26-116](), [throttler/pfctl.go:173-211]()

### FreeBSD/Older macOS Implementation (ipfw)

The FreeBSD implementation (`ipfwThrottler`) uses the `ipfw` firewall system, which is also present in older macOS versions. It is the simplest implementation:

```mermaid
flowchart TD
    Setup("Setup Process") --> AddPipe["Add Pipe Rule\n(ipfw add pipe)"]
    AddPipe --> ConfigPipe["Configure Pipe\n(apply constraints)"]
    
    Teardown("Teardown Process") --> DeleteRule["Delete Rule\n(ipfw delete 1)"]
```

Key components:
1. **ipfw**: The FreeBSD firewall that includes traffic shaping capabilities
2. **Pipe**: A traffic shaping construct that applies constraints

This implementation is more limited in its targeting abilities compared to the other implementations.

Sources: [throttler/ipfw.go:15-64]()

## Comparison of Implementations

| Feature | Linux (tc/iptables) | macOS (pfctl/dnctl) | FreeBSD/Older macOS (ipfw) |
|---------|---------------------|---------------------|----------------------------|
| Command complexity | High | Medium | Low |
| Latency support | Yes | Yes | Yes |
| Bandwidth limiting | Yes | Yes | Yes |
| Packet loss | Yes | Yes | Yes |
| IP targeting | IPv4 & IPv6 | IPv4 & IPv6 | Limited |
| Port targeting | Yes | Yes | Limited |
| Protocol targeting | Yes | Yes | Limited |
| Multi-step setup | Yes | Yes | No |
| Configuration granularity | High | Medium | Basic |

Sources: [throttler/tc.go](), [throttler/pfctl.go](), [throttler/ipfw.go]()

## Command Flow

```mermaid
sequenceDiagram
    participant User
    participant Throttler as Core Throttler
    participant Platform as Platform Implementation
    participant Commander as Command Executor
    participant OS as Operating System
    
    User->>Throttler: Run(config)
    Throttler->>Throttler: Select platform implementation
    Throttler->>Throttler: Create appropriate commander
    Throttler->>Platform: setup(config) or teardown(config)
    
    loop For each command
        Platform->>Platform: Build command string
        Platform->>Commander: execute(cmd)
        Commander->>OS: Execute shell command
        OS-->>Commander: Return result
        Commander-->>Platform: Return status
    end
    
    Platform-->>Throttler: Return overall status
    Throttler-->>User: Display result
```

Sources: [throttler/throttler.go:56-86](), [throttler/throttler.go:142-195]()

## Implementation Command Structure

The following diagram shows how commands are structured for each platform implementation:

```mermaid
graph TD
    subgraph "Linux Commands"
        TC_Root["tc qdisc add dev {device} handle 10: root htb default 1"]
        TC_Default["tc class add dev {device} parent 10: classid 10:1 htb rate {rate}"]
        TC_Target["tc class add dev {device} parent 10: classid 10:10 htb rate {rate}"]
        TC_Netem["tc qdisc add dev {device} parent 10:10 handle 100: netem delay {delay} loss {loss}%"]
        IPT_Rules["iptables -A POSTROUTING -t mangle -p {proto} -d {ip} --dport {port} -j CLASSIFY --set-class 10:10"]
        
        TC_Root --> TC_Default
        TC_Root --> TC_Target
        TC_Target --> TC_Netem
        IPT_Rules -->|"classifies traffic"| TC_Target
    end
    
    subgraph "macOS Commands"
        PF_Enable["pfctl -E"]
        PF_Anchor["pfctl -f - (with dummynet-anchor \"mop\")"]
        PF_Rule["pfctl -a mop -f - (with dummynet rule)"]
        DN_Config["dnctl pipe 1 config delay {delay} bw {bw} plr {loss} mask {targets}"]
        
        PF_Enable --> PF_Anchor
        PF_Anchor --> PF_Rule
        PF_Rule --> DN_Config
    end
    
    subgraph "FreeBSD Commands"
        IPFW_Add["ipfw add 1 pipe 1 ip from any to any via {device}"]
        IPFW_Config["ipfw pipe 1 config delay {delay} bw {bw}Kbit/s plr {loss}"]
        
        IPFW_Add --> IPFW_Config
    end
```

Sources: [throttler/tc.go:12-36](), [throttler/pfctl.go:10-24](), [throttler/ipfw.go:8-13]()

## Extending with New Platform Implementations

To add support for a new platform, you would need to:

1. Create a new struct that implements the `throttler` interface
2. Add platform detection logic in the `Run` function in throttler.go
3. Implement the required methods:
   - `setup`: Configure the platform's traffic shaping
   - `teardown`: Clean up all configurations
   - `exists`: Check if rules are already set up
   - `check`: Provide a verification command

The new implementation would follow the same pattern as existing ones, using the platform's native traffic shaping capabilities.

Sources: [throttler/throttler.go:37-42](), [throttler/throttler.go:101-133]()

---

# Page: Linux Implementation (tc/iptables)

# Linux Implementation (tc/iptables)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [throttler/tc.go](throttler/tc.go)
- [throttler/tc_test.go](throttler/tc_test.go)

</details>



This page documents how Comcast implements network condition simulation on Linux systems using the Traffic Control (tc) subsystem and iptables. The Linux implementation is one of three platform-specific strategies in Comcast, alongside the macOS implementation (see [macOS Implementation (pfctl/dnctl)](#4.2)) and FreeBSD implementation (see [FreeBSD/Older macOS Implementation (ipfw)](#4.3)).

## Overview

The Linux implementation in Comcast uses the kernel's Traffic Control (tc) subsystem to shape traffic characteristics like bandwidth, latency, and packet loss. It combines this with iptables rules to selectively target specific IP addresses, ports, and protocols.

The implementation is encapsulated in the `tcThrottler` struct, which implements the `Throttler` interface defined in the core system.

```mermaid
graph TD
    subgraph "Linux Network Stack"
        direction TB
        User["User Application"] -->|"Outgoing Packets"| NetStack["Network Stack"]
        NetStack -->|"Mangle Table"| IPTables["iptables Classification"]
        IPTables -->|"Classify to 10:10"| TC["TC Framework"]
        TC -->|"Shaped Traffic"| NIC["Network Interface"]
    end

    subgraph "TC Framework Components"
        direction TB
        Root["Root QDisc (10:)"] -->|"Default traffic"| Default["Default Class (10:1)"]
        Root -->|"Target traffic"| Target["Target Class (10:10)"]
        Target -->|"Apply conditions"| Netem["Netem QDisc (100:)"]
    end
```

Sources: [throttler/tc.go:39-41](), [throttler/tc.go:11-37]()

## Internal Architecture

### Component Structure

The Linux implementation is built around several key components that work together:

```mermaid
classDiagram
    class tcThrottler {
        -commander c
        +setup(Config) error
        +teardown(Config) error
        +exists() bool
        +check() string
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
    
    class commander {
        <<interface>>
        +execute(string) error
        +executeGetLines(string) ([]string, error)
        +commandExists(string) bool
    }
    
    tcThrottler --> commander: uses
    tcThrottler ..> Config: consumes
```

Sources: [throttler/tc.go:39-41](), [throttler/tc.go:11-37]()

### Command Structure

The tc implementation uses a set of constants that define the command templates for both tc and iptables:

| Constant | Purpose | Command Template |
|----------|---------|-----------------|
| `tcRootQDisc` | Root QDisc definition | `dev %s handle 10: root` |
| `tcDefaultClass` | Default traffic class | `dev %s parent 10: classid 10:1` |
| `tcTargetClass` | Target traffic class | `dev %s parent 10: classid 10:10` |
| `tcNetemRule` | Network emulator rule | `dev %s parent 10:10 handle 100:` |
| `iptAddTarget` | Add iptables rule | `sudo %s -A POSTROUTING -t mangle -j CLASSIFY --set-class 10:10` |

Sources: [throttler/tc.go:11-37]()

## Traffic Control Hierarchy

The Linux implementation creates a hierarchical structure to handle traffic shaping:

```mermaid
graph TD
    Root["Root QDisc (HTB)
    handle 10:"] -->|"default traffic"| Default["Default Class
    classid 10:1
    normal bandwidth"]
    
    Root -->|"target traffic"| Target["Target Class
    classid 10:10
    limited bandwidth"]
    
    Target -->|"applied conditions"| Netem["Netem QDisc
    handle 100:
    latency, packet loss"]
    
    IPTables["iptables mangle
    POSTROUTING chain"] -->|"CLASSIFY
    --set-class 10:10"| Target
```

Sources: [throttler/tc.go:67-130]()

## Setup Process

The `setup` method in `tcThrottler` is responsible for applying network conditions. It follows a specific sequence:

```mermaid
sequenceDiagram
    participant T as tcThrottler
    participant R as Root QDisc
    participant D as Default Class
    participant TC as Target Class
    participant N as Netem Rule
    participant I as IPTables
    
    T->>R: 1. addRootQDisc()
    Note over R: HTB qdisc with handle 10:
    T->>D: 2. addDefaultClass()
    Note over D: Default class 10:1 with normal bandwidth
    T->>TC: 3. addTargetClass()
    Note over TC: Target class 10:10 with limited bandwidth
    T->>N: 4. addNetemRule()
    Note over N: Apply latency, bandwidth, packet loss
    T->>I: 5. addIptablesRules()
    Note over I: Classify packets to target class
```

Sources: [throttler/tc.go:43-65]()

### Step 1: Root QDisc Setup

The first step creates the root Hierarchical Token Bucket (HTB) queueing discipline:

```
sudo tc qdisc add dev <device> handle 10: root htb default 1
```

This establishes the top-level queuing discipline with a default class ID of 1.

Sources: [throttler/tc.go:67-74]()

### Step 2: Default Class Setup

Next, a default class is created for regular traffic:

```
sudo tc class add dev <device> parent 10: classid 10:1 htb rate <rate>kbit
```

This class handles traffic that doesn't match the target criteria, using either the specified default bandwidth or 1000000kbit.

Sources: [throttler/tc.go:76-91]()

### Step 3: Target Class Setup

A target class is created to handle throttled traffic:

```
sudo tc class add dev <device> parent 10: classid 10:10 htb rate <rate>kbit
```

This class applies bandwidth limitations based on the target bandwidth parameter.

Sources: [throttler/tc.go:93-108]()

### Step 4: Network Emulator Rule

A network emulator (netem) rule is applied to the target class:

```
sudo tc qdisc add dev <device> parent 10:10 handle 100: netem [delay <ms>ms] [rate <kbit>kbit] [loss <percent>%]
```

This is where the actual conditions (latency, packet loss) are applied to the targeted traffic.

Sources: [throttler/tc.go:110-130]()

### Step 5: IPTables Classification Rules

Finally, iptables rules are added to classify traffic to the target class:

```
sudo iptables -A POSTROUTING -t mangle -j CLASSIFY --set-class 10:10 [options]
```

These rules can match specific IP addresses, ports, and protocols as specified in the configuration.

Sources: [throttler/tc.go:132-209]()

#### IPv4 and IPv6 Support

The implementation handles both IPv4 and IPv6 addresses:

- IPv4 addresses use `iptables` commands
- IPv6 addresses use `ip6tables` commands

Both sets of rules are structured similarly but applied separately.

Sources: [throttler/tc.go:132-150](), [throttler/tc.go:152-209]()

## Teardown Process

The `teardown` method in `tcThrottler` is responsible for removing the network conditions. It follows these steps:

```mermaid
sequenceDiagram
    participant T as tcThrottler
    participant I as IPTables
    participant R as Root QDisc
    
    T->>I: 1. delIptablesRules()
    Note over I: Remove all classify rules
    T->>R: 2. delRootQDisc()
    Note over R: Remove root qdisc (cascades to all child qdiscs)
```

Sources: [throttler/tc.go:211-221]()

### Removing IPTables Rules

The implementation first lists all current iptables rules in the mangle table, then removes any rules that classify traffic to the target class:

```
sudo iptables -S -t mangle
sudo iptables -t mangle -D <matching rule>
```

This is repeated for both IPv4 and IPv6 rules.

Sources: [throttler/tc.go:223-261]()

### Removing Root QDisc

Finally, the root qdisc is removed, which automatically removes all child classes and qdiscs:

```
sudo tc qdisc del dev <device> handle 10: root
```

Sources: [throttler/tc.go:263-271]()

## Detection and Verification

The implementation includes methods to detect if throttling is currently active and to check the current status:

- `exists()`: Checks if netem rules are present
- `check()`: Returns the command to show detailed qdisc statistics

Sources: [throttler/tc.go:273-283]()

## Example Commands

Based on the test files, here are examples of the commands generated for common scenarios:

### Basic Packet Loss Setup

```
sudo tc qdisc add dev eth1 handle 10: root htb default 1
sudo tc class add dev eth1 parent 10: classid 10:1 htb rate 20000kbit
sudo tc class add dev eth1 parent 10: classid 10:10 htb rate 1000000kbit
sudo tc qdisc add dev eth1 parent 10:10 handle 100: netem loss 0.20%
sudo iptables -A POSTROUTING -t mangle -j CLASSIFY --set-class 10:10 -p tcp --dport 80 -d 10.10.10.10
```

### Multiple Ports and IPs

```
sudo tc qdisc add dev eth0 handle 10: root htb default 1
sudo tc class add dev eth0 parent 10: classid 10:1 htb rate 20000kbit
sudo tc class add dev eth0 parent 10: classid 10:10 htb rate 1000000kbit
sudo tc qdisc add dev eth0 parent 10:10 handle 100: netem loss 0.10%
sudo iptables -A POSTROUTING -t mangle -j CLASSIFY --set-class 10:10 -p tcp --match multiport --dports 80,8080 -d 1.1.1.1
sudo iptables -A POSTROUTING -t mangle -j CLASSIFY --set-class 10:10 -p udp --match multiport --dports 80,8080 -d 1.1.1.1
```

Sources: [throttler/tc_test.go:71-124]()

## Comparison with Other Implementations

The Linux implementation (`tcThrottler`) is more complex than the other platform implementations because:

1. It uses a two-layer approach (tc for shaping, iptables for classification)
2. It creates a hierarchical structure with multiple classes
3. It separately handles IPv4 and IPv6 traffic

For comparison with other platform implementations, see:
- [macOS Implementation (pfctl/dnctl)](#4.2)
- [FreeBSD/Older macOS Implementation (ipfw)](#4.3)

Sources: [throttler/tc.go:39-283]()

---

# Page: macOS Implementation (pfctl/dnctl)

# macOS Implementation (pfctl/dnctl)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [throttler/pfctl.go](throttler/pfctl.go)
- [throttler/pfctl_test.go](throttler/pfctl_test.go)

</details>



## Purpose and Scope

This document details the macOS-specific implementation of the Comcast network condition simulator using pfctl (Packet Filter Control) and dnctl (Dummynet Control). This implementation targets macOS Yosemite and newer versions that use these tools for traffic control. For information about the FreeBSD/older macOS implementation using ipfw, see [FreeBSD/Older macOS Implementation (ipfw)](#4.3).

## Overview

The macOS implementation leverages the Packet Filter (PF) firewall and dummynet traffic shaper to simulate network conditions. These tools allow Comcast to apply bandwidth limitations, latency, and packet loss to network traffic that matches specified criteria.

### Key Components

- **pfctl**: Controls the macOS Packet Filter firewall
- **dnctl**: Configures dummynet traffic shaping pipes
- **pfctlThrottler**: Implementation of the Throttler interface for macOS

Sources: [throttler/pfctl.go:26-28]()

## System Architecture

### Packet Filter and Dummynet Architecture

```mermaid
flowchart TD
    subgraph "macOS Network Stack"
        NIC["Network Interface"]
        PF["Packet Filter (pf)"]
        DN["Dummynet (dnctl)"]
        PIPE["Pipe 1"]
        APP["Application"]
        
        NIC --> PF
        PF -->|"Traffic matching rule"| DN
        DN -->|"Apply conditions"| PIPE
        PIPE --> APP
        PF -->|"Non-matching traffic"| APP
    end
    
    subgraph "Comcast Controls"
        ANCHOR["mop Anchor"]
        RULES["Dummynet Rules"]
        CONFIG["Pipe Configuration"]
        
        ANCHOR --> RULES
        RULES --> CONFIG
    end
    
    ANCHOR -.->|"Installed in"| PF
    CONFIG -.->|"Configures"| PIPE
```

Sources: [throttler/pfctl.go:9-24]()

### pfctlThrottler Implementation

```mermaid
classDiagram
    class Throttler {
        <<interface>>
        +setup(*Config) error
        +teardown(*Config) error
        +exists() bool
        +check() string
    }
    
    class pfctlThrottler {
        -c commander
        +setup(*Config) error
        +teardown(*Config) error
        +exists() bool
        +check() string
        -executeAndParse(cmd string, match string) bool
        -buildConfigCommand(c *Config) []string
        -isFirewallRunning() bool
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
    
    Throttler <|.. pfctlThrottler : implements
    pfctlThrottler o-- Config : uses
```

Sources: [throttler/pfctl.go:26-28]()

## Setup Process

The setup process involves several steps to configure the macOS firewall and dummynet traffic shaper:

```mermaid
sequenceDiagram
    participant C as "Comcast CLI"
    participant pT as "pfctlThrottler"
    participant PF as "pfctl"
    participant DN as "dnctl"
    
    C->>pT: setup(config)
    
    pT->>PF: pfctlEnableFirewall
    Note over PF: Enable PF firewall
    
    pT->>PF: pfctlCreateAnchor
    Note over PF: Create "mop" anchor in pf.conf
    
    pT->>PF: pfctlCreateDummynet
    Note over PF: Create dummynet rule in anchor
    
    pT->>pT: buildConfigCommand(config)
    Note over pT: Build pipe configuration commands
    
    loop For each config command
        pT->>DN: Execute dnctl command
        Note over DN: Configure pipe with network conditions
    end
```

Sources: [throttler/pfctl.go:46-77]()

### Enabling the Firewall

The implementation first ensures the Packet Filter firewall is enabled:

```
sudo pfctl -E
```

Sources: [throttler/pfctl.go:48-51]()

### Creating the Dummynet Anchor

It then creates a dummynet anchor in the packet filter configuration:

```
(cat /etc/pf.conf && echo "dummynet-anchor \"mop\"" && echo "anchor \"mop\"") | sudo pfctl -f -
```

This adds a special section to the firewall rules for dummynet traffic shaping.

Sources: [throttler/pfctl.go:54-57](), [throttler/pfctl.go:11]()

### Creating Traffic Diversion Rules

The implementation then creates rules to divert traffic through the dummynet pipe:

```
echo $'dummynet in on <device> all pipe 1' | sudo pfctl -a mop -f -
```

Sources: [throttler/pfctl.go:60-66](), [throttler/pfctl.go:14-15]()

### Configuring the Dummynet Pipe

Finally, it configures the dummynet pipe with the specified network conditions:

```
sudo dnctl pipe 1 config [options]
```

Options can include:
- `delay <ms>`: Adds latency
- `bw <Kbit/s>`: Limits bandwidth
- `plr <rate>`: Sets packet loss rate
- `mask`: Applied with IP/port/protocol filters

Sources: [throttler/pfctl.go:69-74](), [throttler/pfctl.go:174-211]()

## Configuration Options

### Basic Parameters

| Parameter | Description | Command Format | Example |
|-----------|-------------|----------------|---------|
| Latency | Adds delay to packets | `delay <ms>` | `delay 100ms` |
| Bandwidth | Limits bandwidth | `bw <Kbit/s>` | `bw 1000Kbit/s` |
| Packet Loss | Simulates packet loss | `plr <rate>` | `plr 0.01` (1%) |

Sources: [throttler/pfctl.go:176-188]()

### Traffic Filtering Options

The implementation can target specific traffic based on:

| Filter Type | Description | Applicable Flags |
|-------------|-------------|------------------|
| IP Addresses | Target specific IPv4/IPv6 addresses | `src-ip`, `dst-ip`, `src-ip6`, `dst-ip6` |
| Ports | Target specific TCP/UDP ports | `src-port`, `dst-port` |
| Protocols | Target specific protocols | `proto tcp`, `proto udp`, `proto icmp`, `proto ipv6-icmp` |

Sources: [throttler/pfctl.go:189-210]()

## IPv4 and IPv6 Support

The implementation has special handling for IPv6, particularly for ICMP traffic:

```mermaid
flowchart TD
    START["Build Config Command"]
    IP_CHECK{"IP Version?"}
    IPV4["Use src-ip/dst-ip flags"]
    IPV6["Use src-ip6/dst-ip6 flags"]
    PROTO_CHECK{"Protocol is ICMP?"}
    ICMP_V4["Use 'icmp' protocol"]
    ICMP_V6["Use 'ipv6-icmp' protocol"]
    
    START --> IP_CHECK
    IP_CHECK -->|"IPv4"| IPV4
    IP_CHECK -->|"IPv6"| IPV6
    IPV6 --> PROTO_CHECK
    PROTO_CHECK -->|"Yes"| ICMP_V6
    PROTO_CHECK -->|"No"| ICMP_V4
```

Sources: [throttler/pfctl.go:139-171]()

## Teardown Process

The teardown process restores the system to its original state by:

1. Resetting the firewall rules to the original configuration
2. Optionally disabling the firewall
3. Flushing all dummynet rules

```mermaid
sequenceDiagram
    participant C as "Comcast CLI"
    participant pT as "pfctlThrottler"
    participant PF as "pfctl"
    participant DN as "dnctl"
    
    C->>pT: teardown(config)
    
    pT->>PF: pfctlTeardown
    Note over PF: Reset firewall rules
    
    pT->>PF: pfctlDisableFirewall
    Note over PF: Disable PF firewall
    
    pT->>DN: dnctlTeardown
    Note over DN: Flush all dummynet rules
```

Sources: [throttler/pfctl.go:79-100]()

### Command Execution

```
sudo pfctl -f /etc/pf.conf          # Reset firewall rules
sudo pfctl -d                       # Disable firewall
sudo dnctl -q flush                 # Flush dummynet rules
```

Sources: [throttler/pfctl.go:12-23]()

## Rule Generation Logic

The implementation generates complex rule combinations based on the configuration parameters. For example, when targeting specific IPs, ports, and protocols, it will generate a separate rule for each combination.

### Rule Combination Example

For a configuration with:
- 2 target IPs
- 2 target ports
- 2 protocols

The system will generate 16 individual rules (2 IPs × 2 ports × 2 protocols × 2 directions [src/dst]).

Sources: [throttler/pfctl_test.go:119-148]()

## Command Generation Example

For a configuration with packet loss of 0.1%, targeting IP 10.10.10.10, port 80, and TCP protocol:

```
sudo dnctl pipe 1 config plr 0.0010 mask dst-port 80 src-ip 10.10.10.10 proto tcp
sudo dnctl pipe 1 config plr 0.0010 mask dst-port 80 dst-ip 10.10.10.10 proto tcp
sudo dnctl pipe 1 config plr 0.0010 mask src-port 80 src-ip 10.10.10.10 proto tcp
sudo dnctl pipe 1 config plr 0.0010 mask src-port 80 dst-ip 10.10.10.10 proto tcp
```

Sources: [throttler/pfctl_test.go:72-89]()

---

# Page: FreeBSD/Older macOS Implementation (ipfw)

# FreeBSD/Older macOS Implementation (ipfw)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [throttler/ipfw.go](throttler/ipfw.go)

</details>



This document details how Comcast uses the `ipfw` utility to simulate network conditions on FreeBSD systems and older macOS versions (prior to Yosemite 10.10). For information about the newer macOS implementation, see [macOS Implementation (pfctl/dnctl)](#4.2).

## 1. Overview of ipfw in Comcast

The `ipfw` implementation in Comcast is the simplest of the three platform-specific throttlers. It utilizes FreeBSD's IP Firewall (ipfw) and its pipe functionality to apply network condition simulation parameters such as latency, bandwidth limitations, and packet loss.

This implementation is activated automatically when Comcast is run on:
- FreeBSD systems
- macOS versions before 10.10 Yosemite (which used ipfw rather than pfctl)

### Position in System Architecture

```mermaid
graph TD
    subgraph "Platform Detection Layer"
        throttlerCore["throttler.Run()"]
        throttlerCore -->|"OS = FreeBSD or older macOS"| ipfwThrottler["ipfwThrottler"]
        throttlerCore -->|"OS = Linux"| tcThrottler["tcThrottler"]
        throttlerCore -->|"OS = newer macOS"| pfctlThrottler["pfctlThrottler"]
    end
    
    subgraph "ipfwThrottler Implementation"
        ipfwThrottler -->|"setup(*Config)"| addRule["Add ipfw pipe rule"]
        ipfwThrottler -->|"setup(*Config)"| configPipe["Configure pipe parameters"]
        ipfwThrottler -->|"teardown(*Config)"| removeRule["Remove ipfw rule"]
    end
    
    addRule --> networkStack["FreeBSD/macOS Network Stack"]
    configPipe --> networkStack
    removeRule --> networkStack
```

Sources: [throttler/ipfw.go:15-17]()

## 2. ipfwThrottler Structure and Interface

The `ipfwThrottler` struct implements the `Throttler` interface, providing methods for setting up, checking, and removing network condition simulations.

```mermaid
classDiagram
    class Throttler {
        <<interface>>
        +setup(*Config) error
        +teardown(*Config) error
        +exists() bool
        +check() string
    }
    
    class ipfwThrottler {
        -commander c
        +setup(*Config) error
        +teardown(*Config) error
        +exists() bool
        +check() string
        -buildConfigCommand(*Config) string
    }
    
    Throttler <|.. ipfwThrottler
    
    class Config {
        +string Device
        +int Latency
        +int TargetBandwidth
        +float64 PacketLoss
        +bool DryRun
        +other fields...
    }
    
    ipfwThrottler ..> Config
```

Sources: [throttler/ipfw.go:15-17](), [throttler/ipfw.go:19-46]()

## 3. Command Constants and Structure

The implementation uses five key commands defined as constants:

| Constant | Command | Purpose |
|----------|---------|---------|
| `ipfwAddPipe` | `sudo ipfw add 1 pipe 1 ip from any to any via [DEVICE]` | Creates rule to route traffic through pipe 1 |
| `ipfwConfig` | `sudo ipfw pipe 1 config` | Base command for configuring pipe parameters |
| `ipfwTeardown` | `sudo ipfw delete 1` | Removes the rule |
| `ipfwExists` | `sudo ipfw list \| grep "pipe 1"` | Checks if pipe rule exists |
| `ipfwCheck` | `sudo ipfw list` | Lists all ipfw rules |

Sources: [throttler/ipfw.go:7-13]()

## 4. Command Execution Flow

The basic execution flow when using the ipfw implementation follows this sequence:

```mermaid
sequenceDiagram
    participant User as "User"
    participant CLI as "Comcast CLI"
    participant Core as "throttler.Run()"
    participant IPFW as "ipfwThrottler"
    participant System as "OS"
    
    User->>CLI: Execute with parameters
    CLI->>Core: Pass configuration
    Core->>IPFW: Create ipfwThrottler
    
    alt Network conditions setup
        Core->>IPFW: setup(config)
        IPFW->>IPFW: buildConfigCommand(config)
        IPFW->>System: "sudo ipfw add 1 pipe 1 ip from any to any via DEVICE"
        System-->>IPFW: Result
        IPFW->>System: "sudo ipfw pipe 1 config [parameters]"
        System-->>IPFW: Result
    else Network conditions removal
        Core->>IPFW: teardown(config)
        IPFW->>System: "sudo ipfw delete 1"
        System-->>IPFW: Result
    end
    
    IPFW-->>Core: Return status
    Core-->>CLI: Return status
    CLI-->>User: Display result
```

Sources: [throttler/ipfw.go:19-34]()

## 5. Key Implementation Methods

### 5.1 setup Method

The `setup` method executes two primary operations:
1. Creates a pipe rule that routes all traffic through pipe 1
2. Configures the pipe with the specified network parameters

```go
// First adds the pipe rule
cmd := ipfwAddPipe + c.Device
err := i.c.execute(cmd)

// Then configures the pipe with parameters
configCmd := i.buildConfigCommand(c)
err = i.c.execute(configCmd)
```

Sources: [throttler/ipfw.go:19-29]()

### 5.2 teardown Method

The `teardown` method simply removes the ipfw rule:

```go
// Executes sudo ipfw delete 1
err := i.c.execute(ipfwTeardown)
return err
```

Sources: [throttler/ipfw.go:31-34]()

### 5.3 exists Method

The `exists` method checks if the pipe rule is already active:

```go
// Skip check in dry run mode
if dry {
    return false
}
// Check for active pipe 1
err := i.c.execute(ipfwExists)
return err == nil
```

Sources: [throttler/ipfw.go:36-42]()

### 5.4 buildConfigCommand Method

The `buildConfigCommand` method constructs the pipe configuration command by appending parameters based on the config:

```mermaid
graph TD
    start["ipfwConfig: sudo ipfw pipe 1 config"]
    
    latency["c.Latency > 0?"]
    bandwidth["c.TargetBandwidth > 0?"]
    packetLoss["c.PacketLoss > 0?"]
    
    addLatency["Add: delay Xms"]
    addBandwidth["Add: bw XKbit/s"]
    addPacketLoss["Add: plr X.XXXX"]
    
    finalCmd["Final command string"]
    
    start --> latency
    latency -->|"Yes"| addLatency
    latency -->|"No"| bandwidth
    addLatency --> bandwidth
    
    bandwidth -->|"Yes"| addBandwidth
    bandwidth -->|"No"| packetLoss
    addBandwidth --> packetLoss
    
    packetLoss -->|"Yes"| addPacketLoss
    packetLoss -->|"No"| finalCmd
    addPacketLoss --> finalCmd
```

Sources: [throttler/ipfw.go:48-64]()

## 6. Network Parameter Configuration

The implementation supports three primary network parameters:

1. **Latency**: Adds artificial delay in milliseconds
   ```go
   // Adding latency parameter
   cmd = cmd + " delay " + strconv.Itoa(c.Latency) + "ms"
   ```

2. **Bandwidth**: Limits bandwidth in Kbit/s
   ```go
   // Adding bandwidth limitation
   cmd = cmd + " bw " + strconv.Itoa(c.TargetBandwidth) + "Kbit/s"
   ```

3. **Packet Loss**: Sets packet loss ratio (0.0 to 1.0)
   ```go
   // Adding packet loss ratio - note conversion from percentage to ratio
   cmd = cmd + " plr " + strconv.FormatFloat(c.PacketLoss/100, 'f', 4, 64)
   ```

Sources: [throttler/ipfw.go:48-64]()

## 7. Limitations and Considerations

The ipfw implementation has several limitations compared to other platform implementations:

1. **No Selective Traffic Filtering**:
   - Unlike the Linux implementation, there's no support for targeting specific IPs, ports, or protocols
   - All traffic passing through the specified network device is affected

2. **Fixed Rule and Pipe Numbers**:
   - Uses fixed rule number (1) and pipe number (1)
   - Only one instance of Comcast can run at a time
   - May conflict with existing ipfw rules

3. **Administrative Privileges**:
   - Requires sudo access to execute ipfw commands

4. **Platform Compatibility**:
   - Works on FreeBSD systems
   - Works on macOS versions before 10.10 Yosemite

## 8. Example Usage

When Comcast runs on a FreeBSD or older macOS system with network simulation parameters, the following commands are executed:

```
# Example for simulating a slow connection with 100ms latency, 1Mbps bandwidth and 1% packet loss
sudo ipfw add 1 pipe 1 ip from any to any via eth0
sudo ipfw pipe 1 config delay 100ms bw 1000Kbit/s plr 0.0100

# To remove the simulation
sudo ipfw delete 1
```

Sources: [throttler/ipfw.go:7-13](), [throttler/ipfw.go:48-64]()

## 9. Integration with the Throttler Core

In the overall Comcast architecture, the ipfw implementation is selected automatically by the platform detection mechanism in the throttler core. When a FreeBSD system or older macOS version is detected, the `ipfwThrottler` is instantiated and used to implement network condition simulation.

```mermaid
flowchart TD
    start["User runs Comcast"] --> parseArgs["Parse CLI arguments"]
    parseArgs --> createConfig["Create Config object"]
    createConfig --> throttlerRun["throttler.Run(config)"]
    throttlerRun --> platformDetect{"Platform detection"}
    
    platformDetect -->|"FreeBSD/older macOS"| ipfwCheck{"ipfw exists?"}
    ipfwCheck -->|"Yes"| createIPFW["Create ipfwThrottler"]
    createIPFW --> stopMode{"config.Stop?"}
    
    stopMode -->|"Yes"| teardown["ipfwThrottler.teardown()"]
    stopMode -->|"No"| setup["ipfwThrottler.setup()"]
    
    teardown --> finish["Return result"]
    setup --> finish
```

Sources: [throttler/ipfw.go:15-17](), [throttler/ipfw.go:36-42]()

The ipfw implementation provides a simple but effective way to simulate network conditions on FreeBSD systems and older macOS versions, focusing on the three key parameters of latency, bandwidth limitation, and packet loss.

---

# Page: Network Condition Profiles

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

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [Makefile](Makefile)
- [go.mod](go.mod)
- [throttler/pfctl.go](throttler/pfctl.go)
- [throttler/pfctl_test.go](throttler/pfctl_test.go)
- [throttler/tc_test.go](throttler/tc_test.go)

</details>



## Purpose and Scope

This document provides essential information for developers who want to contribute to or modify the Comcast network condition simulator. It covers development environment setup, code architecture, testing methodology, and contribution guidelines. For information about using Comcast, please refer to [Getting Started](#2). For system architecture overview, see [System Architecture](#3).

## Development Environment Setup

### Prerequisites

To develop for Comcast, you'll need:

- Go 1.15 or later
- Access to one of the supported platforms (Linux, macOS, or FreeBSD)
- The appropriate system utilities depending on your platform:
  - Linux: `tc` and `iptables`
  - macOS: `pfctl` and `dnctl` (newer versions) or `ipfw` (older versions)
  - FreeBSD: `ipfw`

### Setting Up Your Environment

1. Clone the repository:
   ```bash
   git clone https://github.com/tylertreat/comcast.git
   cd comcast
   ```

2. Build the binary:
   ```bash
   make
   ```

The built binary will be located in the `bin/` directory.

Sources: [Makefile:10-12]()

## Codebase Structure

### Project Organization

```mermaid
graph TD
    subgraph "Project Structure"
        Root["comcast/"]
        Throttler["throttler/"]
        Main["comcast.go"]
        Build["Makefile"]
        
        Root --> Throttler
        Root --> Main
        Root --> Build
    end
    
    subgraph "Throttler Package"
        ThrottlerGo["throttler.go"]
        TC["tc.go"]
        PFCTL["pfctl.go"]
        IPFW["ipfw.go"]
        Tests["*_test.go"]
        
        Throttler --> ThrottlerGo
        Throttler --> TC
        Throttler --> PFCTL
        Throttler --> IPFW
        Throttler --> Tests
    end
```

The codebase is organized into a simple structure:
- `comcast.go`: Main CLI entrypoint
- `throttler/`: Package containing the core throttling functionality and platform implementations
- `Makefile`: Build and development commands

Sources: [go.mod:1-6](), [Makefile:1-14]()

### Core Interfaces and Types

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
    
    class Commander {
        <<interface>>
        +execute(string) error
        +executeGetLines(string) ([]string, error)
        +commandExists(string) bool
    }
    
    class Throttler {
        <<interface>>
        +setup(*Config) error
        +teardown(*Config) error
        +exists() bool
        +check() string
    }
    
    Commander <|.. ShellCommander
    Commander <|.. DryRunCommander
    Commander <|.. cmdRecorder
    
    Throttler <|.. tcThrottler
    Throttler <|.. pfctlThrottler
    Throttler <|.. ipfwThrottler
    
    tcThrottler o-- Commander
    pfctlThrottler o-- Commander
    ipfwThrottler o-- Commander
```

The code is structured around a few key interfaces:

1. **Commander**: Executes shell commands and reports results
2. **Throttler**: Platform-specific implementations that apply network conditions
3. **Config**: Configuration struct that holds all the throttling parameters

Sources: [throttler/tc_test.go:7-37](), [throttler/pfctl.go:26-113]()

## Development Workflow

### Development Cycle

```mermaid
flowchart LR
    Code["Modify Code"] --> Build["make"]
    Build --> Test["make test"]
    Test --> Verify["Verify Changes"]
    Verify --> Code
    
    Verify --> FmtCheck["make fmt-check"]
    FmtCheck --> Vet["make vet"]
    Vet --> PR["Create Pull Request"]
```

Comcast uses a standard Go development workflow:

1. Make code changes
2. Build using `make`
3. Run tests with `make test`
4. Verify changes work as expected
5. Run `make fmt-check` to ensure code formatting
6. Run `make vet` to check for common issues
7. Create a pull request

Sources: [Makefile:10-42]()

## Testing Methodology

### Test Structure

The project uses Go's built-in testing framework. Tests are located in `*_test.go` files within the throttler package.

```mermaid
graph TD
    subgraph "Test Components"
        TestFile["*_test.go"]
        TestFunctions["Test Functions"]
        CmdRecorder["cmdRecorder"]
        MockData["Test Configuration"]
        
        TestFile --> TestFunctions
        TestFunctions --> CmdRecorder
        TestFunctions --> MockData
    end
    
    subgraph "cmdRecorder"
        Execute["execute()"]
        ExecuteGetLines["executeGetLines()"]
        CommandExists["commandExists()"]
        VerifyCommands["verifyCommands()"]
        
        CmdRecorder --> Execute
        CmdRecorder --> ExecuteGetLines
        CmdRecorder --> CommandExists
        CmdRecorder --> VerifyCommands
    end
```

### Command Recording Approach

The tests use a `cmdRecorder` implementation of the `Commander` interface to:

1. Record commands that would have been executed
2. Provide mock responses for commands
3. Verify the correct sequence of commands is executed

This approach allows testing without actually executing system commands.

Example test:

```go
func TestTcPacketLossSetup(t *testing.T) {
    r := newCmdRecorder()
    th := &tcThrottler{r}
    cfg := defaultTestConfig
    cfg.Device = "eth1"
    cfg.PacketLoss = 0.2
    th.setup(&cfg)
    r.verifyCommands(t, []string{
        "sudo tc qdisc add dev eth1 handle 10: root htb default 1",
        "sudo tc class add dev eth1 parent 10: classid 10:1 htb rate 20000kbit",
        "sudo tc class add dev eth1 parent 10: classid 10:10 htb rate 1000000kbit",
        "sudo tc qdisc add dev eth1 parent 10:10 handle 100: netem loss 0.20%",
        "sudo iptables -A POSTROUTING -t mangle -j CLASSIFY --set-class 10:10 -p tcp --dport 80 -d 10.10.10.10",
    })
}
```

Sources: [throttler/tc_test.go:7-69](), [throttler/tc_test.go:71-85]()

### Running Tests

To run tests for the entire project:

```bash
make test
```

Sources: [Makefile:33-34]()

## Extending the Codebase

### Adding a New Throttler Implementation

To add support for a new platform, you need to:

1. Create a new file in the throttler package (e.g., `newplatform.go`)
2. Implement the `Throttler` interface
3. Add platform detection in the main throttler.go file

```mermaid
flowchart TD
    Start["Create new implementation file"] --> Interface["Implement Throttler interface"]
    Interface --> Methods["Implement required methods:
    - setup()
    - teardown()
    - exists()
    - check()"]
    Methods --> Detection["Add platform detection logic"]
```

The implementation must include:

- `setup(*Config)`: Applies network conditions
- `teardown(*Config)`: Removes network conditions
- `exists()`: Checks if the implementation's throttling is active
- `check()`: Returns a command to check if the required tools are available

Sources: [throttler/pfctl.go:26-113]()

### Modifying the Configuration Structure

The `Config` struct in the throttler package is central to the application. If you need to add new parameters:

1. Add the field to the `Config` struct
2. Update the command line parsing in `comcast.go`
3. Modify each throttler implementation to handle the new parameter
4. Update tests to include the new parameter

### Creating Tests for Your Implementation

Follow the pattern shown in the existing test files:

1. Create a new test file named `yourplatform_test.go`
2. Use the `cmdRecorder` to test command execution
3. Write tests for each important function and edge case
4. Ensure tests cover both setup and teardown

Example test structure:

```go
func TestYourImplementationSetup(t *testing.T) {
    r := newCmdRecorder()
    th := &yourThrottler{r}
    cfg := defaultTestConfig
    // Modify config as needed
    th.setup(&cfg)
    r.verifyCommands(t, []string{
        // Expected commands
    })
}

func TestYourImplementationTeardown(t *testing.T) {
    r := newCmdRecorder()
    th := &yourThrottler{r}
    // Setup mock responses if needed
    th.teardown(&defaultTestConfig)
    r.verifyCommands(t, []string{
        // Expected commands
    })
}
```

Sources: [throttler/tc_test.go:71-207](), [throttler/pfctl_test.go:7-180]()

## Contributing Guidelines

### Code Style

- Follow standard Go code style
- Use `make fmt` to format your code
- Use `make vet` to check for common issues

Sources: [Makefile:19-38]()

### Pull Request Process

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests with `make test`
5. Run `make fmt` and `make vet`
6. Submit a pull request with a clear description of the changes

### Licensing

Comcast is licensed under the Apache License 2.0. All contributions must be compatible with this license.

Sources: [LICENSE:1-203]()

## Building for Distribution

### Building the Binary

```bash
make
```

This creates the binary in the `bin/` directory.

### Cleaning the Build

```bash
make clean
```

This removes the binary and the `bin/` directory.

Sources: [Makefile:10-12](), [Makefile:40-41]()