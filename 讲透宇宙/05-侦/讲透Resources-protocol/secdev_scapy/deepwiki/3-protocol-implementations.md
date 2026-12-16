<!-- source: DeepWiki mcp.deepwiki.com · repo secdev/scapy · page 3 Protocol Implementations · fetched 2026-11-16 -->

# Protocol Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scapy/base_classes.py](scapy/base_classes.py)
- [scapy/fields.py](scapy/fields.py)
- [scapy/layers/dns.py](scapy/layers/dns.py)
- [scapy/layers/inet.py](scapy/layers/inet.py)
- [scapy/layers/inet6.py](scapy/layers/inet6.py)
- [scapy/layers/l2.py](scapy/layers/l2.py)
- [scapy/layers/tls/automaton.py](scapy/layers/tls/automaton.py)
- [scapy/layers/tls/automaton_cli.py](scapy/layers/tls/automaton_cli.py)
- [scapy/layers/tls/automaton_srv.py](scapy/layers/tls/automaton_srv.py)
- [scapy/layers/tls/crypto/groups.py](scapy/layers/tls/crypto/groups.py)
- [scapy/layers/tls/extensions.py](scapy/layers/tls/extensions.py)
- [scapy/layers/tls/handshake.py](scapy/layers/tls/handshake.py)
- [scapy/layers/tls/handshake_sslv2.py](scapy/layers/tls/handshake_sslv2.py)
- [scapy/layers/tls/keyexchange.py](scapy/layers/tls/keyexchange.py)
- [scapy/layers/tls/keyexchange_tls13.py](scapy/layers/tls/keyexchange_tls13.py)
- [scapy/layers/tls/record.py](scapy/layers/tls/record.py)
- [scapy/layers/tls/record_sslv2.py](scapy/layers/tls/record_sslv2.py)
- [scapy/layers/tls/record_tls13.py](scapy/layers/tls/record_tls13.py)
- [scapy/layers/tls/session.py](scapy/layers/tls/session.py)
- [scapy/modules/nmap.py](scapy/modules/nmap.py)
- [test/fields.uts](test/fields.uts)
- [test/nmap.uts](test/nmap.uts)
- [test/scapy/layers/dns.uts](test/scapy/layers/dns.uts)
- [test/scapy/layers/dns_dnssec.uts](test/scapy/layers/dns_dnssec.uts)
- [test/scapy/layers/dns_edns0.uts](test/scapy/layers/dns_edns0.uts)
- [test/scapy/layers/inet6.uts](test/scapy/layers/inet6.uts)
- [test/scapy/layers/l2.uts](test/scapy/layers/l2.uts)
- [test/scapy/layers/tls/tls.uts](test/scapy/layers/tls/tls.uts)

</details>



## Overview

This page documents the high-level approach to protocol implementation in Scapy. Protocol implementations are the core of Scapy's ability to craft and dissect network packets across various networking layers. Each protocol is defined as a Python class inheriting from the `Packet` base class, using a declarative field system to specify its structure.

