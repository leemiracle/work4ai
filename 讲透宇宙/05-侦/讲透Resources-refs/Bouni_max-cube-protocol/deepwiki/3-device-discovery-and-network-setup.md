<!-- source: DeepWiki mcp.deepwiki.com · repo Bouni/max-cube-protocol · page 3 Device Discovery and Network Setup · fetched 2026-11-16 -->

# Device Discovery and Network Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cube_Discovery.md](Cube_Discovery.md)

</details>



## Purpose and Scope

This page provides a high-level overview of the out-of-band UDP communication mechanisms used for discovering MAX! Cubes on a local network, retrieving network settings, and configuring remote URLs, NTP synchronization, and system parameters. Because TCP communication requires a known IP address and an active session, UDP port `23272` is utilized for initial discovery and network management tasks.

This is a parent page. Detailed packet layouts, payload byte breakdowns, and request types are documented in the child pages:
- For UDP discovery packets and request types, see [UDP Discovery Protocol](#3.1).
- For URL, NTP, and time configuration messages, see [URL, NTP and Time Configuration](#3.2).

Sources: [Cube_Discovery.md:1-124]()

---

## UDP Discovery and Network Overview

The MAX! Cube listens on UDP port `23272` to handle broadcast and multicast requests [Cube_Discovery.md:2-4]. Unlike the primary TCP control channel, UDP operations allow clients to locate unconfigured or dynamically addressed Cubes, inspect low-level network topology (such as gateway and DNS assignments), and trigger reboots or firmware update modes [Cube_Discovery.md:4-6].

Discovery relies on transmitting a specific byte prefix combined with either wildcards or a device serial number [Cube_Discovery.md:14-17]. Upon receiving a valid datagram, the Cube responds with its hardware identity, firmware version, RF address, and IP information [Cube_Discovery.md:10-34].

```mermaid
graph TD
    Client["Client Application"] -->|"Broadcast UDP Packet (Port 23272)"| Cube["MAX! Cube"]
    Cube -->|"Unicast UDP Response (Port 23272)"| Client
    
    subgraph "Request Structure"
        Prefix["eQ3Max*\\0"] --> Serial["SerialNumber or '*'"]
        Serial --> ReqType["Request Type ('I', 'N', 'h', 'c', 'R')"]
    end
```
Sources: [Cube_Discovery.md:2-56]()

---

## UDP Discovery Protocol (`3.1`)

To discover a Cube without knowing its IP address, clients broadcast a 19-byte packet to UDP port `23272` [Cube_Discovery.md:10-12]. Replacing the wildcard characters (`*`) with a specific device serial number allows targeted queries [Cube_Discovery.md:17]. 

The supported UDP request types include:
- `I` (Identify): Retrieves basic device metadata, serial number, RF address, and firmware version [Cube_Discovery.md:31-34, 51].
- `N` (Get network address): Queries IP, gateway, netmask, and DNS server configurations [Cube_Discovery.md:52, 60-74].
- `h` (Get URL information): Retrieves portal server addresses and paths [Cube_Discovery.md:53, 76-98].
- `c` (Get network default info): Queries default IP configuration parameters [Cube_Discovery.md:54, 100-124].
- `R` (Reboot): Triggers a device reboot [Cube_Discovery.md:55].

```mermaid
graph TD
    SubNet["Network Broadcast"] -->|"eQ3Max\\0 + * + I"| IdentifyReq["Identify Request 'I'"]
    SubNet -->|"eQ3Max\\0 + Serial + N"| NetworkReq["Network Address Request 'N'"]
    SubNet -->|"eQ3Max\\0 + Serial + h"| UrlReq["URL Request 'h'"]
    SubNet -->|"eQ3Max\\0 + Serial + c"| DefaultReq["Default Config Request 'c'"]
    SubNet -->|"eQ3Max\\0 + Serial + R"| RebootReq["Reboot Request 'R'"]

    IdentifyReq --> RespI["Device Identity & Firmware"]
    NetworkReq --> RespN["IP, Gateway, Netmask, DNS"]
    UrlReq --> Resph["Server Address & Path"]
    DefaultReq --> Respc["Default IP Parameters"]
    RebootReq --> RespR["Device Reset"]
```
Sources: [Cube_Discovery.md:10-124]()

For full packet layouts, byte offsets, and field descriptions, see [UDP Discovery Protocol](#3.1).

---

## URL, NTP and Time Configuration (`3.2`)

Beyond basic network discovery, the UDP interface governs system-level integrations such as synchronization with Network Time Protocol (NTP) servers, portal endpoints, and internal clock configurations. These parameters ensure that the Cube maintains accurate scheduling for heating profiles independently of external client connections.

For detailed payload structures, field lengths, and decoding rules for network URLs, NTP servers, and time configurations, see [URL, NTP and Time Configuration](#3.2).

Sources: [Cube_Discovery.md:76-98]()

---

