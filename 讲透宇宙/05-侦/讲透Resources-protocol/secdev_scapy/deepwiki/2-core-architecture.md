<!-- source: DeepWiki mcp.deepwiki.com · repo secdev/scapy · page 2 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scapy/arch/__init__.py](scapy/arch/__init__.py)
- [scapy/arch/unix.py](scapy/arch/unix.py)
- [scapy/arch/windows/__init__.py](scapy/arch/windows/__init__.py)
- [scapy/base_classes.py](scapy/base_classes.py)
- [scapy/config.py](scapy/config.py)
- [scapy/error.py](scapy/error.py)
- [scapy/fields.py](scapy/fields.py)
- [scapy/layers/inet.py](scapy/layers/inet.py)
- [scapy/layers/inet6.py](scapy/layers/inet6.py)
- [scapy/layers/l2.py](scapy/layers/l2.py)
- [scapy/main.py](scapy/main.py)
- [scapy/packet.py](scapy/packet.py)
- [scapy/plist.py](scapy/plist.py)
- [scapy/route.py](scapy/route.py)
- [scapy/route6.py](scapy/route6.py)
- [scapy/sendrecv.py](scapy/sendrecv.py)
- [scapy/supersocket.py](scapy/supersocket.py)
- [scapy/themes.py](scapy/themes.py)
- [scapy/utils.py](scapy/utils.py)
- [scapy/utils6.py](scapy/utils6.py)
- [test/fields.uts](test/fields.uts)
- [test/regression.uts](test/regression.uts)
- [test/scapy/layers/inet6.uts](test/scapy/layers/inet6.uts)
- [test/scapy/layers/l2.uts](test/scapy/layers/l2.uts)
- [test/scapy/layers/tls/tls.uts](test/scapy/layers/tls/tls.uts)

</details>



This page provides a high-level overview of Scapy's fundamental architecture. It explains how packets are defined and manipulated, how the configuration system manages global state, and how network I/O is abstracted across different platforms.

## Overview of Core Components

Scapy’s architecture is organized into three main subsystems that interact closely to provide its powerful packet crafting, manipulation, and network communication capabilities:

- The **Packet and Field System** is responsible for defining how packets are structured, how their fields behave, and how they are converted between raw bytes and Python objects.
- The **SuperSocket and Network Abstraction** encapsulates platform-dependent details of raw socket communication, enabling uniform packet sending, receiving, and sniffing across Linux, Windows, macOS/BSD, and other platforms.
- The **Configuration System (`conf`)** centralizes global settings, platform-specific adjustments, routing management, and dynamic hooks for various runtime behaviors.

These components interoperate through clear APIs, maintaining modularity and allowing extension.

```mermaid
graph TD
    subgraph "Packet Engine"
        Packet["Packet (scapy.packet.Packet)"]
        Field["Field (scapy.fields.Field)"]
        Metaclass["Packet_metaclass (scapy.base_classes.Packet_metaclass)"]
    end
    
    subgraph "I/O Abstraction"
        SuperSocket["SuperSocket (scapy.supersocket.SuperSocket)"]
        SendRecv["SndRcvHandler (scapy.sendrecv.SndRcvHandler)"]
    end
    
    subgraph "Global State"
        Conf["conf (scapy.config.conf)"]
        Route["Route/Route6 (scapy.route / scapy.route6)"]
    end
    
    Packet <--> Field
    Packet --> SendRecv
    SendRecv --> SuperSocket
    Conf --> Route
    Conf -.-> Packet
    Conf -.-> SuperSocket
```

Sources: [scapy/packet.py:83-107](), [scapy/fields.py:145-162](), [scapy/config.py:74-98](), [scapy/supersocket.py:95-130]()

---

## Packet and Field System

The `Packet` class is the cornerstone of Scapy's packet processing [scapy/packet.py:83-107](). It acts as a high-level representation of network protocol data units and provides facilities for:

- Defining packet format through an ordered list of `Field` descriptors (`fields_desc`) [scapy/packet.py:108-119]().
- Building packets: converting Python field values to raw bytes (using `i2m`, `addfield` methods in fields) [scapy/fields.py:210-250]().
- Dissecting packets: parsing raw bytes into Python attributes (using `m2i` methods) [scapy/fields.py:200-225]().
- Layer stacking and chaining by overloading the `/` operator for intuitive packet composition.
- Binding layers dynamically via `bind_layers()` mappings to determine which layer follows another in decoded packets.

`Field` classes encapsulate the logic for individual packet components, managing data representation, validation, and conversion between internal, human, and machine states.

The packet lifecycle typically consists of:

1. **Building**: Compose packets by specifying field values; conversion functions translate these to binary.
2. **Sending**: The raw bytes are passed to the network I/O layers.
3. **Dissecting**: On receiving raw bytes, packets parse these into nested `Packet` instances again, layering as per protocol bindings.

This subsystem underpins all protocol implementations and enables flexible addition of new protocols through extendable `Packet` and `Field` classes.

