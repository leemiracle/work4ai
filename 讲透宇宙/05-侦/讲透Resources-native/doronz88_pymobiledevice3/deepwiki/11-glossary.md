<!-- source: DeepWiki mcp.deepwiki.com · repo doronz88/pymobiledevice3 · page 11 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/markdown-lint.yml](.github/workflows/markdown-lint.yml)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/guides/writing-commands-with-service-provider.md](docs/guides/writing-commands-with-service-provider.md)
- [docs/index.md](docs/index.md)
- [markdownlint-config.json](markdownlint-config.json)
- [misc/RemoteXPC.md](misc/RemoteXPC.md)
- [misc/pyinstaller.md](misc/pyinstaller.md)
- [misc/understanding_idevice_protocol_layers.md](misc/understanding_idevice_protocol_layers.md)
- [pymobiledevice3/cli/lockdown.py](pymobiledevice3/cli/lockdown.py)
- [pymobiledevice3/cli/remote.py](pymobiledevice3/cli/remote.py)
- [pymobiledevice3/cli/restore.py](pymobiledevice3/cli/restore.py)
- [pymobiledevice3/irecv.py](pymobiledevice3/irecv.py)
- [pymobiledevice3/lockdown.py](pymobiledevice3/lockdown.py)
- [pymobiledevice3/remote/tunnel_service.py](pymobiledevice3/remote/tunnel_service.py)
- [pymobiledevice3/remote/utils.py](pymobiledevice3/remote/utils.py)
- [pymobiledevice3/restore/base_restore.py](pymobiledevice3/restore/base_restore.py)
- [pymobiledevice3/restore/device.py](pymobiledevice3/restore/device.py)
- [pymobiledevice3/restore/img4.py](pymobiledevice3/restore/img4.py)
- [pymobiledevice3/restore/recovery.py](pymobiledevice3/restore/recovery.py)
- [pymobiledevice3/restore/restore.py](pymobiledevice3/restore/restore.py)
- [pymobiledevice3/restore/tss.py](pymobiledevice3/restore/tss.py)
- [pymobiledevice3/service_connection.py](pymobiledevice3/service_connection.py)
- [pymobiledevice3/tcp_forwarder.py](pymobiledevice3/tcp_forwarder.py)
- [pymobiledevice3/tunneld/server.py](pymobiledevice3/tunneld/server.py)
- [pymobiledevice3/tunneld/ws_bridge.py](pymobiledevice3/tunneld/ws_bridge.py)
- [pymobiledevice3/usbmux.py](pymobiledevice3/usbmux.py)
- [tests/test_restore_device_repr.py](tests/test_restore_device_repr.py)
- [tests/test_service_connection.py](tests/test_service_connection.py)
- [tests/test_tunneld_connect.py](tests/test_tunneld_connect.py)
- [tests/test_tunneld_federation.py](tests/test_tunneld_federation.py)
- [tests/test_tunneld_ws_bridge.py](tests/test_tunneld_ws_bridge.py)

</details>



## Purpose and Scope

This page serves as a comprehensive glossary for codebase-specific terms, technical jargon, architectural abbreviations, and domain concepts used throughout `pymobiledevice3`. It provides precise definitions and maps Apple's proprietary terminology to the exact classes, functions, and modules implemented in the codebase.

---

## Core Communication Concepts

### Usbmux / usbmuxd
The USB Multiplexor daemon responsible for coordinating multiple connections to an iOS device over a single USB cable or network link. In `pymobiledevice3`, it is the foundational entry point for device discovery and socket establishment.
*   **Implementation:** `PlistMuxConnection` and `BinaryMuxConnection` handle low-level communication with the host's usbmuxd daemon [pymobiledevice3/usbmux.py:154-205]().
*   **MuxDevice:** A data class representing a discovered device with its `devid`, `serial` (UDID), and `connection_type` ("USB" or "Network") [pymobiledevice3/usbmux.py:128-152]().
*   **Data Flow:** `MuxConnection.create()` establishes a socket connection to `/var/run/usbmuxd` on Unix-like systems or `127.0.0.1:27015` on Windows [pymobiledevice3/usbmux.py:39-42](), dispatching plist or binary request packets to enumerate devices or forward ports [pymobiledevice3/usbmux.py:188-207]().

Sources: [pymobiledevice3/usbmux.py:39-42](), [pymobiledevice3/usbmux.py:128-152](), [pymobiledevice3/usbmux.py:154-205](), [pymobiledevice3/usbmux.py:188-207]()

### Lockdown
The primary service daemon running on every iOS device (traditionally on TCP port 62078). It reports device inventory values, manages host-to-device pairing records, and initiates all auxiliary services (such as syslog, AFC, and debuggers).
*   **Implementation:** `LockdownClient` is the abstract/concrete interface for interacting with the `lockdownd` daemon [pymobiledevice3/lockdown.py:95-108]().
*   **StartService:** The mechanism by which a client requests Lockdown to spawn a specific service and return an open port or socket [pymobiledevice3/cli/lockdown.py:44-51](). Service starting is also supported via `LockdownServiceProvider` [pymobiledevice3/lockdown_service_provider.py:1-25]().

