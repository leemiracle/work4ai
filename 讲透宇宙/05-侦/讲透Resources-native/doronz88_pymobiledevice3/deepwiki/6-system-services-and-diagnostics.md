<!-- source: DeepWiki mcp.deepwiki.com · repo doronz88/pymobiledevice3 · page 6 System Services and Diagnostics · fetched 2026-11-16 -->

# System Services and Diagnostics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pymobiledevice3/cli/pcap.py](pymobiledevice3/cli/pcap.py)
- [pymobiledevice3/cli/profile.py](pymobiledevice3/cli/profile.py)
- [pymobiledevice3/cli/springboard.py](pymobiledevice3/cli/springboard.py)
- [pymobiledevice3/cli/syslog.py](pymobiledevice3/cli/syslog.py)
- [pymobiledevice3/services/diagnostics.py](pymobiledevice3/services/diagnostics.py)
- [pymobiledevice3/services/mobile_config.py](pymobiledevice3/services/mobile_config.py)
- [pymobiledevice3/services/os_trace.py](pymobiledevice3/services/os_trace.py)
- [pymobiledevice3/services/pcapd.py](pymobiledevice3/services/pcapd.py)
- [pymobiledevice3/services/screenshot.py](pymobiledevice3/services/screenshot.py)
- [pymobiledevice3/services/springboard.py](pymobiledevice3/services/springboard.py)
- [tests/cli/test_syslog.py](tests/cli/test_syslog.py)

</details>



This page provides a high-level overview of diagnostic and monitoring services for system logs, processes, and network traffic within `pymobiledevice3`. These services enable real-time system introspection and debugging of iOS devices by wrapping Apple's internal diagnostic daemons.

