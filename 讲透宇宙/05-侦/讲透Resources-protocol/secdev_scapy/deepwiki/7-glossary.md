<!-- source: DeepWiki mcp.deepwiki.com · repo secdev/scapy · page 7 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/scapy/layers/automotive.rst](doc/scapy/layers/automotive.rst)
- [scapy/arch/__init__.py](scapy/arch/__init__.py)
- [scapy/arch/unix.py](scapy/arch/unix.py)
- [scapy/arch/windows/__init__.py](scapy/arch/windows/__init__.py)
- [scapy/asn1/asn1.py](scapy/asn1/asn1.py)
- [scapy/asn1/ber.py](scapy/asn1/ber.py)
- [scapy/asn1/mib.py](scapy/asn1/mib.py)
- [scapy/asn1fields.py](scapy/asn1fields.py)
- [scapy/automaton.py](scapy/automaton.py)
- [scapy/base_classes.py](scapy/base_classes.py)
- [scapy/config.py](scapy/config.py)
- [scapy/contrib/automotive/gm/gmlan.py](scapy/contrib/automotive/gm/gmlan.py)
- [scapy/contrib/automotive/kwp.py](scapy/contrib/automotive/kwp.py)
- [scapy/contrib/automotive/obd/obd.py](scapy/contrib/automotive/obd/obd.py)
- [scapy/contrib/automotive/uds.py](scapy/contrib/automotive/uds.py)
- [scapy/error.py](scapy/error.py)
- [scapy/fields.py](scapy/fields.py)
- [scapy/layers/inet.py](scapy/layers/inet.py)
- [scapy/layers/inet6.py](scapy/layers/inet6.py)
- [scapy/layers/l2.py](scapy/layers/l2.py)
- [scapy/layers/tls/automaton.py](scapy/layers/tls/automaton.py)
- [scapy/layers/tls/automaton_cli.py](scapy/layers/tls/automaton_cli.py)
- [scapy/layers/tls/automaton_srv.py](scapy/layers/tls/automaton_srv.py)
- [scapy/layers/tls/cert.py](scapy/layers/tls/cert.py)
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
- [scapy/layers/x509.py](scapy/layers/x509.py)
- [scapy/main.py](scapy/main.py)
- [scapy/packet.py](scapy/packet.py)
- [scapy/pipetool.py](scapy/pipetool.py)
- [scapy/plist.py](scapy/plist.py)
- [scapy/route.py](scapy/route.py)
- [scapy/route6.py](scapy/route6.py)
- [scapy/scapypipes.py](scapy/scapypipes.py)
- [scapy/sendrecv.py](scapy/sendrecv.py)
- [scapy/supersocket.py](scapy/supersocket.py)
- [scapy/themes.py](scapy/themes.py)
- [scapy/utils.py](scapy/utils.py)
- [scapy/utils6.py](scapy/utils6.py)
- [test/contrib/automotive/gm/gmlan.uts](test/contrib/automotive/gm/gmlan.uts)
- [test/contrib/automotive/kwp.uts](test/contrib/automotive/kwp.uts)
- [test/contrib/automotive/obd/obd.uts](test/contrib/automotive/obd/obd.uts)
- [test/contrib/automotive/uds.uts](test/contrib/automotive/uds.uts)
- [test/fields.uts](test/fields.uts)
- [test/pipetool.uts](test/pipetool.uts)
- [test/regression.uts](test/regression.uts)
- [test/scapy/layers/inet6.uts](test/scapy/layers/inet6.uts)
- [test/scapy/layers/l2.uts](test/scapy/layers/l2.uts)
- [test/scapy/layers/tls/tls.uts](test/scapy/layers/tls/tls.uts)
- [test/scapy/layers/x509.uts](test/scapy/layers/x509.uts)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used throughout the Scapy project.

## Core Concepts