For detailed information on specific protocol families, see the child pages:
- [DNS Protocol](#3.1)
- [DHCP and DHCPv6](#3.2)
- [TLS Protocol](#3.3)
- [802.11 Wireless](#3.4)
- [Bluetooth and BLE](#3.5)
- [HTTP, HTTP/2, and Application Layer](#3.6)

## Protocol Implementation Architecture

Scapy's protocol implementations are built on the `Packet` class defined in `scapy/packet.py`, which provides the foundational methods for packet building and dissection [scapy/packet.py:83-87](). Protocol structure is specified via the `fields_desc` list, where fields define each part of the packet [scapy/packet.py:109-109]().

Each field handles conversion between multiple data representations, enabling Scapy to translate from a user-friendly format to the raw byte stream of network packets. This conversion allows precise packet crafting and accurate parsing when sniffing.

### Code Entity Relationship

To clarify how Scapy models network protocols in code, the following class diagram maps natural language protocol layers to the main classes and fields used in Scapy's core network stack:

```mermaid
classDiagram
    class Packet {
        +fields_desc List
        +payload Packet
        +underlayer Packet
        +build() bytes
        +dissect(bytes)
    }
    
    class IP {
        <<Layer 3>>
        +src IPField
        +dst DestField
        +ttl ByteField
    }
    
    class IPv6 {
        <<Layer 3>>
        +src SourceIP6Field
        +dst DestIP6Field
        +nh ByteEnumField
    }
    
    class TCP {
        <<Layer 4>>
        +sport ShortField
        +dport ShortField
        +flags FlagsField
    }
    
    class Ether {
        <<Layer 2>>
        +src SourceMACField
        +dst DestMACField
        +type XShortEnumField
    }

    Packet <|-- IP
    Packet <|-- IPv6
    Packet <|-- TCP
    Packet <|-- Ether
```
Sources: [scapy/packet.py:83-109](), [scapy/layers/inet.py:44-74](), [scapy/layers/inet6.py:37-63](), [scapy/layers/l2.py:198-250]()

## Protocol Organization and Stacking

Protocols in Scapy are organized under the directory `scapy/layers/` with each module typically implementing a core protocol family or network layer.

Layer hierarchy and dynamic payload interpretation are implemented using Scapy’s powerful layer stacking system. The `/` operator is overloaded for `Packet` classes, chaining layers together and linking payloads. For example, an `IP` packet can carry a `TCP` payload: `IP()/TCP()`.

At runtime, Scapy relies on the `bind_layers()` function to associate layer types based on field values such as protocol numbers. This mapping ensures automatic and accurate dispatch to the correct protocol class when dissecting packets [scapy/packet.py:74-74]().

### Protocol Dissection Flow

Below is an overview of how Scapy processes packet bytes during dissection, using the internal mechanisms of the `Packet` and `Field` classes:

```mermaid
graph TD
    "Raw Bytes" --> ["Packet.dissect()"]
    ["Packet.dissect()"] --> ["Field.getfield()"]
    ["Field.getfield()"] --> ["Field.m2i() (Machine to Internal)"]
    ["Field.m2i()"] --> ["Internal Value"]
    ["Internal Value"] --> ["Packet.guess_payload_class()"]
    ["Packet.guess_payload_class()"] --> ["bind_layers() Registry"]
    ["bind_layers() Registry"] --> ["Next Layer dissect()"]
```

This flow demonstrates the iterative nature of packet parsing, where each layer parses its fields, then uses field values to guide what type the next layer's payload should be.

Sources: [scapy/packet.py:186-189](), [scapy/fields.py:208-210](), [scapy/packet.py:74-74]()

## Field Types and Logic

The `scapy/fields.py` module provides the primitives to build protocol definitions. Fields manage conversion between three key value representations:

1. **Human (h)**: User-friendly representation, such as `"192.168.0.1"`.
2. **Internal (i)**: Python-level representation used internally for logic.
3. **Machine (m)**: Raw byte form transmitted on the wire.

This three-form conversion system enhances flexibility for both building and dissecting packets.

| Field Category       | Key Classes                                           | File Reference              |
|---------------------|------------------------------------------------------|-----------------------------|
| **Integer Fields**    | `ByteField`, `ShortField`, `IntField`, `LongField`  | [scapy/fields.py:164-176]() |
| **Networking Fields** | `IPField`, `IP6Field`, `MACField`, `SourceMACField` | [scapy/fields.py:36-39](), [scapy/layers/l2.py:198-248]() |
| **Logic Fields**      | `ConditionalField`, `MultipleTypeField`, `FlagsField` | [scapy/packet.py:26-42]()   |
| **String Fields**     | `StrField`, `StrLenField`, `StrFixedLenField`        | [scapy/fields.py:232-250]() |

Sources: [scapy/fields.py:145-230](), [scapy/packet.py:26-42]()

## Core Protocol Families

### Layer 2 (Link Layer)

Primarily implemented in `scapy/layers/l2.py`, the link layer includes classes for Ethernet (`Ether`), ARP (`ARP`), and 802.3 (`Dot3`). These classes manage MAC addresses and framing. The layer also integrates ARP cache and network neighbor cache management accessible via functions like `getmacbyip()` which performs ARP requests when needed [scapy/layers/l2.py:130-190]().

### Layer 3 (Network Layer)

- **IPv4 (`IP`)**: Found in `scapy/layers/inet.py`, it handles IPv4 packet structure, checksum computations, and IP-specific utilities via `IPTools`. The layer supports packet option fields and manages routing and address resolution [scapy/layers/inet.py:6-108]().

- **IPv6 (`IPv6`)**: Located in `scapy/layers/inet6.py`, it supports IPv6 headers and extension headers. The next header (protocol) field uses registries mapping protocol numbers to classes for dynamic layering. Neighbor Discovery Protocol (NDP) support implements solicitation and resolution (`neighsol()`) and integrates IPv6 neighbor cache management [scapy/layers/inet6.py:10-230]().

### Layer 4 (Transport Layer)

Transport protocols such as TCP and UDP are implemented mainly in `scapy/layers/inet.py`. These classes provide port handling, flag mechanisms, and payload dispatching. They are integrated with Scapy’s session tracking and socket abstraction to support synchronous and asynchronous request-response operations such as `sr()` and `sr1()` [scapy/layers/inet.py:6-108](), [scapy/sendrecv.py:107-138]().

## Child Pages

For detailed protocol-specific documentation, please refer to the following sections:

* **[DNS Protocol](#3.1):** Comprehensive coverage of DNS packet structures and extensions, including DNSSEC and nmap OS fingerprinting.

* **[DHCP and DHCPv6](#3.2):** Implementation details of DHCP protocols, options, and interactions.

* **[TLS Protocol](#3.3):** Covers TLS record layer, handshake messages, key exchange algorithms, TLS 1.3 enhancements, and integration with QUIC.

* **[802.11 Wireless](#3.4):** Covers WiFi frame formats, RadioTap header, and security-related automatons like KRACK testing.

* **[Bluetooth and BLE](#3.5):** Covers Bluetooth classic and BLE layers including HCI, L2CAP, and security mechanisms.

* **[HTTP, HTTP/2, and Application Layer](#3.6):** Application-layer protocol implementations, stream reassembly, HTTP/2 framing, HPACK compression, and SSH transport.

Sources: [scapy/layers/inet.py:6-8](), [scapy/layers/inet6.py:10-12](), [scapy/layers/l2.py:6-8]()

---

This page provides a high-level overview of how protocols are implemented and organized in Scapy. For intricate protocol internals, parsing mechanisms, and examples, please examine the linked child pages that delve into each protocol family with dedicated detail.

---

