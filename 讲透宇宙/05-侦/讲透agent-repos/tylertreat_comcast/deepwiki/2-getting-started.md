<!-- source: DeepWiki mcp.deepwiki.com · repo tylertreat/comcast · page 2 Getting Started · fetched 2026-11-19 -->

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