### Packet
The fundamental unit in Scapy. A `Packet` is a collection of layers, where each layer is an instance of a class inheriting from `Packet`. Packets are built by stacking layers using the `/` operator.
*   **Implementation**: Defined in `scapy/packet.py`.
*   **Key Class**: `Packet` [scapy/packet.py:82-86]().
*   **Data Flow**: When a packet is created from bytes, the `dissect()` method is called [scapy/packet.py:186](). When converted to bytes, `build()` is called.

### Field
The basic data structure that makes up parts of a packet layer. Fields handle the translation between "human" values (e.g., an IP string "1.1.1.1") and "machine" values (e.g., `\x01\x01\x01\x01`).
*   **Implementation**: Defined in `scapy/fields.py`.
*   **Key Class**: `Field` [scapy/fields.py:145]().
*   **States**:
    *   **i (Internal)**: How Scapy stores the value internally.
    *   **m (Machine)**: The binary representation on the wire.
    *   **h (Human)**: The representation shown to the user (e.g., via `show()`).
*   **Conversion Functions**: `h2i`, `i2h`, `m2i`, `i2m`, `any2i` [scapy/fields.py:200-227]().

### Layer Stacking
The process of combining multiple protocol layers into a single packet using the `/` operator.
*   **Implementation**: The `/` operator is overloaded in `BasePacket` via `__div__` and `__truediv__` [scapy/base_classes.py:42]().
*   **Mechanism**: Stacking triggers the `payload` attribute assignment [scapy/packet.py:169]().

### Dissection
The process of taking a raw string of bytes and turning it into a structured `Packet` object with multiple layers and fields.
*   **Entry Point**: `Packet.dissect()` [scapy/packet.py:186]().
*   **Logic**: Scapy identifies the next layer using `guess_payload_class()` or explicit bindings defined via `bind_layers()` [scapy/packet.py:84]().

### Building
The process of taking a structured `Packet` object and generating the raw binary string for transmission.
*   **Entry Point**: `raw(pkt)` or `bytes(pkt)`, which calls `Packet.build()`.

---

## Networking & I/O

### SuperSocket
A high-level abstraction for network sockets that allows Scapy to send and receive packets at different layers (L2 or L3) across different operating systems.
*   **Implementation**: `scapy/supersocket.py`.
*   **Key Class**: `SuperSocket` [scapy/sendrecv.py:39]().
*   **Variants**:
    *   `L2Socket`: Sends/receives at the Data Link layer (includes Ethernet headers).
    *   `L3Socket`: Sends/receives at the Network layer.
    *   `IterSocket`: A socket wrapper for iterators [scapy/sendrecv.py:39]().

### Conf
A global configuration object (`conf`) that controls Scapy's behavior, including default interfaces, routing tables, and themes.
*   **Implementation**: `scapy/config.py`.
*   **Key Class**: `ConfClass` [scapy/config.py:74]().
*   **Interceptor**: A descriptor used within `Conf` to trigger hooks when configuration values are changed [scapy/config.py:100]().

### Routing Tables
Scapy maintains its own internal routing tables to remain independent of the OS's specific API quirks for packet redirection.
*   **IPv4**: `conf.route` [scapy/sendrecv.py:57-59]().
*   **IPv6**: `conf.route6` [scapy/layers/inet6.py:108-110]().

---

## Advanced Logic

### Automaton
A state-machine framework used for implementing complex protocols like TLS or 802.11 4-way handshakes.
*   **Implementation**: `scapy/automaton.py`.
*   **Key Class**: `Automaton` [scapy/layers/inet.py:78]().
*   **Decorators**: `ATMT.state`, `ATMT.condition`, `ATMT.receive_condition`, `ATMT.action` [scapy/layers/inet.py:78]().

### Answering Machine
A framework for building simple request-response network services (e.g., a DHCP server or an ARP spoofer).
*   **Implementation**: `scapy/ansmachine.py`.
*   **Key Class**: `AnsweringMachine` [scapy/layers/inet.py:20]().

---