For detailed information, see [Packet and Field System](#2.1).

Sources: [scapy/packet.py:83-210](), [scapy/fields.py:145-248]()

---

## SuperSocket and Network Abstraction

Scapy abstracts raw network I/O using the `SuperSocket` class, which encapsulates platform-specific socket handling and packet transmission/reception [scapy/supersocket.py:95-130](). This allows Scapy to operate consistently on diverse operating systems by:

- Providing Layer 2 (Ethernet) and Layer 3 (IP) socket abstractions dependent on the platform.
- Supporting Linux’s `AF_PACKET` raw sockets, BSD's BPF devices, and Windows’ WinPcap/Npcap integration via libpcap [scapy/arch/windows/__init__.py:62-65]().

Higher-level functions (`send`, `sendp`, `sr`, `sr1`, `sniff`) build on `SuperSocket` to manage packet sending, reception, and synchronous or asynchronous communication [scapy/sendrecv.py:106-160]().

Key features of this abstraction include:

- Threaded transmission/reception handling through `SndRcvHandler`, which matches requests to responses.
- Platform-optimized socket use transparently exposed to the user.
- VLAN and timestamp ancillary data support on supported platforms.
- Uniform interface for packet capture, filtering, and injection.

For further details, see [SuperSocket and Network Abstraction](#2.2).

Sources: [scapy/sendrecv.py:106-160](), [scapy/supersocket.py:95-130](), [scapy/arch/windows/__init__.py:62-65]()

---

## Configuration System

The global configuration object `conf` centralizes settings and state for Scapy's runtime environment [scapy/config.py:74-134]().

### Responsibilities of `conf` include:

- **Platform and Architecture Detection**: Maintains flags and setup routines for Linux, Windows, BSD, and Darwin/macOS platforms [scapy/config.py:30-31]().
- **Routing Tables**: Holds IPv4 and IPv6 routing state via `conf.route` and `conf.route6`, used for packet routing and address resolution.
- **Interface Management**: Tracks default interfaces and resolution helpers.
- **Extension Loading**: Manages protocol and feature extensions dynamically.
- **Attribute Interception**: Uses the `Interceptor` descriptor class to detect and apply hooks when configuration values are modified, enabling reactive behaviors and validation [scapy/config.py:100-134]().

`conf` also maintains other global utilities such as default paths, protocol-to-number mappings, verbosity settings, and theme/color configurations for interactive sessions.

For detailed documentation, see [Configuration System](#2.3).

Sources: [scapy/config.py:74-134](), [scapy/config.py:392-410]()

---

## Interactive Session

Scapy is primarily designed for interactive use via its console shell, launched by running `scapy` or `run_scapy`. The startup process evaluates configuration files such as `prestart.py` and `startup.py` from the user's config directory [scapy/main.py:208-209]().

Interactive features include:

- Convenient introspection commands like `ls()` to list packet fields or available layers [scapy/packet.py:13-14]().
- Command discovery with `lsc()` showing all commands.
- Detailed packet inspection through `.show()` methods.
- Session history, color themes, and integration with enhanced shells such as IPython or ptpython.
- Autorun support for scripted sessions.

These interactive capabilities are designed to facilitate exploration, crafting, and testing of network packets with minimal friction.

For more details, see [Interactive Session](#2.4).

Sources: [scapy/main.py:204-228](), [test/regression.uts:73-100](), [scapy/packet.py:13-14]()

---

## Architecture Entity Map

The following diagram bridges domain concepts ("Natural Language Space") with the precise code artifacts ("Code Entity Space") users may search for when navigating or extending Scapy.

```mermaid
graph LR
    subgraph "Natural Language Space"
        PacketDef["Packet Definition"]
        RawBytes["Network Bytes"]
        GlobalSettings["Global Settings (conf)"]
        PlatformIO["Platform I/O"]
    end

    subgraph "Code Entity Space"
        PacketDef --- PacketClass["scapy.packet.Packet"]
        PacketDef --- FieldsDesc["fields_desc (scapy.packet.Packet)"]
        PacketDef --- Metaclass["Packet_metaclass (scapy.base_classes.Packet_metaclass)"]

        RawBytes --- BuildFunc["Packet.self_build() / Field.addfield()"]
        RawBytes --- DissectFunc["Packet.dissect() / Field.getfield()"]

        GlobalSettings --- ConfObj["scapy.config.conf"]
        GlobalSettings --- InterceptorClass["scapy.config.Interceptor"]

        PlatformIO --- SSocket["scapy.supersocket.SuperSocket"]
        PlatformIO --- SendRecvHandler["scapy.sendrecv.SndRcvHandler"]
        PlatformIO --- WinPath["scapy.arch.windows.WinProgPath"]
    end
```

Sources: [scapy/packet.py:83-107](), [scapy/fields.py:145-248](), [scapy/config.py:74-130](), [scapy/supersocket.py:95-130](), [scapy/sendrecv.py:106-140](), [scapy/arch/windows/__init__.py:178-210]()

---

This core architecture framework enables Scapy’s broad functionality from low-level raw packet crafting to high-level protocol automation and is the foundation for all more specific subsystems covered in child pages.

For detailed coverage on each core subsystem, see the respective child pages:

- [Packet and Field System](#2.1)
- [SuperSocket and Network Abstraction](#2.2)
- [Configuration System](#2.3)
- [Interactive Session](#2.4)

---

