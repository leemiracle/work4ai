<!-- source: DeepWiki mcp.deepwiki.com · repo doronz88/pymobiledevice3 · page 4 Developer Tools and Instrumentation · fetched 2026-11-16 -->

# Developer Tools and Instrumentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pymobiledevice3/cli/developer/__init__.py](pymobiledevice3/cli/developer/__init__.py)
- [pymobiledevice3/dtx/README.md](pymobiledevice3/dtx/README.md)
- [pymobiledevice3/dtx/__init__.py](pymobiledevice3/dtx/__init__.py)
- [pymobiledevice3/dtx/channel.py](pymobiledevice3/dtx/channel.py)
- [pymobiledevice3/dtx/connection.py](pymobiledevice3/dtx/connection.py)
- [pymobiledevice3/dtx/context.py](pymobiledevice3/dtx/context.py)
- [pymobiledevice3/dtx/service.py](pymobiledevice3/dtx/service.py)
- [pymobiledevice3/dtx_service.py](pymobiledevice3/dtx_service.py)
- [pymobiledevice3/dtx_service_provider.py](pymobiledevice3/dtx_service_provider.py)
- [pymobiledevice3/services/dvt/instruments/__init__.py](pymobiledevice3/services/dvt/instruments/__init__.py)

</details>



This document covers the DVT (Developer Tools) protocol and Instruments-based developer services available through PyMobileDevice3. These tools provide access to profiling, process control, system monitoring, application management, screen streaming, and debugging facilities required during iOS development and analysis.