## Domain Specific Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Bind Layers** | Associating a field value in one layer with a specific subsequent layer (e.g., Ethernet `type=0x800` means the next layer is IP). | `bind_layers()` [scapy/packet.py:84]() |
| **Fuzzing** | Replacing default field values with random/volatile values for robustness testing. | `fuzz()` [scapy/packet.py:12]() |
| **Volatile Value** | A value that changes every time it is accessed (e.g., `RandIP`). | `scapy/volatile.py:29-32]() |
| **ASN.1** | Abstract Syntax Notation One, used for protocols like SNMP, LDAP, and X.509. | `scapy/asn1/asn1.py` |
| **SndRcvHandler** | Utility class to send/receive packets and match requests with answers. | `SndRcvHandler` [scapy/sendrecv.py:106-119]() |
| **ObjectPipe** | A cross-platform pipe (using `os.pipe` on Unix and `CreateEventA` on Windows) for selecting on objects. | `ObjectPipe` [scapy/automaton.py:159-165]() |

---

## System Architecture Diagrams

### Natural Language to Code Entity Mapping: Packet Lifecycle

This diagram bridges the conceptual "Life of a Packet" to the specific classes and methods that handle each stage.

```mermaid
graph TD
    subgraph "Natural Language Space"
        "User defines Packet"
        "Send Packet"
        "Receive Bytes"
        "User Inspects"
    end

    subgraph "Code Entity Space"
        "User defines Packet" --> PKT_INIT["Packet.__init__()"]
        PKT_INIT --> FDESC["fields_desc"]
        
        "Send Packet" --> SR_FUNC["send() / sr()"]
        SR_FUNC --> SRH["SndRcvHandler"]
        SRH --> SS_SEND["SuperSocket.send()"]
        SS_SEND --> PKT_BUILD["Packet.build()"]
        
        "Receive Bytes" --> SNIFF["sniff() / SuperSocket.recv()"]
        SNIFF --> PKT_DIS["Packet.dissect()"]
        PKT_DIS --> GPC["guess_payload_class()"]
        
        "User Inspects" --> PKT_SHOW["Packet.show()"]
        PKT_SHOW --> F_REPR["Field.i2repr()"]
    end
```
**Sources**: [scapy/packet.py:148-209](), [scapy/sendrecv.py:106-138](), [scapy/fields.py:229-233]().

### Configuration and Platform Abstraction

This diagram shows how the `conf` object interacts with platform-specific architectures.

```mermaid
graph LR
    subgraph "Natural Language Space"
        "Global Settings"
        "Platform Logic"
        "Interface Management"
    end

    subgraph "Code Entity Space"
        "Global Settings" --> CONF_OBJ["conf [ConfClass]"]
        CONF_OBJ --> INT_DESC["Interceptor"]
        
        "Platform Logic" --> ARCH_MOD["scapy.arch"]
        ARCH_MOD --> PLAT_CONST["LINUX / WINDOWS / BSD"]
        
        "Interface Management" --> NET_IF["NetworkInterface"]
        NET_IF --> RES_IF["resolve_iface()"]
    end
```
**Sources**: [scapy/config.py:74-100](), [scapy/arch/windows/__init__.py:178-208](), [scapy/config.py:31-37](), [scapy/interfaces.py:24-26]().

---

## Internal Helper Objects

### RawVal
A wrapper for values that should be inserted into a packet as-is, bypassing field-specific processing or encoding.
*   **Implementation**: [scapy/fields.py:72-83]().

### EDecimal
An "Extended Decimal" class that allows arithmetic and comparison between `Decimal` objects and `float` for backward compatibility in packet timestamps.
*   **Implementation**: [scapy/utils.py:112-180]().

### ProgPath
A configuration sub-class used to track paths to external system utilities like `tcpdump`, `wireshark`, or `dot`.
*   **Implementation**: [scapy/config.py:149-166]().

**Sources**:
*   `scapy/packet.py`
*   `scapy/fields.py`
*   `scapy/config.py`
*   `scapy/sendrecv.py`
*   `scapy/utils.py`
*   `scapy/base_classes.py`
*   `scapy/arch/windows/__init__.py`
*   `scapy/layers/inet.py`
*   `scapy/layers/inet6.py`
*   `scapy/automaton.py`