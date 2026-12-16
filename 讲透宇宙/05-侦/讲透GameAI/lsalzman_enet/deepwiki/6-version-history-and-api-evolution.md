<!-- source: DeepWiki mcp.deepwiki.com · repo lsalzman/enet · page 6 Version History and API Evolution · fetched 2026-11-12 -->

# Version History and API Evolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- ChangeLog
- docs/license.dox

</details>



This page documents the changes and improvements to ENet over time, focusing on API stability, evolution, and changes between versions. It provides a chronological record of ENet's development and helps developers understand how to adapt their code when upgrading between versions.

For build instructions and installation details, see [Building and Installing ENet](#5). For API reference documentation, see [API Reference](#3).

## Overview of Version History

ENet has maintained a consistent versioning scheme with major, minor, and patch versions. The library has evolved through three major versions (1.1, 1.2, and 1.3), with the current development focused on the 1.3.x series.

```mermaid
timeline
    title "ENet Version Timeline"
    1.1 (June 2007) : "Initial documented release"
                     : "Basic reliable UDP functionality"
    1.2 (February 2008) : "Enhanced sequence number handling"
                         : "Added enet_host_check_events()"
    1.2.2 (June 2010) : "Added usage statistics"
                       : "Improved checksum handling"
    1.3.0 (June 2010) : "Major protocol change"
                       : "Not compatible with 1.2.x"
                       : "Added built-in compression"
    1.3.13 (April 2015) : "Added premake and cmake support"
    1.3.18 (April 2024) : "Latest release"
                         : "Performance improvements"
                         : "MTU negotiation fixes"
```

Sources: [ChangeLog:109-127](), [ChangeLog:1-9]()

## Protocol and API Compatibility

ENet's development has generally maintained API stability within major versions, with one notable exception between 1.2.x and 1.3.0. Understanding these compatibility boundaries is crucial when upgrading.

```mermaid
graph TD
    subgraph "Protocol Compatibility"
        V11["Version 1.1.x"] --- V12["Version 1.2.x"]
        V12 -.- |"Not Protocol Compatible"| V13["Version 1.3.x"]
    end
    
    subgraph "API Compatibility"
        A11["API 1.1.x"] --- A12["API 1.2.x"]
        A12 -.- |"API Changes"| A13["API 1.3.x"]
    end
    
    classDef version fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class V11,V12,V13,A11,A12,A13 version;
```

Sources: [ChangeLog:124-126]()

## Major API Changes

### 1.3.0 Breaking Changes (June 2010)

Version 1.3.0 introduced the most significant changes to the ENet API, requiring code modifications when upgrading from 1.2.x:

1. **Channel Limit Parameter**: `enet_host_create()` now requires the channel limit to be specified as a parameter
2. **Connect Data Parameter**: `enet_host_connect()` now accepts a data parameter that's supplied to the receiving host in the event data field for a connect event
3. **Built-in Compression**: Added an adaptive order-2 PPM range coder as a compression option via `enet_host_compress_with_range_coder()`
4. **Protocol Compatibility**: Not protocol compatible with the 1.2 series or earlier

Sources: [ChangeLog:111-126]()

### Notable Additions in 1.3.x Series

The 1.3.x series has seen continuous improvement with new features and capabilities:

| Version | Feature Addition | Function/Field |
|---------|-----------------|----------------|
| 1.3.3   | Per-peer ping configuration | `enet_peer_ping_interval()` |
| 1.3.3   | Per-peer timeout configuration | `enet_peer_timeout()` |
| 1.3.5   | Unreliable packet fragmenting | `ENET_PACKET_FLAG_UNRELIABLE_FRAGMENT` |
| 1.3.7   | Packet user data field | `userData` field in `ENetPacket` |
| 1.3.8   | Linked version checking | `enet_linked_version()` |
| 1.3.9   | IP duplicate limits | `duplicatePeers` option in `ENetHost` |
| 1.3.12  | Maximum packet size control | `maximumPacketSize` field in `ENetHost` |
| 1.3.12  | Maximum waiting data control | `maximumWaitingData` field in `ENetHost` |

Sources: [ChangeLog:33-104]()

## API Evolution Diagram

```mermaid
classDiagram
    class "ENetHost v1.2" {
        ENetPeer* peers
        ENetSocket socket
        +enet_host_create()
        +enet_host_connect()
    }
    
    class "ENetHost v1.3" {
        ENetPeer* peers
        ENetSocket socket
        duplicatePeers
        maximumPacketSize
        maximumWaitingData
        +enet_host_create(channelLimit)
        +enet_host_connect(data)
        +enet_host_compress_with_range_coder()
    }
    
    class "ENetPacket v1.2" {
        data
        dataLength
        flags
        referenceCount
        +ENET_PACKET_FLAG_RELIABLE
        +ENET_PACKET_FLAG_NO_ALLOCATE
    }
    
    class "ENetPacket v1.3" {
        data
        dataLength
        flags
        referenceCount
        userData
        +ENET_PACKET_FLAG_RELIABLE
        +ENET_PACKET_FLAG_NO_ALLOCATE
        +ENET_PACKET_FLAG_UNRELIABLE_FRAGMENT
        +ENET_PACKET_FLAG_SENT
    }
    
    "ENetHost v1.2" <|-- "ENetHost v1.3" : Evolution
    "ENetPacket v1.2" <|-- "ENetPacket v1.3" : Evolution
```

Sources: [ChangeLog:70-74](), [ChangeLog:111-126](), [ChangeLog:40-43](), [ChangeLog:58-59](), [ChangeLog:100-101]()

## Chronological Release History

### ENet 1.3.18 (April 14, 2024)
- Packet sending performance improvements
- MTU negotiation fixes
- Checksum alignment fix
- No more dynamic initialization of checksum table
- Added `ENET_SOCKOPT_TTL`

### ENet 1.3.17 (November 15, 2020)
- Fixes for sender getting too far ahead of receiver that can cause instability with reliable packets

### ENet 1.3.16 (September 8, 2020)
- Fixed bug in unreliable fragment queuing
- Use single output queue for reliable and unreliable packets for saner ordering
- Reverted experimental throttle changes that were less stable than prior algorithm

### ENet 1.3.15 (April 20, 2020)
- Quicker RTT initialization
- Use fractional precision for RTT calculations
- Fixes for packet throttle with low RTT variance
- Miscellaneous socket bug fixes

### ENet 1.3.14 (January 27, 2019)
- Bug fix for `enet_peer_disconnect_later()`
- Use getaddrinfo and getnameinfo where available
- Miscellaneous cleanups

### ENet 1.3.13 (April 30, 2015)
- Miscellaneous bug fixes
- Added premake and cmake support
- Miscellaneous documentation cleanups

### ENet 1.3.12 (April 24, 2014)
- Added `maximumPacketSize` and `maximumWaitingData` fields to `ENetHost` to limit the amount of data waiting to be delivered on a peer
- Default `maximumPacketSize` is 32MB

### ENet 1.3.11 (December 26, 2013)
- Allow an `ENetHost` to connect to itself
- Fixed possible bug with disconnect notifications during connect attempts
- Fixed some preprocessor definition bugs

### ENet 1.3.10 (October 23, 2013)
- Doubled maximum reliable window size
- Fixed RCVTIMEO/SNDTIMEO socket options and also added NODELAY

### ENet 1.3.9 (August 19, 2013)
- Added `duplicatePeers` option to `ENetHost` which can limit the number of peers from duplicate IPs
- Added `enet_socket_get_option()` and `ENET_SOCKOPT_ERROR`
- Added `enet_host_random_seed()` platform stub

### ENet 1.3.8 (June 2, 2013)
- Added `enet_linked_version()` for checking the linked version
- Added `enet_socket_get_address()` for querying the local address of a socket
- Handle EINTR in `enet_socket_wait()` so that `enet_host_service()` doesn't propagate errors from signals
- Optimized `enet_host_bandwidth_throttle()` to be less expensive for large numbers of peers

### ENet 1.3.7 (March 6, 2013)
- Added `ENET_PACKET_FLAG_SENT` to indicate that a packet is being freed because it has been sent
- Added `userData` field to `ENetPacket`
- Changed how random seed is generated on Windows to avoid import warnings
- Fixed case where disconnects could be generated with no preceding connect event

### ENet 1.3.6 (December 11, 2012)
- Added support for intercept callback in `ENetHost` for processing raw packets before ENet
- Added `enet_socket_shutdown()` for issuing shutdown on a socket
- Fixed `enet_socket_connect()` to not error on non-blocking connects
- Fixed bug in MTU negotiation during connections

### ENet 1.3.5 (July 31, 2012)
- Fixed bug in unreliable packet fragment queuing

### ENet 1.3.4 (May 29, 2012)
- Added `enet_peer_ping_interval()` for configuring per-peer ping intervals
- Added `enet_peer_timeout()` for configuring per-peer timeouts
- Added protocol packet size limits

### ENet 1.3.3 (June 28, 2011)
- Fixed bug with simultaneous disconnects not dispatching events

### ENet 1.3.2 (May 31, 2011)
- Added support for unreliable packet fragmenting via the packet flag `ENET_PACKET_FLAG_UNRELIABLE_FRAGMENT`
- Fixed regression in unreliable packet queuing
- Added check against received port to limit some forms of IP-spoofing

### ENet 1.3.1 (February 10, 2011)
- Fixed bug in tracking of reliable data in transit
- Reliable data window size now scales with the throttle
- Fixed bug in fragment length calculation when checksums are used

### ENet 1.3.0 (June 5, 2010)
- **Protocol breaking changes** - not compatible with 1.2.x
- `enet_host_create()` now requires the channel limit to be specified as a parameter
- `enet_host_connect()` now accepts a data parameter for connection events
- Added an adaptive order-2 PPM range coder as a built-in compressor
- Added support for packet compression configurable with a callback
- Improved session number handling to not rely on the packet checksum field, saving 4 bytes per packet
- Removed the dependence on the rand callback for session number handling

Sources: [ChangeLog:1-127]()

## Migration Guides

### Migrating from 1.2.x to 1.3.0

When upgrading from ENet 1.2.x to 1.3.0 or later, you'll need to make the following changes to your code:

1. **Update `enet_host_create()` calls** to include the channel limit parameter:
   ```c
   // 1.2.x
   host = enet_host_create(&address, maxPeers, bandwidth, bandwidth);
   
   // 1.3.0+
   host = enet_host_create(&address, maxPeers, channelLimit, bandwidth, bandwidth);
   ```

2. **Update `enet_host_connect()` calls** to include the data parameter:
   ```c
   // 1.2.x
   peer = enet_host_connect(host, &address, channelCount);
   
   // 1.3.0+
   peer = enet_host_connect(host, &address, channelCount, userData);
   ```

3. **Review checksum usage** if you were previously using the compile-time option for checksums. In 1.3.0, you must explicitly set the checksum callback:
   ```c
   host->checksum = enet_crc32;  // To enable checksums
   ```

4. **Network protocol compatibility**: If your application needs to communicate with systems running ENet 1.2.x, you'll need to maintain separate 1.2.x and 1.3.x implementations, as they are not protocol compatible.

Sources: [ChangeLog:111-126]()

### Migrating from 1.1 to 1.2

When upgrading from ENet 1.1 to 1.2, be aware of:

1. **Sequence number overflow handling**: The 1.2 series revised sequence number overflow handling, which could potentially cause random disconnects with 1.1 implementations.
   
2. **Additional API functions**: New functions like `enet_host_check_events()` were added that could improve application performance.

3. **Socket option setting**: Socket option setting was factored out into `enet_socket_set_option()` and is now set separately from `enet_socket_create()`.

Sources: [ChangeLog:174-189]()

## License and Copyright Information

ENet is licensed under the MIT License, making it suitable for both commercial and non-commercial use.

Copyright (c) 2002-2024 Lee Salzman

Sources: [docs/license.dox:1-25]()

---