For XCUITest execution and UI automation, see [Testing and UI Automation](#5). For system logging and network packet capture, see [System Services and Diagnostics](#6).

## Overview

The DVT architecture provides programmatic access to Apple's Instruments framework and developer services. Communication is conducted primarily over the DTX protocol stack, targeting either the lockdown secure proxy or remote service discovery (RSD) endpoints on iOS 17+.

**Key Developer Service Categories:**

| Category | Primary Classes / Services | Purpose |
|----------|--------------------------|---------|
| Transport & Provider | `DvtProvider`, `DtxServiceProvider`, `DTXConnection` | Establishes multiplexed DTX channels and manages connection lifecycles [pymobiledevice3/dtx_service_provider.py:44-68](), [pymobiledevice3/dtx/connection.py:43-60]() |
| Profiling & Tracing | `CoreProfileSessionTap`, `KdBufStream` | Kernel debug tracing, stackshots, and CPU profiling [pymobiledevice3/dtx/__init__.py:53-54]() |
| System Monitoring | `Sysmontap`, `NetworkMonitor`, `EnergyMonitor` | Real-time process resource metrics, network sockets, energy cost [pymobiledevice3/cli/developer/__init__.py:110-118]() |
| Process & Apps | `ProcessControl`, `ApplicationListing`, `DeviceInfo` | Lifecycle control (launch, kill, signal), application metadata [pymobiledevice3/cli/developer/__init__.py:110-112]() |
| Diagnostics & UI | `ActivityTraceTap`, `Graphics`, `Screenshot`, `ConditionInducer` | oslog streaming, GPU stats, screenshots, network/thermal conditions [pymobiledevice3/cli/developer/__init__.py:113-118]() |

Sources: [pymobiledevice3/dtx_service_provider.py:44-68](), [pymobiledevice3/dtx/connection.py:43-60](), [pymobiledevice3/dtx/__init__.py:53-54](), [pymobiledevice3/cli/developer/__init__.py:110-118]()

---

## 4.1 DVT Provider and Service Architecture

The `DvtProvider` class establishes and manages the DTX connection to the remote instruments server. The underlying `DTXConnection` handles message framing, channel multiplexing, and capability exchanges [pymobiledevice3/dtx/connection.py:43-60](). `DtxServiceProvider` acts as the base class managing the connection lifecycle [pymobiledevice3/dtx_service_provider.py:44-68](), while `DTXService` wires decorators to channel callbacks [pymobiledevice3/dtx/service.py:15-18]().

Title: DTX Protocol Entity Mapping
```mermaid
graph TB
    subgraph "Natural Language Space"
        Conn["DTX Connection"]
        Chan["Logical Channel"]
        Svc["Developer Service"]
        Control["Control Service"]
        Provider["DVT Provider"]
    end

    subgraph "Code Entity Space"
        DTXConnection["DTXConnection<br/>'pymobiledevice3/dtx/connection.py'"]
        DTXChannel["DTXChannel<br/>'pymobiledevice3/dtx/channel.py'"]
        DTXService["DTXService<br/>'pymobiledevice3/dtx/service.py'"]
        DTXControlService["DTXControlService<br/>'pymobiledevice3/dtx/service.py'"]
        DtxServiceProvider["DtxServiceProvider<br/>'pymobiledevice3/dtx_service_provider.py'"]
    end

    Conn --- DTXConnection
    Chan --- DTXChannel
    Svc --- DTXService
    Control --- DTXControlService
    Provider --- DtxServiceProvider
    
    DtxServiceProvider -- "manages" --> DTXConnection
    DTXConnection -- "multiplexes" --> DTXChannel
    DTXChannel -- "wires to" --> DTXService
    DTXConnection -- "owns" --> DTXControlService
```
Sources: [pymobiledevice3/dtx/connection.py:43-60](), [pymobiledevice3/dtx_service_provider.py:44-68](), [pymobiledevice3/dtx/service.py:15-18]()

For details, see [DVT Provider and Service Architecture](#4.1).

Sources: [pymobiledevice3/dtx/connection.py:43-60](), [pymobiledevice3/dtx_service_provider.py:44-68](), [pymobiledevice3/dtx/service.py:15-18]()

---

## 4.2 Core Profile Session and CPU Tracing

Kernel-level profiling and tracing are driven by `CoreProfileSessionTap`. This component coordinates stackshots, `kdebug` recording, and kcdata parsing via `KdBufStream`, using a producer-consumer architecture over DTX queues [pymobiledevice3/dtx/__init__.py:53-54]().

For details, see [Core Profile Session and CPU Tracing](#4.2).

Sources: [pymobiledevice3/dtx/__init__.py:53-54]()

---

## 4.3 System Monitoring (Sysmontap)

`Sysmontap` enables real-time observation of process and system attributes, such as CPU consumption, memory footprints, and thread states. It integrates with the CLI through commands under `pymobiledevice3/cli/developer/dvt/sysmon.py` to stream metrics in text or NDJSON formats [pymobiledevice3/cli/developer/__init__.py:26]().

Title: Sysmon Tap Data Pipeline
```mermaid
graph TB
    subgraph "Natural Language Space"
        CLI["Sysmon CLI Command"]
        Tap["Sysmontap Instrument"]
        Parser["Plist / Archiver Decoder"]
        Stream["Async NDJSON Stream"]
    end

    subgraph "Code Entity Space"
        SysmonCLI["sysmon.py<br/>'pymobiledevice3/cli/developer/dvt/sysmon.py'"]
        SysmontapSvc["Sysmontap<br/>'pymobiledevice3/services/dvt/instruments/sysmontap.py'"]
        Unarchiver["archiver.unarchive<br/>'bpylist2/archiver.py'"]
        AsyncIter["AsyncIterator<br/>'collections.abc'"]
    end

    CLI --- SysmonCLI
    Tap --- SysmontapSvc
    Parser --- Unarchiver
    Stream --- AsyncIter

    SysmonCLI -- "consumes" --> AsyncIter
    SysmontapSvc -- "yields samples via" --> AsyncIter
    SysmontapSvc -- "decodes payloads using" --> Unarchiver
```
Sources: [pymobiledevice3/cli/developer/__init__.py:26]()

For details, see [System Monitoring (Sysmontap)](#4.3).

Sources: [pymobiledevice3/cli/developer/__init__.py:26]()

---

## 4.4 Process Control and Application Listing

Process management and application inventory queries are performed via `ProcessControl`, `DeviceInfo`, and `ApplicationListing` [pymobiledevice3/cli/developer/__init__.py:110-112](). These classes support launching apps, killing processes, sending signals, lifting memory limits (jetsam), and enumerating installed application bundles [pymobiledevice3/cli/developer/dvt/__init__.py:115-151]().

For details, see [Process Control and Application Listing](#4.4).

Sources: [pymobiledevice3/cli/developer/__init__.py:110-112]()

---

## 4.5 Activity Trace and Network Monitoring

Advanced diagnostics, such as unified logging (`ActivityTraceTap`), network socket monitoring (`NetworkMonitor`), power and energy profiling (`EnergyMonitor`), graphics metrics (`Graphics`), condition induction (`ConditionInducer`), screenshots, and location simulation, are exposed through specialized DVT instruments [pymobiledevice3/cli/developer/__init__.py:113-118]().

For details, see [Activity Trace and Network Monitoring](#4.5).

Sources: [pymobiledevice3/cli/developer/__init__.py:113-118]()

---

## 4.6 Developer Mode and Disk Images

Before any DVT or Instruments service can be reached, the target device must have Developer Mode enabled via AMFI and a matching Developer Disk Image (DDI) mounted using `MobileImageMounter`. On iOS 17+, cryptographic validation (`cryptexd`) and personalized DDIs are handled alongside network tunnel establishment [pymobiledevice3/cli/developer/__init__.py:61-71]().

For details, see [Developer Mode and Disk Images](#4.6).

Sources: [pymobiledevice3/cli/developer/__init__.py:61-71]()

---

## 4.7 Screen Streaming and Remote Display

The CoreDevice display stack provides remote screen viewing capabilities using HEVC/RTP streaming protocols. PyMobileDevice3 includes built-in servers such as `ScreenStreamServer` and `VncStreamServer`, alongside HID input injection, exposed via the `serve-web` and `serve-vnc` CLI commands [pymobiledevice3/cli/developer/__init__.py:80]().

For details, see [Screen Streaming and Remote Display](#4.7).

Sources: [pymobiledevice3/cli/developer/__init__.py:80]()

---

## 4.8 Symbol Fetching and Debugserver

Debugging and symbol resolution utilities (`dtfetchsymbols`, `remote_fetch_symbols`, and `dsc_uuid_map`) allow extraction and mapping of shared cache symbols. Furthermore, `debugserver` and `debugserver_applist` proxy management facilitate LLDB attachment for remote debugging sessions [pymobiledevice3/cli/developer/__init__.py:14]().

For details, see [Symbol Fetching and Debugserver](#4.8).

Sources: [pymobiledevice3/cli/developer/__init__.py:14]()

---