Sources: [pymobiledevice3/lockdown.py:95-108](), [pymobiledevice3/cli/lockdown.py:44-51](), [pymobiledevice3/lockdown_service_provider.py:1-25]()

### ServiceConnection
A socket abstraction wrapper that adds support for Apple's standard length-prefixed plist message framing (a 4-byte big-endian integer header followed by a plist payload).
*   **Implementation:** `ServiceConnection` in [pymobiledevice3/service_connection.py:100-133]().
*   **Serialization:** Uses `build_plist` for outgoing messages [pymobiledevice3/service_connection.py:49-62]() and `parse_plist` for robust XML/Binary decoding [pymobiledevice3/service_connection.py:65-84]().
*   **SSL/TLS Upgrade:** Many lockdown services require upgrading the raw connection to TLS after the initial handshake, handled via `ServiceConnection.upgrade_to_tls()` [pymobiledevice3/service_connection.py:220-252]().

Sources: [pymobiledevice3/service_connection.py:49-133](), [pymobiledevice3/service_connection.py:220-252]()

### Protocol to Code Entity Mapping

Diagram: Protocol to Code Entity Mapping
```mermaid
graph TD
    subgraph "Apple_Protocol_Space"
        USB["USB Physical Layer"]
        USBMux["usbmuxd Protocol"]
        Lockdown["Lockdown Protocol"]
        Service["Service Protocol (Plist/Raw)"]
    end

    subgraph "Code_Entity_Space"
        MuxConn["PlistMuxConnection"]
        LDClient["LockdownClient"]
        SConn["ServiceConnection"]
        MDevice["MuxDevice"]
    end

    USB --> MDevice
    USBMux --> MuxConn
    Lockdown --> LDClient
    Service --> SConn

    MuxConn -- "creates" --> SConn
    LDClient -- "uses" --> SConn
    MDevice -- "connects via" --> MuxConn
```
Sources: [pymobiledevice3/usbmux.py:128-152](), [pymobiledevice3/lockdown.py:95-108](), [pymobiledevice3/service_connection.py:100-133]()

---

## iOS 17+ Tunneling & Remote Pairing

### RemoteXPC / CoreDevice / RSD
Starting with iOS 17, many developer and management services shifted from Lockdown-initiated TCP connections to a network tunneling architecture based on RemoteXPC, QUIC/TCP, and Remote Service Discovery (RSD).
*   **Tunnel Service:** Managed by services such as `CoreDeviceTunnelProxy` and `RemotePairingLockdownService` [pymobiledevice3/cli/lockdown.py:24]() (and CLI commands under `pymobiledevice3.cli.remote`).
*   **RSD:** Replaces Lockdown for discovering services over the tunnel's IPv6 interface, implemented via `RemoteServiceDiscoveryService` [pymobiledevice3/remote/remote_service_discovery.py:80-143]().

Sources: [pymobiledevice3/cli/lockdown.py:24](), [pymobiledevice3/remote/remote_service_discovery.py:80-143]()

### SRP (Secure Remote Password)
A password-authenticated key exchange (PAKE) protocol used during the `pair` command for network-connected or iOS 17+ devices to establish cryptographic trust without transmitting credentials in cleartext.
*   **Implementation:** Leverages underlying SRP session classes during remote pairing handshakes and tunnel setup [pymobiledevice3/cli/lockdown.py:24]().

Sources: [pymobiledevice3/cli/lockdown.py:24]()

### TunTap / utun / Userspace Stack
Virtual network interfaces used to route IPv6 traffic between the host operating system and the iOS device tunnel.
*   **Implementation:** Utilizes `TunTapDevice` to instantiate virtual adapters alongside userspace TCP stacks (`UserspaceRsdTunnel`) to avoid root/administrator requirements [pymobiledevice3/tcp_forwarder.py:12-15]().

Sources: [pymobiledevice3/tcp_forwarder.py:12-15]()

### Tunneling Data Flow

Diagram: Tunneling Data Flow Sequence
```mermaid
sequenceDiagram
    participant CLI as "pymobiledevice3 remote start-tunnel"
    participant T as "CoreDeviceTunnelProxy"
    participant V as "TunTapDevice"
    participant D as "iOS Device"

    CLI->>T: "start_tunnel()"
    T->>D: "Handshake (SRP / X25519)"
    T->>V: "Create Virtual Interface"
    loop Packet Relay
        V->>T: "Read IPv6 Packet"
        T->>D: "Wrap & Send (CDTunnelPacket)"
        D->>T: "Receive Packet"
        T->>V: "Write to interface"
    end
```
Sources: [pymobiledevice3/cli/lockdown.py:196-202]()

---

## Instrumentation & Diagnostics

