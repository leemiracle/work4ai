<!-- source: DeepWiki mcp.deepwiki.com · repo tylertreat/comcast · page 4 Platform-Specific Implementations · fetched 2026-11-19 -->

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

