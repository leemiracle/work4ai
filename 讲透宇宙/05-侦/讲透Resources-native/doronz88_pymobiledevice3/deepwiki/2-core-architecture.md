<!-- source: DeepWiki mcp.deepwiki.com · repo doronz88/pymobiledevice3 · page 2 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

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
- [pymobiledevice3/lockdown.py](pymobiledevice3/lockdown.py)
- [pymobiledevice3/service_connection.py](pymobiledevice3/service_connection.py)
- [pymobiledevice3/tcp_forwarder.py](pymobiledevice3/tcp_forwarder.py)
- [pymobiledevice3/usbmux.py](pymobiledevice3/usbmux.py)
- [tests/test_service_connection.py](tests/test_service_connection.py)

</details>



This page describes the foundational components that underpin all device communication in `pymobiledevice3`: how connections are established, how the protocol layers are structured, and how the service abstraction model lets individual service implementations remain independent of transport details [pymobiledevice3/lockdown.py:92-108](), [pymobiledevice3/service_connection.py:100-134]().

For in-depth treatment of specific subsystems, see the child pages:
- [LockdownClient and Device Connection](#2.1) — Detail LockdownClient, factory functions, get/set value operations, TcpLockdownClient, and connection lifecycle.
- [ServiceConnection and Protocol Layer](#2.2) — Explain ServiceConnection socket abstraction, plist serialization, SSL/TLS upgrade, async stream interface, and LockdownService base classes.
- [Pairing and Certificate Management](#2.3) — Describe pairing, certificate generation via ca.py, pair record storage (pair_records.py), SSL session establishment, and supervised pairing.
- [USBMux Protocol and Device Discovery](#2.4) — Document usbmuxd protocol, Binary vs Plist mux connections, device enumeration, MuxDevice, Bonjour discovery, and TCP forwarding.
- [CLI Framework and Command Dispatch](#2.5) — Explain the Typer-based CLI, Pmd3TyperGroup lazy loading, CLI_GROUPS, dependency injection via ServiceProviderDep, environment variables, and JSON output.
- [Exception Handling and Connection Recovery](#2.6) — Detail the exception hierarchy, automatic reconnection, RSDRequiredError auto-tunneling, darwin errno mapping, and invoke_cli_with_error_handling.

---

## Protocol Stack Overview

iOS communication in `pymobiledevice3` is organized as a layered stack. Each layer depends on the abstraction provided by the one below it. Traditional devices use `usbmuxd` over USB, while modern iOS (17+) and Wi-Fi connections utilize RemoteXPC/QUIC or direct TCP/IP tunnels [misc/understanding_idevice_protocol_layers.md:13-36](), [misc/RemoteXPC.md:17-28]().

### Protocol Stack Layering

```mermaid
---
title: "Protocol Stack Layering"
---
graph TD
    subgraph "Application_Layer"
        TyperCommands["TyperCommands"] -- "pymobiledevice3/cli/*" --> LockdownClientDep["LockdownClientDep"]
    end

    subgraph "Provider_Layer"
        LockdownClient["LockdownClient"] -- "pymobiledevice3/lockdown.py" --> LockdownServiceProvider["LockdownServiceProvider"]
    end

    subgraph "Transport_Layer"
        ServiceConnection["ServiceConnection"] -- "pymobiledevice3/service_connection.py" --> SocketWrapper["SocketWrapper"]
    end

    subgraph "Multiplexing_Layer"
        PlistMuxConnection["PlistMuxConnection"] -- "pymobiledevice3/usbmux.py" --> MuxConnection["MuxConnection"]
        BinaryMuxConnection["BinaryMuxConnection"] -- "pymobiledevice3/usbmux.py" --> USBMUXD_Socket["USBMUXD_Socket"]
    end

    subgraph "Physical_Network"
        iOS_Device["iOS_Device"] -- "port 62078" --> lockdownd["lockdownd"]
    end

    TyperCommands --> LockdownClient
    LockdownClient --> ServiceConnection
    ServiceConnection --> MuxConnection
    MuxConnection --> USBMUXD_Socket
    USBMux_Socket --> iOS_Device
```

Sources: [pymobiledevice3/lockdown.py:92-105](), [pymobiledevice3/service_connection.py:100-134](), [pymobiledevice3/usbmux.py:154-170]()

---

## 2.1 LockdownClient and Device Connection

The `LockdownClient` class defined in `pymobiledevice3/lockdown.py` acts as the primary gateway to the iOS `lockdownd` daemon running on TCP port `62078` [pymobiledevice3/lockdown.py:92-147](). It manages device value queries, pairing state, secure SSL session establishment, and spawning on-device services. 

Concrete subclasses and factory methods such as `create_using_usbmux`, `create_using_tcp`, and `create` initialize the underlying transport and perform initial handshakes [pymobiledevice3/lockdown.py:97-170]().

For details, see [LockdownClient and Device Connection](#2.1).

Sources: [pymobiledevice3/lockdown.py:92-170]()

---

## 2.2 ServiceConnection and Protocol Layer

The `ServiceConnection` class in `pymobiledevice3/service_connection.py` provides an asynchronous wrapper around raw sockets, handling length-prefixed Plist serialization via `build_plist` and `parse_plist`, as well as TLS upgrades for encrypted communication [pymobiledevice3/service_connection.py:49-134](). It abstracts away socket details, allowing higher-level service classes to transmit structured configuration dictionaries and binary streams reliably.

### Transport and Service Abstraction Mapping

```mermaid
---
title: "Transport and Service Abstraction Mapping"
---
graph TD
    subgraph "CodeEntitySpace"
        ServiceConnectionEntity["ServiceConnection"] -- "pymobiledevice3/service_connection.py" --> BuildPlist["build_plist"]
        ServiceConnectionEntity --> ParsePlist["parse_plist"]
        LockdownServiceProviderEntity["LockdownServiceProvider"] -- "pymobiledevice3/lockdown_service_provider.py" --> LockdownClientEntity["LockdownClient"]
        TcpForwarderBaseEntity["TcpForwarderBase"] -- "pymobiledevice3/tcp_forwarder.py" --> UsbmuxTcpForwarderEntity["UsbmuxTcpForwarder"]
    end

    subgraph "NaturalLanguageSpace"
        SocketAbstraction["SocketAbstraction"] --> ServiceConnectionEntity
        PlistSerialization["PlistSerialization"] --> BuildPlist
        DeviceServiceProvider["DeviceServiceProvider"] --> LockdownServiceProviderEntity
    end

    SocketAbstraction --> ServiceConnectionEntity
    PlistSerialization --> BuildPlist
```

Sources: [pymobiledevice3/service_connection.py:49-134](), [pymobiledevice3/lockdown.py:92-105](), [pymobiledevice3/tcp_forwarder.py:12-33]()

For details, see [ServiceConnection and Protocol Layer](#2.2).

Sources: [pymobiledevice3/service_connection.py:49-134]()

---

## 2.3 Pairing and Certificate Management

Device pairing establishes a trusted cryptographic relationship between the host workstation and the iOS device. Certificates are generated via `pymobiledevice3/ca.py`, pair records are stored and managed through `pymobiledevice3/pair_records.py`, and supervised pairing workflows are supported via dedicated lockdown commands [pymobiledevice3/ca.py:31-31](), [pymobiledevice3/pair_records.py:61-65](), [pymobiledevice3/cli/lockdown.py:112-123]().

For details, see [Pairing and Certificate Management](#2.3).

Sources: [pymobiledevice3/ca.py:31-31](), [pymobiledevice3/pair_records.py:61-65](), [pymobiledevice3/cli/lockdown.py:112-123]()

---

## 2.4 USBMux Protocol and Device Discovery

The multiplexing layer implemented in `pymobiledevice3/usbmux.py` handles communication with the system `usbmuxd` daemon over Unix domain sockets or TCP pipes, supporting both legacy `BinaryMuxConnection` and modern `PlistMuxConnection` protocols to enumerate devices via `MuxDevice` and forward ports [pymobiledevice3/usbmux.py:44-207]().

For details, see [USBMux Protocol and Device Discovery](#2.4).

Sources: [pymobiledevice3/usbmux.py:44-207]()

---

## 2.5 CLI Framework and Command Dispatch

The command-line interface is built using `Typer` and `typer_injector` in `pymobiledevice3/cli/`, utilizing lazy command loading via `Pmd3TyperGroup` and automatic dependency injection (such as `ServiceProviderDep`) to supply initialized clients to commands [pymobiledevice3/cli/lockdown.py:12-67]().

For details, see [CLI Framework and Command Dispatch](#2.5).

Sources: [pymobiledevice3/cli/lockdown.py:12-67]()

---

## 2.6 Exception Handling and Connection Recovery

Errors across the library are structured around a hierarchy rooted at `PyMobileDevice3Exception`, enabling precise error handling for usbmux failures, lockdown errors, and abrupt connection terminations, alongside automatic reconnection routines [pymobiledevice3/exceptions.py:33-57](), [pymobiledevice3/service_connection.py:14-19]().

For details, see [Exception Handling and Connection Recovery](#2.6).

Sources: [pymobiledevice3/exceptions.py:33-57](), [pymobiledevice3/service_connection.py:14-19]()

---