### DTX Protocol
A proprietary Apple RPC multiplexing protocol used by "Instruments" and developer tools (`dvt/`). It manages message framing, channels, and fragmented payloads over secure TCP sockets.
*   **Implementation:** Logic resides across the `dvt/` package and `DvtSecureSocketProxy` [pymobiledevice3/remote/remotexpc.py:132-140]().

Sources: [pymobiledevice3/remote/remotexpc.py:132-140]()

### AFC (Apple File Conduit)
The protocol used to access and manage the iOS device filesystem sandbox. It supports file reading, writing, directory listing, and metadata queries.
*   **Implementation:** Errors and response codes are encapsulated in `AfcError` and related service classes. Exposed via the `afc` CLI group.

Sources: [pymobiledevice3/service_connection.py:49-84]()

### Crash Reports
Management of device diagnostic logs, crash reports, and system diagnostics archives.
*   **Implementation:** `CrashReportsManager` interfaces with the `com.apple.crashreportcopymobile` service.

Sources: [pymobiledevice3/lockdown.py:95-108]()

---

## Restore & Recovery

### IRecv
The interface for communicating with Apple devices when they are operating in Recovery mode, DFU mode, or WTF mode, utilizing low-level USB control and bulk transfers via PyUSB.
*   **Implementation:** Encapsulated by the `IRecv` class [pymobiledevice3/irecv.py:78-84]() and backed by the `IRECV_DEVICES` hardware database [pymobiledevice3/lockdown.py:73-75]().

Sources: [pymobiledevice3/lockdown.py:73-75](), [pymobiledevice3/irecv.py:78-84]()

### TSS (Ticket Signing Server)
Apple's online authorization server (`gs.apple.com`) that validates and signs cryptographic tickets (such as `ApImg4Ticket`) required to boot or restore firmware components.
*   **Implementation:** `TSSRequest` constructs the plist payload sent to Apple's signing server [pymobiledevice3/restore/tss.py:109-115](), and `TSSResponse` processes the signed ticket [pymobiledevice3/restore/tss.py:87-96]().

Sources: [pymobiledevice3/restore/tss.py:87-96](), [pymobiledevice3/restore/tss.py:109-115]()

### IMG4
The container format used for secure firmware components (such as KernelCache, DeviceTree, and iBoot) containing encoded payloads (`IM4P`), cryptographic tickets (`IM4M`), and restore properties (`IM4R`).
*   **Implementation:** Handled by `stitch_component` and related classes in the restore pipeline [pymobiledevice3/restore/restore.py:121-136]().

Sources: [pymobiledevice3/restore/restore.py:121-136]()

### Restore State Transitions

Diagram: Restore State Transitions
```mermaid
stateDiagram-v2
    [*] --> NormalMode: "Device Connected"
    NormalMode --> RecoveryMode: "Recovery.enter_recovery()"
    RecoveryMode --> RestoreMode: "Recovery.boot_ramdisk()"
    RestoreMode --> Personalizing: "TSSRequest/Response"
    Personalizing --> Flashing: "ASR (Apple Software Restore)"
    Flashing --> [*]: "Success"
```
Sources: [pymobiledevice3/restore/restore.py:121-136](), [pymobiledevice3/restore/recovery.py:24-28]()

---

## Miscellaneous Abbreviations

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **UDID** | Unique Device Identifier (Serial Number) | `MuxDevice.serial` [pymobiledevice3/usbmux.py:128-133]() |
| **ECID** | Exclusive Chip ID (UniqueChipID) | `ApECID` in `TSSRequest` [pymobiledevice3/restore/tss.py:109-115]() |
| **BUID** | Boot Unique ID / System BUID | `SYSTEM_BUID` [pymobiledevice3/lockdown.py:76]() |
| **ASR** | Apple Software Restore (Imaging utility) | `ASRClient` [pymobiledevice3/restore/restore.py:22-28]() |
| **FDR** | Factory Data Recovery | `FDRClient` [pymobiledevice3/restore/restore.py:31-31]() |
| **IPSW** | iPhone Software (Firmware package) | `IPSW` parser [pymobiledevice3/restore/restore.py:17-19]() |
| **WIR** | Web Inspector Remote | `WebinspectorService` [pymobiledevice3/remote/remote_service_discovery.py:41-46]() |
| **CDP** | Chrome DevTools Protocol | `cdp_server` module |
| **DDI** | Developer Disk Image | Mounted via `MobileImageMounter` |
| **RSD** | Remote Service Discovery | `RemoteServiceDiscoveryService` [pymobiledevice3/remote/remote_service_discovery.py:80-93]() |

Sources: [pymobiledevice3/usbmux.py:128-133](), [pymobiledevice3/lockdown.py:76](), [pymobiledevice3/remote/remote_service_discovery.py:41-46](), [pymobiledevice3/remote/remote_service_discovery.py:80-93](), [pymobiledevice3/restore/restore.py:17-31](), [pymobiledevice3/restore/tss.py:109-115]()