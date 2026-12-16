<!-- source: DeepWiki mcp.deepwiki.com · repo doronz88/pymobiledevice3 · page 3 Remote Access and Tunneling (iOS 17+) · fetched 2026-11-16 -->

# Remote Access and Tunneling (iOS 17+)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/environment-variables.md](docs/guides/environment-variables.md)
- [docs/guides/ios17-tunnels.md](docs/guides/ios17-tunnels.md)
- [pymobiledevice3/cli/remote.py](pymobiledevice3/cli/remote.py)
- [pymobiledevice3/remote/tunnel_service.py](pymobiledevice3/remote/tunnel_service.py)
- [pymobiledevice3/remote/utils.py](pymobiledevice3/remote/utils.py)
- [pymobiledevice3/tunneld/api.py](pymobiledevice3/tunneld/api.py)
- [pymobiledevice3/tunneld/server.py](pymobiledevice3/tunneld/server.py)
- [pymobiledevice3/tunneld/ws_bridge.py](pymobiledevice3/tunneld/ws_bridge.py)
- [tests/test_tunneld_connect.py](tests/test_tunneld_connect.py)
- [tests/test_tunneld_federation.py](tests/test_tunneld_federation.py)
- [tests/test_tunneld_remote_bridge.py](tests/test_tunneld_remote_bridge.py)
- [tests/test_tunneld_ws_bridge.py](tests/test_tunneld_ws_bridge.py)

</details>



This page covers `pymobiledevice3`'s remote infrastructure for iOS 17+ devices, explaining why tunneling is necessary, how the RemoteXPC architecture replaces traditional `lockdownd` access, and how the network tunneling system is organized. This is a parent page; detailed technical implementations are delegated to its child pages.

Sources: [docs/guides/ios17-tunnels.md:1-5](), [pymobiledevice3/remote/tunnel_service.py:1-51]()

## The iOS 17+ Paradigm Shift

Starting with iOS 17, Apple fundamentally changed how developer services are accessed. Traditional `lockdownd` connections via USB or Wi-Fi became insufficient for modern developer operations, requiring a transition to **RemoteXPC** communication over virtual network tunnels.

1. **Developer Services via RemoteXPC**: Services no longer respond to direct `lockdownd` `StartService` requests. Instead, a RemoteXPC handshake against the Remote Service Discovery (RSD) port yields `peer_info` describing available services and their dynamic TCP ports [pymobiledevice3/remote/remote_service_discovery.py:54-65]().
2. **IP-Layer Communication**: The device establishes an Ethernet-over-USB interface (USB CDC-NCM), requiring full IPv6 network routing over a tunnel interface [pymobiledevice3/remote/tunnel_service.py:118-120]().
3. **Enhanced Security**: Authentication utilizes Secure Remote Password (SRP) [pymobiledevice3/remote/tunnel_service.py:46-48]() handshakes and encrypted tunneling protocols (`QUIC` or `TLS-PSK`) [pymobiledevice3/remote/tunnel_service.py:40-61]().
4. **No-Root Evolution**: `pymobiledevice3` supports no-root tunnels by default via host native piggybacking (`remoted` on macOS) [docs/guides/ios17-tunnels.md:35-39]() or userspace network stacks (`pmd-pytcp` on Linux/Windows) [docs/guides/ios17-tunnels.md:40-41]().

Sources: [docs/guides/ios17-tunnels.md:3-45](), [pymobiledevice3/remote/remote_service_discovery.py:54-65](), [pymobiledevice3/remote/tunnel_service.py:40-61]()

---

## High-Level Tunnel Architecture

The tunneling subsystem bridges host-side socket connections to the device's RemoteXPC services through various transport layers, proxy helpers, and network stacks.

Titled: **End-to-End Tunnel Architecture and Code Entities**
```mermaid
graph TB
    subgraph CLI["CLI and Entrypoints"]
        cli_remote["pymobiledevice3.cli.remote"]
        cli_tunneld["cli_tunneld()"]
    end

    subgraph ServiceLayer["Tunnel Services"]
        TunneldRunner["TunneldRunner"]
        CoreDeviceTunnelService["CoreDeviceTunnelService"]
        RemotePairingTunnelService["RemotePairingTunnelService"]
        CoreDeviceTunnelProxy["CoreDeviceTunnelProxy"]
    end

    subgraph Discovery["Discovery and Handshake"]
        RemoteServiceDiscoveryService["RemoteServiceDiscoveryService"]
        RemotePairingProtocol["RemotePairingProtocol"]
    end

    subgraph NetworkStacks["Network Stacks"]
        TunTapDevice["TunTapDevice"]
        UserspaceTun["UserspaceTun"]
        UserspaceDialPlane["UserspaceDialPlane"]
    end

    cli_remote --> cli_tunneld
    cli_tunneld --> TunneldRunner
    TunneldRunner --> RemotePairingTunnelService
    cli_remote --> RemoteServiceDiscoveryService
    RemoteServiceDiscoveryService --> CoreDeviceTunnelService
    RemoteServiceDiscoveryService --> CoreDeviceTunnelProxy
    RemotePairingProtocol --> RemotePairingTunnelService
    RemotePairingTunnelService --> TunTapDevice
    CoreDeviceTunnelProxy --> UserspaceTun
    UserspaceDialPlane --> UserspaceTun
```
Sources: [pymobiledevice3/cli/remote.py:93-125](), [pymobiledevice3/remote/tunnel_service.py:35-43](), [pymobiledevice3/tunneld/server.py:134-145]()