For developer instrumentation services (such as DVT and process control via instruments), see [Developer Tools and Instrumentation](#4). For file system access and crash report retrieval, see [File System, Apps and Data Access](#7).

---

## Architecture Overview

System services follow a consistent structural pattern: a Python class inheriting from `LockdownService` wraps a named Apple daemon on the device, and a corresponding CLI module exposes the functionality via Typer commands.

**Service Architecture**

```mermaid
graph TD
    subgraph "CLI Layer (Natural Language Space)"
        CLI_Syslog["cli/syslog.py"]
        CLI_Proc["cli/processes.py"]
        CLI_Pcap["cli/pcap.py"]
        CLI_Profile["cli/profile.py"]
        CLI_SB["cli/springboard.py"]
    end

    subgraph "Service Layer (Code Entity Space)"
        OsTrace["OsTraceService\n(com.apple.os_trace_relay)"]
        Pcapd["PcapdService\n(com.apple.pcapd)"]
        MobileConfig["MobileConfigService\n(com.apple.mobile.MCInstall)"]
        Diagnostics["DiagnosticsService\n(com.apple.mobile.diagnostics_relay)"]
        SBService["SpringBoardServicesService\n(com.apple.springboardservices)"]
    end

    subgraph "Core Protocol Space"
        LP["LockdownServiceProvider"]
        LS["LockdownService"]
    end

    CLI_Syslog --> OsTrace
    CLI_Pcap --> Pcapd
    CLI_Profile --> MobileConfig
    CLI_Proc --> Diagnostics
    CLI_SB --> SBService

    OsTrace --"inherits"--> LS
    Pcapd --"inherits"--> LS
    MobileConfig --"inherits"--> LS
    Diagnostics --"inherits"--> LS
    SBService --"inherits"--> LS

    LS --"uses"--> LP
```

Sources: [pymobiledevice3/services/os_trace.py:14-16](), [pymobiledevice3/services/mobile_config.py:15-18](), [pymobiledevice3/services/diagnostics.py:4-7](), [pymobiledevice3/services/springboard.py:4-8](), [pymobiledevice3/cli/syslog.py:35-39](), [pymobiledevice3/cli/pcap.py:10-17](), [pymobiledevice3/cli/profile.py:18-22](), [pymobiledevice3/cli/springboard.py:16-20]()

---

## Service Summary

| Service Class | Daemon Name | RSD Name (iOS 17+) | Primary Purpose |
|---|---|---|---|
| `OsTraceService` | `com.apple.os_trace_relay` | `com.apple.os_trace_relay.shim.remote` | Syslog streaming, process listing, log archive collection [pymobiledevice3/services/os_trace.py:14-16]() |
| `PcapdService` | `com.apple.pcapd` | `com.apple.pcapd.shim.remote` | Network packet capture (RVI) [pymobiledevice3/cli/pcap.py:73-74]() |
| `MobileConfigService` | `com.apple.mobile.MCInstall` | `com.apple.mobile.MCInstall.shim.remote` | Profile management, supervision, and device erasure [pymobiledevice3/services/mobile_config.py:44-51]() |
| `DiagnosticsService` | `com.apple.mobile.diagnostics_relay` | N/A | Hardware info, MobileGestalt, and power management [pymobiledevice3/services/diagnostics.py:4-7]() |
| `SpringBoardServicesService`| `com.apple.springboardservices` | `com.apple.springboardservices.shim.remote` | UI state, wallpaper, and icon management [pymobiledevice3/services/springboard.py:27-34]() |
| `ScreenshotService` | `com.apple.mobile.screenshotr` | N/A | Device screen capture via DeviceLink [pymobiledevice3/services/screenshot.py:8-19]() |

Both `OsTraceService` and `PcapdService` support iOS 17+ remote connections by selecting between a standard lockdown service name and an RSD shim service name [pymobiledevice3/services/os_trace.py:14-16]().

Sources: [pymobiledevice3/services/os_trace.py:14-16](), [pymobiledevice3/services/mobile_config.py:44-51](), [pymobiledevice3/services/diagnostics.py:4-7](), [pymobiledevice3/services/springboard.py:27-34](), [pymobiledevice3/services/screenshot.py:8-19](), [pymobiledevice3/cli/pcap.py:73-74]()

---

## 6.1. Syslog and OS Trace Services

`OsTraceService` provides system log streaming and process enumeration by connecting to `com.apple.os_trace_relay` [pymobiledevice3/services/os_trace.py:14-16](). The service yields structured `SyslogEntry` objects [pymobiledevice3/services/os_trace.py:98-125]() parsed from binary data using `parse_syslog_entry` [pymobiledevice3/services/os_trace.py:128-213]().

The CLI implementation in `pymobiledevice3/cli/syslog.py` [pymobiledevice3/cli/syslog.py:35-39]() supports filtering by process name, log level, subsystem/category glob patterns, and regex matching. It also provides a legacy syslog service for older firmware versions [pymobiledevice3/cli/syslog.py:71-78]().

For details, see [Syslog and OS Trace Services](#6.1).

Sources: [pymobiledevice3/services/os_trace.py:98-213](), [pymobiledevice3/cli/syslog.py:35-78]()

---

## 6.2. Log Collection and Archives

Beyond live streaming, `OsTraceService` allows for historical log retrieval and archive collection [pymobiledevice3/services/os_trace.py:1-205](). It can request the device to package diagnostics data into an archive stream which is then saved as a `.logarchive` bundle compatible with Console.app.

For details, see [Log Collection and Archives](#6.2).

Sources: [pymobiledevice3/services/os_trace.py:1-205]()

---

## 6.3. Network Packet Capture (PCAP)

`PcapdService` handles network packet sniffing via the Remote Virtual Interface (RVI) daemon (`com.apple.pcapd`) [pymobiledevice3/cli/pcap.py:73-74](). Captured packets are wrapped with metadata such as PIDs, process names, and network interfaces, and can be exported directly to PCAPNG format [pymobiledevice3/cli/pcap.py:46-87]().

For details, see [Network Packet Capture (PCAP)](#6.3).

Sources: [pymobiledevice3/cli/pcap.py:46-87]()

---

## 6.4. Process Monitoring and Device Diagnostics

Process listing commands leverage `OsTraceService` [pymobiledevice3/services/os_trace.py:14-16](). Hardware and device information, such as MobileGestalt keys and power assertions, are queried via `DiagnosticsService` [pymobiledevice3/services/diagnostics.py:4-7](). UI state, icon layouts, and orientations are managed through `SpringBoardServicesService` [pymobiledevice3/services/springboard.py:19-35]() and its corresponding CLI commands [pymobiledevice3/cli/springboard.py:16-20]().

For details, see [Process Monitoring and Device Diagnostics](#6.4).

Sources: [pymobiledevice3/services/os_trace.py:14-16](), [pymobiledevice3/services/diagnostics.py:4-7](), [pymobiledevice3/services/springboard.py:19-35](), [pymobiledevice3/cli/springboard.py:16-20]()

---

