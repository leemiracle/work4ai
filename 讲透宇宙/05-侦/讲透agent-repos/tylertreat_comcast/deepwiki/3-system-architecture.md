<!-- source: DeepWiki mcp.deepwiki.com · repo tylertreat/comcast · page 3 System Architecture · fetched 2026-11-19 -->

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