---

## Mapping Natural Language Concepts to Code Entities

To bridge high-level system components with the underlying codebase, the following diagram maps functional tunneling concepts to their concrete Python modules and classes.

Titled: **Natural Language to Code Entity Mapping**
```mermaid
graph LR
    subgraph NaturalLanguage["Natural Language Space"]
        TunnelDaemon["Tunnel Daemon Server"]
        ServiceDiscovery["Remote Service Discovery"]
        PairingProtocol["Secure Pairing Protocol"]
        WebsocketBridge["Websocket /connect Bridge"]
    end

    subgraph CodeSpace["Code Entity Space"]
        TunneldRunner["pymobiledevice3.tunneld.server.TunneldRunner"]
        RemoteServiceDiscoveryService["pymobiledevice3.remote.remote_service_discovery.RemoteServiceDiscoveryService"]
        RemotePairingProtocol["pymobiledevice3.remote.tunnel_service.RemotePairingProtocol"]
        TunneldConnectDialer["pymobiledevice3.tunneld.api.TunneldConnectDialer"]
    end

    TunnelDaemon --> TunneldRunner
    ServiceDiscovery --> RemoteServiceDiscoveryService
    PairingProtocol --> RemotePairingProtocol
    WebsocketBridge --> TunneldConnectDialer
```
Sources: [pymobiledevice3/remote/remote_service_discovery.py:35](), [pymobiledevice3/remote/tunnel_service.py:39](), [pymobiledevice3/tunneld/api.py:22](), [pymobiledevice3/tunneld/server.py:134]()

---

## Child Pages Overview

For complete technical specifications, implementation details, and deep dives, refer to the following child sections:

- **Tunnel Service Architecture** (#3.1) — Covers tunnel creation flows, lifecycle management across `CoreDeviceTunnelService`, `RemotePairingTunnelService`, and `CoreDeviceTunnelProxy`, and the execution of `start_tunnel()` [pymobiledevice3/cli/remote.py:33]().
- **Remote Pairing Protocol (SRP-based)** (#3.2) — Details SRP authentication, multi-stage handshakes, X25519 key exchanges, HKDF derivation, ChaCha20Poly1305 encryption, and `serve_pairable_host()` [pymobiledevice3/remote/tunnel_service.py:42]().
- **Tunnel Protocols (QUIC and TCP)** (#3.3) — Compares QUIC (`qh3`) and TCP (`TLS-PSK`) tunnel implementations, data framing, and MTU / `CDTunnel` negotiation [pymobiledevice3/remote/tunnel_service.py:118-185]().
- **TunTap Virtual Network Interfaces** (#3.4) — Describes kernel `utun` interface creation via `pytun_pmd3`, IPv6 address assignment, routing tables, and tun read/write loops [pymobiledevice3/remote/tunnel_service.py:39]().
- **Tunneld Server and Device Monitoring** (#3.5) — Documents `TunneldRunner` and `TunneldCore` daemons, the FastAPI REST API, websocket `/connect` bridges [pymobiledevice3/tunneld/api.py:22-37](), and upstream federation [pymobiledevice3/tunneld/server.py:101-146]().
- **Remote Service Discovery (RSD)** (#3.6) — Explains the RSD protocol (`RemoteServiceDiscoveryService`), `peer_info` parsing, RemoteXPC message serialization, and the `LockdownServiceProvider` abstraction [pymobiledevice3/remote/remote_service_discovery.py:35]().
- **Device Discovery Methods** (#3.7) — Details discovery mechanisms including USB CDC-NCM monitoring, Bonjour (`_remotepairing._tcp`), usbmux events, `mobdev2`, and macOS `stop_remoted` conflict resolution [pymobiledevice3/remote/utils.py:93-121]().
- **Remote CLI Commands** (#3.8) — Documents CLI operations under `remote` (`browse`, `start-tunnel`, `pair`, `tunneld`, `rsd-info`, `service`), transport preferences, and `--rsd` options [pymobiledevice3/cli/remote.py:86-184]().
- **Userspace and Native Network Stacks** (#3.9) — Explains the root-free userspace PyTCP stack (`UserspaceRsdTunnel`, `UserspaceDialPlane`) and the macOS native `remoted`-piggyback tunnel [pymobiledevice3/remote/userspace_tunnel.py:1-31](), [docs/guides/ios17-tunnels.md:29-48]().
- **CoreDevice Services** (#3.10) — Documents remote `core_device` submodules (`app_service`, `device_info`, `diagnostics`, `file_service`, `configuration`, `icon`, `pasteboard`) operating over RemoteXPC.

Sources: [pymobiledevice3/cli/remote.py:54-184](), [pymobiledevice3/remote/tunnel_service.py:35-43](), [pymobiledevice3/remote/userspace_tunnel.py:1-31](), [docs/guides/ios17-tunnels.md:29-48]()

---

