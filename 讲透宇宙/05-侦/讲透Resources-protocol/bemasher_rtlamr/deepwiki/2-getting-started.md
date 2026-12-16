<!-- source: DeepWiki mcp.deepwiki.com · repo bemasher/rtlamr · page 2 Getting Started · fetched 2026-11-16 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/run_rtlamr.gif](assets/run_rtlamr.gif)
- [go.mod](go.mod)
- [go.sum](go.sum)

</details>



This page provides installation instructions, basic usage examples, and initial configuration for new users of rtlamr. It covers the essential steps to receive and decode smart meter messages using RTL-SDR hardware.

For detailed architecture information, see [Architecture](#3). For comprehensive configuration options, see [Configuration System](#3.2). For protocol-specific details, see [Protocol Parsers](#4).

## Requirements and Dependencies

rtlamr requires two main components to function: a Go build environment and RTL-SDR software/hardware.

### Software Requirements

| Component | Version | Purpose |
|-----------|---------|---------|
| Go | ≥1.21 | Build environment and runtime |
| rtl-sdr | Latest | RTL-SDR dongle drivers and `rtl_tcp` server |

The project depends on several external libraries for networking, logging, and error handling, including `github.com/bemasher/rtltcp` for SDR communication and `github.com/sirupsen/logrus` for structured logging.

Sources: [README.md:11-17](), [go.mod:3-10]()

### Hardware Requirements

- RTL-SDR compatible USB dongle (e.g., RTL2832U-based devices like the NooElec NESDR Nano R820T).
- Antenna suitable for 900MHz ISM band reception.
- USB port for dongle connection.

**RTL-SDR Installation:**
- **Windows**: Download pre-built binaries from Osmocom FTP.
- **Linux**: Build from source using Osmocom instructions.

Sources: [README.md:14-16](), [README.md:79-82]()

## Installation

### Method 1: Go Install (Recommended for Go ≥1.16)

```bash
go install github.com/bemasher/rtlamr@latest
```

### Method 2: Go Get (For older Go versions)

```bash
go get github.com/bemasher/rtlamr
```

Both methods install the `rtlamr` binary to `$HOME/go/bin/` (or `$GOPATH/bin/` if `GOPATH` is set). Ensure this directory is in your system `PATH` to run rtlamr from any location.

Sources: [README.md:18-31]()

## Basic Usage Workflow

The rtlamr system follows a two-process architecture where `rtl_tcp` provides RF samples and `rtlamr` processes them.

### System Overview

```mermaid
flowchart LR
    SDR["RTL-SDR Dongle"] --> TCP["rtl_tcp Server<br/>Port 1234"]
    TCP --> RTLAMR["rtlamr Process"]
    RTLAMR --> OUTPUT["Decoded Messages<br/>stdout"]
    
    subgraph "External"
        METERS["Smart Meters<br/>900MHz ISM Band"]
    end
    
    METERS -->|"RF Signals"| SDR
```

### Minimal Startup Sequence

**Terminal A (RTL-TCP Server):**
```bash
rtl_tcp
```

**Terminal B (RTLAMR Receiver):**
```bash
rtlamr
```

This starts rtlamr with default settings: `scm` message type, `plain` text output format, and connection to `localhost:1234`.

Sources: [README.md:37-45]()

## Essential Configuration

### Core Command-Line Flags

The `flags.go` file defines rtlamr's primary configuration options using the `Config` struct.

| Flag | Default | Purpose |
|------|---------|---------|
| `-msgtype` | `scm` | Message types to decode (comma-separated) |
| `-format` | `plain` | Output format (json, csv, xml, plain) |
| `-filterid` | none | Filter by specific meter IDs |
| `-duration` | `0` (infinite) | Runtime limit |
| `-single` | `false` | Exit after receiving one message |
| `-server` | `127.0.0.1:1234` | Address of the `rtl_tcp` server |

Sources: [README.md:52-53](), [README.md:54-64]()

### Message Type Configuration

The `-msgtype` flag populates a `StringMap` which is used to look up registered parsers.

```mermaid
graph TD
    MSGTYPE["-msgtype Flag"] --> PARSER_REG["StringMap.Set()"]
    PARSER_REG --> AVAILABLE["Available Parsers"]
    
    subgraph AVAILABLE["Available Message Types"]
        SCM["scm<br/>Standard Consumption"]
        SCMP["scm+<br/>Enhanced SCM"]
        IDM["idm<br/>Interval Data"]
        NETIDM["netidm<br/>Net Interval Data"]
        R900["r900<br/>Neptune R900"]
        R900BCD["r900bcd<br/>Neptune BCD"]
    end
    
    PARSER_REG --> SCM
    PARSER_REG --> SCMP
    PARSER_REG --> IDM
    PARSER_REG --> NETIDM
    PARSER_REG --> R900
    PARSER_REG --> R900BCD
```

Sources: [README.md:54-64]()

### Output Format Configuration

The configuration determines which `Encoder` implementation is used to format decoded messages before they are sent to `os.Stdout`.

```mermaid
graph LR
    FORMAT["-format Flag"] --> SWITCH["Format Logic"]
    SWITCH --> PLAIN["Plain Text"]
    SWITCH --> CSV["CSV Encoder"]
    SWITCH --> JSON["JSON Encoder"] 
    SWITCH --> XML["XML Encoder"]
    
    PLAIN --> STDOUT["os.Stdout"]
    CSV --> STDOUT
    JSON --> STDOUT
    XML --> STDOUT
```

**Examples:**
```bash
# JSON output
rtlamr -format=json

# Multiple message types
rtlamr -msgtype=scm,idm,r900

# Filter specific meters
rtlamr -filterid=12345678,87654321
```

Sources: [README.md:35-37](), [README.md:54-64]()

## First Run Example

### Step-by-Step First Execution

1. **Start RTL-TCP Server:**
```bash
rtl_tcp -a 127.0.0.1 -p 1234
```

2. **Run RTLAMR in Separate Terminal:**
```bash
rtlamr -msgtype=scm -format=plain
```

3. **Expected Output Pattern:**
```
Time: 2024-01-15T10:30:45.123, Offset: 42342, Length: 96, Type: SCM, MessageId: 12345678, Consumption: 1234567, CRC: OK
```

### Startup Process Flow

```mermaid
sequenceDiagram
    participant User
    participant rtl_tcp
    participant rtlamr
    participant Receiver
    participant Decoder
    
    User->>rtl_tcp: Start server
    rtl_tcp->>rtl_tcp: Initialize SDR dongle
    User->>rtlamr: Start with flags
    rtlamr->>rtlamr: Parse flags & EnvOverride()
    rtlamr->>Receiver: NewReceiver()
    Receiver->>rtl_tcp: Connect to TCP stream
    rtl_tcp->>Receiver: RF sample blocks
    Receiver->>Decoder: Signal processing & parsing
    Decoder->>rtlamr: Decoded Message Objects
    rtlamr->>User: Formatted Output (os.Stdout)
```

### Environment Variable Override

rtlamr supports configuration via environment variables using the pattern `RTLAMR_<FLAGNAME>` in uppercase.

```bash
# Environment variable configuration
export RTLAMR_MSGTYPE="scm,idm"
export RTLAMR_FORMAT="json"
rtlamr
```

Sources: [README.md:35-37]()

## Remote RTL-TCP Configuration

For `rtl_tcp` servers running on a different machine (e.g., a Raspberry Pi near the meters) than the `rtlamr` processing client:

**RTL-TCP Server (Remote Host):**
```bash
rtl_tcp -a 0.0.0.0 -p 1234
```

**RTLAMR Client (Local Host):**
```bash
rtlamr -server=<remote-ip>:1234
```

This configuration enables distributed deployments where RF reception occurs on one system and processing on another.

Sources: [README.md:52-53]()

## Next Steps

After successful installation and first run:

1. **Identify Your Meters**: Look for an FCC ID label on your meter to identify the commodity type and endpoint ID.
2. **Optimize Reception**: Check sensitivity; standard setups can receive messages from hundreds of meters within range.
3. **Configure Filtering**: Use `-filterid` to focus on your specific household meters.
4. **Data Collection**: Consider using [rtlamr-collect](https://github.com/bemasher/rtlamr-collect) for long-term data aggregation.

Sources: [README.md:9-10](), [README.md:73-82]()

---

